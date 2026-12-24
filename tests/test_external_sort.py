import os
import random
import tempfile

import pytest

from external_merge_sort import external_sort


def _run_sort(values: list[int], chunk_size: int) -> list[int]:
    with tempfile.TemporaryDirectory() as temp_dir:
        input_path = os.path.join(temp_dir, "in.txt")
        output_path = os.path.join(temp_dir, "out.txt")

        with open(input_path, "w") as f:
            for value in values:
                f.write(f"{value}\n")

        external_sort(input_path, output_path, chunk_size=chunk_size)

        with open(output_path) as f:
            return [int(line.strip()) for line in f if line.strip()]


class TestExternalSort:
    def test_a_small_list_sorts_correctly(self):
        assert _run_sort([5, 3, 1, 4, 2], chunk_size=2) == [1, 2, 3, 4, 5]

    def test_an_empty_input_produces_an_empty_output(self):
        assert _run_sort([], chunk_size=10) == []

    def test_a_single_value_sorts_to_itself(self):
        assert _run_sort([1], chunk_size=10) == [1]

    def test_duplicate_values_are_all_preserved(self):
        assert _run_sort([3, 3, 3, 1, 1], chunk_size=2) == [1, 1, 3, 3, 3]

    def test_a_chunk_size_of_one_still_sorts_correctly(self):
        """Forces every value into its own single-element run,
        exercising the k-way merge across the maximum possible
        number of runs for the input size."""
        assert _run_sort([5, 3, 1, 4, 2], chunk_size=1) == [1, 2, 3, 4, 5]

    def test_a_chunk_size_covering_the_whole_input_still_sorts_correctly(self):
        """Forces everything into a single run, exercising the
        degenerate one-run case of the merge phase."""
        assert _run_sort([5, 3, 1, 4, 2], chunk_size=1000) == [1, 2, 3, 4, 5]

    def test_rejects_a_non_positive_chunk_size(self):
        with pytest.raises(ValueError):
            _run_sort([1, 2], chunk_size=0)


class TestRandomStressAgainstPythonSorted:
    def test_many_random_inputs_and_chunk_sizes_match_pythons_own_sorted(self):
        """The core correctness property: the externally sorted
        output must match Python's own sorted(), across many
        random inputs (including empty ones) and chunk sizes
        (including ones that force many tiny runs or just one big
        run), which exercises both the run-generation and k-way
        merge phases under varied conditions."""
        rng = random.Random(1)
        for _ in range(20):
            n = rng.randint(0, 500)
            values = [rng.randint(-1000, 1000) for _ in range(n)]
            chunk_size = rng.randint(1, 50)
            assert _run_sort(values, chunk_size) == sorted(values)
