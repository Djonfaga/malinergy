"""Runs the Simscape Electrical model and compares it with the Python version."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pandas as pd

MATLAB_DIR = Path(__file__).resolve().parents[1] / "matlab"
#: Tables written by ``mali.runStudies``, committed so that a machine without MATLAB
#: can compare with them.
MATLAB_RESULTS = MATLAB_DIR.parent / "data" / "matlab"

#: Largest difference between the two versions that still counts as agreement.
TOLERANCES = {"final_p_pu": 0.002, "max_angle_error_deg": 0.1, "max_current_pu": 0.005}


def matlab_available() -> bool:
    return shutil.which("matlab") is not None


def run_matlab_studies(*, timeout_s: int = 3600) -> dict:
    """Run ``mali.runStudies`` if MATLAB is installed. Takes a few minutes."""
    if not matlab_available():
        return {"status": "not run", "note": "no MATLAB on this machine"}
    try:
        out = subprocess.run(
            ["matlab", "-batch", "addpath('.'); mali.runStudies();"],
            cwd=MATLAB_DIR,
            capture_output=True,
            text=True,
            timeout=timeout_s,
        )
    except subprocess.TimeoutExpired:
        return {"status": "timed out", "note": f"exceeded {timeout_s} s"}
    return {
        "status": "ran" if out.returncode == 0 else "failed",
        "note": out.stdout[-4000:] + out.stderr[-2000:],
    }


def compare_results(tables: dict[str, pd.DataFrame], *, matlab_dir: Path | None = None) -> dict:
    """Hold the Python tables against those of the Simscape model.

    ``tables`` maps a file name such as ``step_response`` to the Python results.
    Plants whose grid has changed since MATLAB ran are left out and named, because
    a difference would then say nothing about the models.
    """
    folder = Path(matlab_dir or MATLAB_RESULTS)
    rows, outdated = [], []
    for name, python in tables.items():
        path = folder / f"{name}.csv"
        if not path.exists():
            return {
                "status": "not compared",
                "note": f"{path} not found: run matlab/scripts/run_all.m first",
            }
        merged = python.merge(pd.read_csv(path), on="design", suffixes=("", "_matlab"))
        for row in merged.to_dict("records"):
            label = f"{name}: {row['design']}"
            if abs(row["scr"] / row["scr_matlab"] - 1.0) > 0.002:
                outdated.append(label)
                continue
            same = bool(row["stable"]) == bool(row["stable_matlab"])
            differences = {}
            if row["stable"] and same:
                differences = {q: abs(row[q] - row[f"{q}_matlab"]) for q in TOLERANCES}
            rows.append(
                {
                    "case": label,
                    "same_verdict": same,
                    **{q: round(d, 5) for q, d in differences.items()},
                    "agrees": same and all(d <= TOLERANCES[q] for q, d in differences.items()),
                }
            )
    return {
        "status": "compared" if rows else "nothing to compare",
        "cases": len(rows),
        "agreement": bool(rows) and all(row["agrees"] for row in rows),
        "outdated": outdated,
        "rows": rows,
    }
