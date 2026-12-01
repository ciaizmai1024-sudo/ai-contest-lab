"""Bound scientific-library worker threads inside each single-user Notebook container."""

NOTEBOOK_THREAD_LIMITS = {
    "OPENBLAS_NUM_THREADS": "1",
    "OMP_NUM_THREADS": "1",
    "MKL_NUM_THREADS": "1",
    "NUMEXPR_NUM_THREADS": "1",
    "NUMEXPR_MAX_THREADS": "1",
    "VECLIB_MAXIMUM_THREADS": "1",
    "BLIS_NUM_THREADS": "1",
    "NUMBA_NUM_THREADS": "1",
}


def limit_notebook_threads(environment: dict | None) -> dict:
    """Return a copy with BLAS/OpenMP pools bounded so kernels cannot exhaust pids.

    The limit is per process; DockerSpawner's independent pids/memory/CPU constraints remain.
    """
    result = dict(environment or {})
    result.update(NOTEBOOK_THREAD_LIMITS)
    return result
