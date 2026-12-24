"""External merge sort - built from scratch - for sorting data
too large to fit in memory all at once, using temporary files on
disk and a bounded in-memory buffer.

Phase one ("run generation") reads the input in fixed-size
chunks, sorts each chunk in memory, and writes it out as a sorted
"run" to its own temporary file - never holding more than one
chunk in memory at a time. Phase two ("k-way merge") opens every
run file simultaneously and repeatedly pulls the smallest of their
current front values via a min-heap, writing it to the output -
this only ever needs one buffered value per run in memory at
once, regardless of how large each individual run or the overall
dataset is.
"""

from __future__ import annotations

import heapq
import os
import tempfile

__all__ = ["external_sort"]


def _write_sorted_chunk(chunk: list[int], temp_dir: str) -> str:
    chunk.sort()
    fd, path = tempfile.mkstemp(dir=temp_dir, suffix=".run")
    with os.fdopen(fd, "w") as f:
        for value in chunk:
            f.write(f"{value}\n")
    return path


def _create_sorted_runs(
    input_path: str, chunk_size: int, temp_dir: str
) -> list[str]:
    run_paths = []
    chunk: list[int] = []

    with open(input_path, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            chunk.append(int(line))
            if len(chunk) >= chunk_size:
                run_paths.append(_write_sorted_chunk(chunk, temp_dir))
                chunk = []

    if chunk:
        run_paths.append(_write_sorted_chunk(chunk, temp_dir))

    return run_paths


def _merge_runs(run_paths: list[str], output_path: str) -> None:
    run_files = [open(path, "r") for path in run_paths]
    heap: list[tuple[int, int]] = []

    try:
        for run_index, run_file in enumerate(run_files):
            line = run_file.readline()
            if line:
                heapq.heappush(heap, (int(line), run_index))

        with open(output_path, "w") as output_file:
            while heap:
                value, run_index = heapq.heappop(heap)
                output_file.write(f"{value}\n")

                next_line = run_files[run_index].readline()
                if next_line:
                    heapq.heappush(heap, (int(next_line), run_index))
    finally:
        for run_file in run_files:
            run_file.close()


def external_sort(
    input_path: str, output_path: str, chunk_size: int = 1000
) -> None:
    """Sorts the newline-separated integers in `input_path`,
    writing the sorted result (one integer per line) to
    `output_path`.

    `chunk_size` bounds how many integers are held in memory at
    once during run generation - the smaller it is, the more
    (smaller) temporary run files are produced, and the more of
    them the final merge phase has to track simultaneously, but
    the less memory any single phase ever needs at once.
    """
    if chunk_size < 1:
        raise ValueError("chunk_size must be at least 1")

    with tempfile.TemporaryDirectory() as temp_dir:
        run_paths = _create_sorted_runs(input_path, chunk_size, temp_dir)

        if not run_paths:
            open(output_path, "w").close()
            return

        _merge_runs(run_paths, output_path)
