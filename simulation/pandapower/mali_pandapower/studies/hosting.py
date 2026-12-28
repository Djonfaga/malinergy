"""Photovoltaic hosting capacity.

How much photovoltaic power can be connected at a given busbar before a limit
is reached? The question decides where the next plant should go, and the
answer in Mali is rarely the same as the answer in a European network: the
binding constraint here is usually thermal loading on a long radial corridor
or reverse flow through a regional transformer, not the voltage rise that
dominates dense low-voltage networks.

The search is a bisection on injected power, re-solving the load flow at each
step, applied at the minimum-load operating point where hosting capacity is
lowest.
"""

from __future__ import annotations

from copy import deepcopy

import pandapower as pp
import pandas as pd

from mali_energy.config import VOLTAGE_LIMITS_PU

from ..builder import BuildResult, build
from ..operations import match_capacitors, regulate_voltage


def _breach(net, base, voltage_limits: tuple[float, float], loading_limit: float) -> str:
    """Name the limit the new plant breaks, or return an empty string.

    What was outside a limit before the plant was added is not its doing, so
    such an element only counts when the plant makes it worse.
    """
    low, high = voltage_limits
    voltage, before = net.res_bus.vm_pu, base.res_bus.vm_pu
    above = (voltage - before.clip(lower=high)).max()
    if above > 1e-3:
        bus = net.bus.at[int((voltage - before.clip(lower=high)).idxmax()), "name"]
        return f"overvoltage at {bus}"
    below = (before.clip(upper=low) - voltage).max()
    if below > 1e-3:
        bus = net.bus.at[int((before.clip(upper=low) - voltage).idxmax()), "name"]
        return f"undervoltage at {bus}"
    for table, result, reference in (
        (net.line, net.res_line, base.res_line),
        (net.trafo, net.res_trafo, base.res_trafo),
    ):
        excess = result.loading_percent - reference.loading_percent.clip(lower=loading_limit)
        if len(excess) and float(excess.max()) > 0.1:
            return f"thermal limit on {table.at[int(excess.idxmax()), 'name']}"
    return ""


def hosting_capacity(
    exchange: dict,
    *,
    case_name: str = "night_min",
    voltage_limits: tuple[float, float] = VOLTAGE_LIMITS_PU,
    loading_limit: float = 100.0,
    max_mw: float = 400.0,
    tolerance_mw: float = 5.0,
    buses: list[str] | None = None,
) -> pd.DataFrame:
    """Maximum additional photovoltaic injection at each candidate busbar.

    Parameters
    ----------
    case_name:
        Operating point to test against. ``night_min`` is the conservative
        choice because it combines low demand with the network configuration of
        the wet season; run ``solar_noon`` as well to see the realistic case.
    """
    # The base case has to be brought into its normal operating state before
    # anything is added to it. With the taps and banks left as built, every
    # candidate busbar reports zero hosting capacity because the network is
    # already outside its voltage band.
    band = (voltage_limits[0] + 0.02, voltage_limits[1] - 0.02)
    base = build(exchange, case_name)
    match_capacitors(base)
    regulate_voltage(base, voltage_band=band)

    candidates = buses or [
        name
        for name, index in base.bus_index.items()
        if base.net.bus.at[index, "vn_kv"] >= 30.0
        and base.net.bus.at[index, "in_service"]
        and "External" not in str(base.net.bus.at[index, "zone"])
    ]

    def trial(bus_name: str, power_mw: float) -> str:
        net = deepcopy(base.net)
        pp.create_sgen(
            net,
            bus=base.bus_index[bus_name],
            p_mw=power_mw,
            q_mvar=0.0,
            name="HOSTING_TEST",
            type="PV",
        )
        # Let the substations respond to the new injection, as they would in
        # service, before judging whether a limit is breached.
        log = regulate_voltage(
            BuildResult(net=net, case_name=case_name), voltage_band=band, max_rounds=5
        )
        return _breach(net, base.net, voltage_limits, loading_limit) if log.converged else "no solution"

    rows: list[dict] = []
    for bus_name in candidates:
        index = base.bus_index[bus_name]
        low, high, binding = 0.0, max_mw, "none within the search range"
        if reason := trial(bus_name, max_mw):
            binding = reason
            while high - low > tolerance_mw:
                middle = (low + high) / 2.0
                if reason := trial(bus_name, middle):
                    high, binding = middle, reason
                else:
                    low = middle
        else:
            low = max_mw
        rows.append(
            {
                "bus": bus_name,
                "vn_kv": float(base.net.bus.at[index, "vn_kv"]),
                "zone": str(base.net.bus.at[index, "zone"]),
                "hosting_capacity_mw": round(low, 1),
                "binding_constraint": binding,
            }
        )

    frame = pd.DataFrame(rows)
    return frame.sort_values("hosting_capacity_mw", ascending=False).reset_index(drop=True)
