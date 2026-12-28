"""Runs the Modelica library.

OpenModelica is the tool the library is written for. Where it is not installed, the
small compiler ``rumoca`` (``pip install rumoca``) translates and simulates the same
files; it does not come with the Modelica Standard Library, so ``modelica/subset``
holds the few definitions the library uses.
"""

from __future__ import annotations

import contextlib
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

MODELICA_ROOT = Path(__file__).resolve().parents[1] / "modelica"
LIBRARY = MODELICA_ROOT / "MaliEnergy" / "package.mo"


SUBSET = MODELICA_ROOT / "subset" / "Modelica"


def openmodelica_available() -> bool:
    """True when an ``omc`` compiler is on the path."""
    return shutil.which("omc") is not None


def compiler() -> str | None:
    """Name and version of the compiler that will be used, or None."""
    if openmodelica_available():
        with contextlib.suppress(Exception):
            out = subprocess.run(["omc", "--version"], capture_output=True, text=True, timeout=30)
            return out.stdout.strip() or "OpenModelica"
        return "OpenModelica"
    with contextlib.suppress(ImportError):
        import rumoca

        return f"rumoca {rumoca.version()}"
    return None


@dataclass
class SimulationResult:
    model: str
    ok: bool
    frame: pd.DataFrame | None = None
    message: str = ""
    result_file: Path | None = None


def simulate(
    model: str,
    *,
    stop_time: float = 60.0,
    intervals: int = 6000,
    source: str | None = None,
    work_dir: Path | None = None,
) -> SimulationResult:
    """Compile and run one model, returning its trajectories by time.

    ``model`` is the full class name, for instance
    ``MaliEnergy.Studies.EngineLostDrySeason``. ``source`` is Modelica text that
    defines it when it is not part of the library.
    """
    if openmodelica_available():
        return _simulate_openmodelica(model, stop_time, intervals, source, work_dir)
    try:
        import rumoca
    except ImportError:
        return SimulationResult(
            model=model,
            ok=False,
            message="no Modelica compiler found: install OpenModelica, or pip install rumoca",
        )

    session = rumoca.Session(roots=[str(LIBRARY.parent), str(SUBSET)])
    try:
        if source is None:
            path = MODELICA_ROOT / Path(*model.split(".")).with_suffix(".mo")
            compiled = session.load(path, model=model)
        else:
            compiled = session.loads(source, model=model)
        result = compiled.simulate((0.0, stop_time), dt=stop_time / intervals)
    except Exception as error:  # the compiler raises its own family of errors
        return SimulationResult(model=model, ok=False, message=str(error))
    frame = pd.DataFrame(
        {name: result[name] for name in result.names}, index=pd.Index(result.time, name="time")
    )
    return SimulationResult(model=model, ok=True, frame=frame)


def _simulate_openmodelica(
    model: str, stop_time: float, intervals: int, source: str | None, work_dir: Path | None
) -> SimulationResult:
    from OMPython import OMCSessionZMQ

    work_dir = Path(work_dir or (MODELICA_ROOT.parent / "build" / "modelica"))
    work_dir.mkdir(parents=True, exist_ok=True)

    session = OMCSessionZMQ()
    try:
        session.sendExpression(f'cd("{work_dir.as_posix()}")')
        session.sendExpression("loadModel(Modelica)")
        loaded = session.sendExpression(f'loadFile("{LIBRARY.as_posix()}")')
        if loaded is True and source is not None:
            text = source.replace("\\", "\\\\").replace('"', '\\"')
            loaded = session.sendExpression(f'loadString("{text}")')
        if loaded is not True:
            return SimulationResult(
                model=model, ok=False,
                message=f"could not load the library: {session.sendExpression('getErrorString()')}",
            )
        outcome = session.sendExpression(
            f"simulate({model}, startTime=0, stopTime={stop_time}, "
            f"numberOfIntervals={intervals}, tolerance=1e-8)"
        )
        errors = session.sendExpression("getErrorString()")
        result_file = outcome.get("resultFile") if isinstance(outcome, dict) else None
        if not result_file:
            return SimulationResult(model=model, ok=False, message=errors or "no result file")
        path = Path(result_file)
        return SimulationResult(
            model=model, ok=True, frame=read_result(path), result_file=path, message=errors
        )
    finally:
        # Closing the session is best effort: if the compiler has already gone
        # away there is nothing useful to report about it.
        with contextlib.suppress(Exception):
            session.sendExpression("quit()")


def read_result(path: Path) -> pd.DataFrame:
    """Read an OpenModelica ``.mat`` result file into a DataFrame."""
    from scipy.io import loadmat

    raw = loadmat(str(path))
    names = ["".join(chr(c) for c in row if c).strip() for row in raw["name"].T]
    data_2 = raw.get("data_2")
    data_1 = raw.get("data_1")
    info = raw["dataInfo"].T

    columns: dict[str, list] = {}
    length = data_2.shape[1] if data_2 is not None else 1
    for index, name in enumerate(names):
        block, row = int(info[index][0]), int(info[index][1])
        sign = -1.0 if row < 0 else 1.0
        row = abs(row) - 1
        if block == 1 and data_1 is not None:
            columns[name] = [sign * float(data_1[row][0])] * length
        elif block == 2 and data_2 is not None:
            columns[name] = (sign * data_2[row]).tolist()
    frame = pd.DataFrame(columns)
    if "time" in frame:
        frame = frame.set_index("time")
    return frame
