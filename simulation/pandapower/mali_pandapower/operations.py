"""Operator actions that a load flow alone does not perform.

pandapower solves the network it is given. Three things a real network does
between solutions have to be written out explicitly here, and all three change
the answer materially:

* **Tap changing.** The transformers of the substations adjust themselves to
  hold the voltage on their lower side. Left at the neutral tap, the evening
  peak in Bamako solves at 0.86 pu, a collapse that does not exist.
* **Capacitor and reactor switching.** Banks sized for the evening peak are
  not needed at four in the morning, and the long southern 225 kV line, almost
  empty since the imports from Cote d'Ivoire fell to 10 MW, rises to 1.16 pu
  unless reactors hold it down.
* **Loss-consistent dispatch.** The dispatch in the exchange file allows a
  flat percentage for network losses. The load flow then computes what the
  losses actually are. The difference lands on the slack machine, which quietly
  exceeds what it is able to deliver unless the dispatch is corrected and the
  case re-solved.

Writing these out is also part of the comparison the repository exists for:
PowerFactory performs all three as built-in station controllers and an active
power balancing option, and what that convenience is worth is one of the questions
the study asks.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandapower as pp
import pandas as pd

from .builder import BuildResult

#: Voltage the tap changers hold on the lower-voltage side, and how far it may
#: drift before they move. The dead band is wider than half a tap step, so a
#: regulator never hunts between two positions.
TAP_TARGET_PU = 1.02
TAP_DEADBAND_PU = 0.01

#: Transformers feeding this voltage or a higher one couple two transmission
#: networks and are not regulated.
COUPLING_KV = 100.0


@dataclass
class OperationLog:
    """What was changed, so a result can be explained."""

    shunt_actions: list[str] = field(default_factory=list)
    dispatch_actions: list[str] = field(default_factory=list)
    iterations: int = 0
    converged: bool = True
    q_limits_relaxed: bool = False
    reactive_shortfall: pd.DataFrame = field(default_factory=pd.DataFrame)
    final_losses_mw: float = 0.0
    residual_mismatch_mw: float = 0.0

    @property
    def notes(self) -> list[str]:
        return self.shunt_actions + self.dispatch_actions


def _solve(net, *, enforce_q_lims: bool = True, warm: bool = False) -> bool:
    """Solve the network; ``warm`` starts from the previous solution.

    After moving a tap or a capacitor step the previous voltages are almost
    right, and starting from them takes less than half the time.
    """
    for init in ("results", "dc") if warm else ("dc",):
        try:
            pp.runpp(
                net,
                calculate_voltage_angles=True,
                init=init,
                max_iteration=50,
                enforce_q_lims=enforce_q_lims,
            )
            return True
        except pp.LoadflowNotConverged:
            continue
    return False


def reactive_shortfall(net) -> pd.DataFrame:
    """Machines asked for more reactive power than they can deliver.

    Called after a solution obtained with reactive limits relaxed. The result
    is the quantity a planner needs: not "the case did not converge" but "this
    busbar is short of so many Mvar".
    """
    rows: list[dict] = []
    for index in net.gen.index:
        if not bool(net.gen.at[index, "in_service"]):
            continue
        q = float(net.res_gen.at[index, "q_mvar"])
        low = float(net.gen.at[index, "min_q_mvar"])
        high = float(net.gen.at[index, "max_q_mvar"])
        if q > high + 0.1 or q < low - 0.1:
            excess = q - high if q > high else q - low
            rows.append(
                {
                    "generator": str(net.gen.at[index, "name"]),
                    "bus": str(net.bus.at[int(net.gen.at[index, "bus"]), "name"]),
                    "q_required_mvar": round(q, 1),
                    "q_limit_mvar": round(high if q > high else low, 1),
                    "shortfall_mvar": round(excess, 1),
                }
            )
    frame = pd.DataFrame(rows)
    if not frame.empty:
        frame = frame.reindex(
            frame["shortfall_mvar"].abs().sort_values(ascending=False).index
        ).reset_index(drop=True)
    return frame


def match_capacitors(result: BuildResult, *, log: OperationLog | None = None) -> OperationLog:
    """Connect as many steps of each bank as its busbar can use.

    The tap changers hold the voltage, so voltage says nothing about whether a
    bank is needed. The banks follow the reactive demand of their own busbar
    instead: enough steps to cover it, never more, so that a bank sized for the
    evening does not push reactive power up into the 150 kV network at night.
    """
    log = log or OperationLog()
    net = result.net
    demand = net.load[net.load.in_service].groupby("bus").q_mvar.sum()
    for index in net.shunt.index:
        per_step = -float(net.shunt.at[index, "q_mvar"])
        if per_step <= 0:                      # a reactor
            continue
        installed = int(net.shunt.at[index, "max_step"])
        useful = int(float(demand.get(net.shunt.at[index, "bus"], 0.0)) // per_step)
        steps = min(installed, useful)
        net.shunt.at[index, "in_service"] = steps > 0
        net.shunt.at[index, "step"] = max(steps, 1)
        if steps < installed:
            log.shunt_actions.append(
                f"{net.shunt.at[index, 'name']}: {steps} of {installed} steps connected, "
                "following the reactive demand of its busbar"
            )
    return log


def _move_taps(net) -> int:
    """One move of every tap changer towards its target; returns how many moved."""
    if not len(net.trafo):
        return 0
    # The two 225/150 kV transformers couple networks whose voltage generators
    # already hold on both sides. A regulator there would only push reactive
    # power around, so they stay at the neutral tap.
    lower_side = net.bus.vn_kv.reindex(net.trafo.lv_bus).to_numpy(dtype=float)
    active = net.trafo.in_service.to_numpy(dtype=bool) & (lower_side < COUPLING_KV)
    voltage = net.res_bus.vm_pu.reindex(net.trafo.lv_bus).to_numpy(dtype=float)
    error = TAP_TARGET_PU - voltage
    position = net.trafo.tap_pos.to_numpy(dtype=float)
    steps = np.round(100.0 * error / net.trafo.tap_step_percent.to_numpy(dtype=float))
    steps[(np.abs(error) <= TAP_DEADBAND_PU) | ~np.isfinite(error) | ~active] = 0.0
    # Taps sit on the high-voltage winding: more turns there lower the voltage
    # on the other side.
    direction = np.where(net.trafo.tap_side.to_numpy() == "hv", -1.0, 1.0)
    target = np.clip(
        position + direction * steps,
        net.trafo.tap_min.to_numpy(dtype=float),
        net.trafo.tap_max.to_numpy(dtype=float),
    )
    moved = int((target != position).sum())
    if moved:
        net.trafo["tap_pos"] = target
    return moved


def _switch_reactors(net, voltage_band: tuple[float, float], history: dict[int, set[str]]) -> int:
    """Move one step of the reactor that needs it most; returns 1 if one moved.

    In when its busbar is high, out when it is low. The reactors sit on the
    same long line and act on each other, so moving all of them at once
    overshoots and they end up chasing one another.
    """
    low, high = voltage_band
    worst, choice = 0.0, None
    for index in net.shunt.index:
        if float(net.shunt.at[index, "q_mvar"]) <= 0 or len(history.get(index, ())) > 1:
            continue
        voltage = float(net.res_bus.at[int(net.shunt.at[index, "bus"]), "vm_pu"])
        step = int(net.shunt.at[index, "step"]) if net.shunt.at[index, "in_service"] else 0
        if voltage > high and step < int(net.shunt.at[index, "max_step"]):
            deviation, step, label = voltage - high, step + 1, "in"
        elif voltage < low and step > 0:
            deviation, step, label = low - voltage, step - 1, "out"
        else:
            continue
        if deviation > worst:
            worst, choice = deviation, (index, step, label)
    if choice is None:
        return 0
    index, step, label = choice
    net.shunt.at[index, "in_service"] = step > 0
    net.shunt.at[index, "step"] = max(step, 1)
    history.setdefault(index, set()).add(label)
    return 1


def regulate_voltage(
    result: BuildResult,
    *,
    voltage_band: tuple[float, float] = (0.97, 1.03),
    max_rounds: int = 16,
    log: OperationLog | None = None,
) -> OperationLog:
    """Let the tap changers and the reactors settle.

    Each round moves every regulator once and solves again, the way the
    substations respond in service, rather than solving for an optimum that no
    operator could implement. A reactor asked to move in both directions is
    left where it is.
    """
    log = log or OperationLog()
    net = result.net
    relax = bool(log.q_limits_relaxed)
    history: dict[int, set[str]] = {}
    before_taps = net.trafo.tap_pos.copy()
    before_steps = (net.shunt.step * net.shunt.in_service).copy()

    solved = _solve(net, enforce_q_lims=not relax)
    for _ in range(max_rounds):
        if not solved:
            log.converged = False
            return log
        if not _move_taps(net) + _switch_reactors(net, voltage_band, history):
            break
        solved = _solve(net, enforce_q_lims=not relax, warm=True)
    if not solved:
        log.converged = False
        return log

    for index in net.trafo.index[net.trafo.tap_pos != before_taps]:
        log.shunt_actions.append(
            f"{net.trafo.at[index, 'name']}: tap at {int(net.trafo.at[index, 'tap_pos']):+d}"
        )
    after = net.shunt.step * net.shunt.in_service
    for index in net.shunt.index[after != before_steps]:
        log.shunt_actions.append(
            f"{net.shunt.at[index, 'name']}: {int(after.at[index])} step(s) connected"
        )
    low, high = voltage_band
    outside = net.res_bus[(net.res_bus.vm_pu > high) | (net.res_bus.vm_pu < low)]
    if len(outside):
        worst = (outside.vm_pu - 1.0).abs().idxmax()
        log.shunt_actions.append(
            f"{len(outside)} busbar(s) remain outside {low:.2f}-{high:.2f} pu with every "
            f"regulator settled, worst {net.res_bus.at[worst, 'vm_pu']:.3f} pu at "
            f"{net.bus.at[worst, 'name']}"
        )
    return log


def rebalance_dispatch(
    result: BuildResult,
    exchange: dict,
    case_name: str,
    *,
    max_rounds: int = 12,
    tolerance_mw: float = 1.0,
    log: OperationLog | None = None,
) -> OperationLog:
    """Correct the dispatch until the slack machine matches its schedule.

    The imbalance is given to the marginal units in merit order — the most
    expensive thermal plant first when generation has to come down, the
    cheapest available headroom when it has to go up. When no headroom is
    left, the shortfall is shed, because a slack machine delivering more than
    it has is not a result, it is a silent failure.
    """
    log = log or OperationLog()
    net = result.net
    case = exchange["cases"][case_name]
    generators = {g["id"]: g for g in exchange["network"]["generators"]}

    slack_ids = [g.replace("SLACK_", "") for g in result.ext_grid_index]
    scheduled_slack = sum(
        case["generators"][g]["p_mw"] for g in slack_ids if g in case["generators"]
    )
    slack_headroom = sum(
        case["generators"][g]["available_mw"] for g in slack_ids if g in case["generators"]
    )

    # Merit order of the thermal plant that can move, most expensive last.
    movable = [
        (gen_id, index)
        for gen_id, index in result.gen_index.items()
        if gen_id in generators and generators[gen_id]["technology"] == "thermal"
    ]
    movable.sort(
        key=lambda item: (
            0 if generators[item[0]]["fuel"] == "hfo" else 1,
            -generators[item[0]]["capacity_mw"],
        )
    )

    relax = bool(log.q_limits_relaxed)
    for round_index in range(max_rounds):
        if not _solve(net, enforce_q_lims=not relax):
            log.converged = False
            log.iterations = round_index
            return log

        slack_mw = float(net.res_ext_grid.p_mw.sum())
        mismatch = slack_mw - scheduled_slack
        log.final_losses_mw = float(net.res_line.pl_mw.sum() + net.res_trafo.pl_mw.sum())
        log.iterations = round_index + 1

        if abs(mismatch) <= tolerance_mw:
            log.residual_mismatch_mw = round(mismatch, 3)
            return log

        if mismatch > 0:
            # The slack is carrying more than its schedule: raise thermal output,
            # cheapest headroom first.
            remaining = mismatch
            for gen_id, index in movable:
                if remaining <= 0:
                    break
                capacity = generators[gen_id]["capacity_mw"]
                current = float(net.gen.at[index, "p_mw"])
                room = capacity - current
                if room <= 0.01:
                    continue
                take = min(room, remaining)
                net.gen.at[index, "p_mw"] = current + take
                net.gen.at[index, "in_service"] = True
                remaining -= take
                log.dispatch_actions.append(
                    f"{gen_id}: raised to {current + take:.1f} MW to relieve the slack"
                )
            if remaining > tolerance_mw:
                total_load = float(net.load.p_mw.sum())
                if total_load <= 0:
                    break
                factor = max(0.0, 1.0 - remaining / total_load)
                net.load["p_mw"] *= factor
                net.load["q_mvar"] *= factor
                log.dispatch_actions.append(
                    f"no thermal headroom left: shed a further {remaining:.1f} MW, "
                    "because the losses of this operating point exceed what the "
                    "dispatch allowed for"
                )
        else:
            # The slack is being pushed below its schedule: back off the most
            # expensive plant first.
            remaining = -mismatch
            for gen_id, index in reversed(movable):
                if remaining <= 0:
                    break
                minimum = generators[gen_id]["min_load_mw"]
                current = float(net.gen.at[index, "p_mw"])
                room = current - minimum
                if room <= 0.01:
                    continue
                give = min(room, remaining)
                net.gen.at[index, "p_mw"] = current - give
                remaining -= give
                log.dispatch_actions.append(
                    f"{gen_id}: reduced to {current - give:.1f} MW"
                )
            if remaining > tolerance_mw and slack_headroom > scheduled_slack:
                # The slack machine has room to absorb the surplus itself.
                log.dispatch_actions.append(
                    f"{remaining:.1f} MW absorbed by the slack machine within its "
                    f"{slack_headroom:.1f} MW availability"
                )
                break

    log.residual_mismatch_mw = round(
        float(net.res_ext_grid.p_mw.sum()) - scheduled_slack, 3
    )
    return log


def operate(
    result: BuildResult,
    exchange: dict,
    case_name: str,
    *,
    regulate: bool = True,
    loss_consistent_dispatch: bool = True,
    voltage_band: tuple[float, float] = (0.97, 1.03),
) -> OperationLog:
    """Run the operator actions in the order a control centre would."""
    log = OperationLog()
    net = result.net

    if regulate:
        match_capacitors(result, log=log)
        regulate_voltage(result, voltage_band=voltage_band, log=log)

    if not log.converged or not _solve(net, enforce_q_lims=True):
        # No solution exists that respects every machine's reactive capability.
        # Rather than report a bare non-convergence, solve with the limits
        # relaxed and quantify what is missing: that is the number a planner
        # can act on, and it turns a failed run into a finding.
        log.converged = True
        if _solve(net, enforce_q_lims=False):
            log.q_limits_relaxed = True
            if regulate:
                regulate_voltage(result, voltage_band=voltage_band, log=log)
            log.reactive_shortfall = reactive_shortfall(net)
            if not log.reactive_shortfall.empty:
                worst = log.reactive_shortfall.iloc[0]
                log.dispatch_actions.append(
                    f"no solution respects the reactive limits: {worst['generator']} "
                    f"would have to supply {worst['q_required_mvar']:.0f} Mvar against "
                    f"{worst['q_limit_mvar']:.0f} Mvar of capability at "
                    f"{worst['bus']}. Solved with the limits relaxed; the busbar is "
                    f"short of about {abs(worst['shortfall_mvar']):.0f} Mvar of "
                    "compensation."
                )
        else:
            log.converged = False
            return log

    if loss_consistent_dispatch:
        rebalance_dispatch(result, exchange, case_name, log=log)
        if regulate:
            # Moving generation moves the voltages, and moving the taps moves
            # the losses, so each is settled once more.
            regulate_voltage(result, voltage_band=voltage_band, log=log)
            rebalance_dispatch(result, exchange, case_name, max_rounds=4, log=log)

    if log.q_limits_relaxed:
        _solve(net, enforce_q_lims=False)
        log.reactive_shortfall = reactive_shortfall(net)
    return log
