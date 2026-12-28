"""Run independent pieces of a study side by side."""

from __future__ import annotations

import os
from concurrent.futures import ProcessPoolExecutor

#: Read by the linear-algebra libraries when a process starts.
_THREAD_VARIABLES = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")


def run_side_by_side(function, jobs: list[tuple], workers: int = 1) -> list:
    """``function(*job)`` for every job, results in the order of the jobs.

    Each process gets one thread. The matrices of this network are small, and a
    dozen processes with twenty threads each spend their time waiting for one
    another.
    """
    if workers <= 1 or len(jobs) < 2:
        return [function(*job) for job in jobs]
    unset = [name for name in _THREAD_VARIABLES if name not in os.environ]
    os.environ.update(dict.fromkeys(unset, "1"))
    try:
        with ProcessPoolExecutor(max_workers=min(workers, len(jobs))) as pool:
            return list(pool.map(function, *zip(*jobs, strict=True)))
    finally:
        for name in unset:
            os.environ.pop(name, None)
