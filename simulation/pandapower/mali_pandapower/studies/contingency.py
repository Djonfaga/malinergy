"""N-1 contingency screening.

Every in-service line and transformer loses one circuit or one unit in turn,
the regulators respond, and the case is solved again. A corridor of three
parallel cables loses one of them, not all three.

Four outcomes are recorded, and the distinction between them is the point of
the exercise:

* **secure** - everything is still supplied within the emergency limits;
* **violated** - everything is still supplied, but a voltage or a thermal limit
  is breached, so somebody has to act;
* **load lost** - part of the country goes dark, either because nothing connects
  it to a plant any more or because it is cut off with too few machines;
* **non-convergent** - no solution exists.

The third outcome needs care. When the line from Manantali is lost, Bamako is
still full of running engines, and a load flow simply drops the whole island
because it has no reference machine; the report would then say that nothing is
overloaded. Here an island gets a reference machine of its own, its engines go
up to what they can deliver, and what is still missing is counted as lost. The
interconnection stays limited to the contracted exchange.
"""

from __future__ import annotations

from copy import deepcopy

import pandapower.topology as top
import pandas as pd

from mali_energy.config import (
    LOADING_LIMIT_CONTINGENCY_PCT,
    VOLTAGE_LIMITS_PU_EMERGENCY,
)

from ..builder import BuildResult, apply_load_shedding, build
from ..operations import OperationLog, operate, regulate_voltage

#: Losses allowed for when an island has to be balanced from its own machines.
ISLAND_LOSSES = 0.05


def _ceilings(exchange: dict, case_name: str) -> dict[str, float]:
    """What each running machine can be raised to within the hour, in MW."""
    plants = {g["id"]: g for g in exchange["network"]["generators"]}
    dispatch = exchange["cases"][case_name]["generators"]
    return {
        name: plant["capacity_mw"]
        if plant["technology"] == "thermal"
        else dispatch.get(name, {}).get("available_mw", 0.0)
        for name, plant in plants.items()
    }


def _balance_islands(net, ceilings: dict[str, float]) -> float:
    """Give every island its own reference machine; return the demand lost, in MW."""
    lost = 0.0
    for buses in list(top.connected_components(top.create_nxgraph(net))):
        if set(net.ext_grid.bus[net.ext_grid.in_service]) & buses:
            continue
        loads = net.load.index[net.load.in_service & net.load.bus.isin(buses)]
        demand = float(net.load.p_mw[loads].sum())
        machines = net.gen.index[net.gen.in_service & net.gen.bus.isin(buses)]
        if demand <= 0 or not len(machines):
            lost += demand
            continue
        fixed = float(net.sgen.p_mw[net.sgen.in_service & net.sgen.bus.isin(buses)].sum())
        limit = pd.Series(
            {
                i: max(ceilings.get(str(net.gen.at[i, "name"]), 0.0), float(net.gen.at[i, "p_mw"]))
                for i in machines
            }
        )
        deliverable = (float(limit.sum()) + fixed) * (1.0 - ISLAND_LOSSES)
        if demand > deliverable:
            net.load.loc[loads, ["p_mw", "q_mvar"]] *= deliverable / demand
            lost += demand - deliverable
            demand = deliverable
        needed = max(demand / (1.0 - ISLAND_LOSSES) - fixed, 0.0)
        net.gen.loc[machines, "p_mw"] = limit * needed / float(limit.sum())
        net.gen.at[limit.idxmax(), "slack"] = True
    return lost


def run_n1(
    exchange: dict,
    case_name: str = "dry_peak",
    *,
    voltage_limits: tuple[float, float] = VOLTAGE_LIMITS_PU_EMERGENCY,
    loading_limit: float = LOADING_LIMIT_CONTINGENCY_PCT,
    include_transformers: bool = True,
) -> pd.DataFrame:
    """Screen every single branch outage for the given operating point."""
    low, high = voltage_limits
    base = build(exchange, case_name)
    apply_load_shedding(base, exchange["cases"][case_name]["balance"].get("unserved_mw", 0.0))
    log = operate(base, exchange, case_name)
    if not log.converged:
        raise RuntimeError(
            f"the base case {case_name} does not converge; fix it before screening outages"
        )
    base_losses = float(base.net.res_line.pl_mw.sum() + base.net.res_trafo.pl_mw.sum())
    ceilings = _ceilings(exchange, case_name)

    outages = [("line", i) for i in base.net.line.index[base.net.line.in_service]]
    if include_transformers:
        outages += [("transformer", i) for i in base.net.trafo.index[base.net.trafo.in_service]]

    rows: list[dict] = []
    for element, index in outages:
        net = deepcopy(base.net)
        table = net.line if element == "line" else net.trafo
        circuits = int(table.at[index, "parallel"])
        if circuits > 1:
            table.at[index, "parallel"] = circuits - 1
        else:
            table.at[index, "in_service"] = False

        lost = _balance_islands(net, ceilings)
        row = {
            "case": case_name,
            "element": element,
            "outage": str(table.at[index, "name"]),
            "circuits_before": circuits,
            "demand_lost_mw": round(lost, 1),
        }
        result = BuildResult(net=net, case_name=case_name)
        response = regulate_voltage(result, log=OperationLog(q_limits_relaxed=log.q_limits_relaxed))
        if not response.converged:
            # The voltage collapses with the reactors connected. Their
            # under-voltage relays trip them, so that is what happens here.
            net.shunt.loc[net.shunt.q_mvar > 0, "in_service"] = False
            response = regulate_voltage(result, log=OperationLog(q_limits_relaxed=True))
        if not response.converged:
            rows.append(
                row
                | {
                    "status": "non-convergent",
                    "vm_min_pu": None,
                    "vm_min_bus": "",
                    "vm_max_pu": None,
                    "max_loading_pct": None,
                    "worst_element": "",
                    "delta_losses_mw": None,
                    "violations": None,
                }
            )
            continue

        lines = net.res_line.loading_percent
        trafos = net.res_trafo.loading_percent
        worst_table, worst = (
            (net.line, lines) if float(lines.max()) >= float(trafos.max()) else (net.trafo, trafos)
        )
        voltage = net.res_bus.vm_pu
        violations = int(
            (voltage < low).sum()
            + (voltage > high).sum()
            + (lines > loading_limit).sum()
            + (trafos > loading_limit).sum()
        )
        losses = float(net.res_line.pl_mw.sum() + net.res_trafo.pl_mw.sum())
        rows.append(
            row
            | {
                "status": "load lost" if lost > 0.05 else "violated" if violations else "secure",
                "vm_min_pu": round(float(voltage.min()), 4),
                "vm_min_bus": str(net.bus.at[int(voltage.idxmin()), "name"]),
                "vm_max_pu": round(float(voltage.max()), 4),
                "max_loading_pct": round(float(worst.max()), 1),
                "worst_element": str(worst_table.at[int(worst.idxmax()), "name"]),
                "delta_losses_mw": round(losses - base_losses, 3),
                "violations": violations,
            }
        )

    frame = pd.DataFrame(rows)
    order = {"non-convergent": 0, "load lost": 1, "violated": 2, "secure": 3}
    frame["_order"] = frame["status"].map(order)
    frame = frame.sort_values(
        ["_order", "demand_lost_mw", "violations", "max_loading_pct"],
        ascending=[True, False, False, False],
    ).drop(columns="_order")
    return frame.reset_index(drop=True)


def critical_outages(frame: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    """The outages a planner would act on first."""
    critical = frame[frame["status"] != "secure"]
    return critical.head(top_n).reset_index(drop=True)
