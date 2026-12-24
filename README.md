# external-merge-sort

External merge sort - built entirely from scratch - for sorting
data too large to fit in memory all at once, using temporary
files on disk and a bounded in-memory buffer.

## Decisions worth knowing

- **Run generation reads the input in fixed-size chunks, sorts
  each chunk in memory, and writes it out as its own sorted
  temporary file** - never holding more than one chunk in memory
  at a time, regardless of how large the overall input is.
- **The merge phase uses a min-heap holding exactly one buffered
  value per run file**, repeatedly popping the smallest and
  refilling from whichever run it came from - this needs memory
  proportional only to the *number* of runs, never their combined
  size, which is what makes the whole algorithm able to sort data
  far larger than available memory.
- **Temporary run files live in a `tempfile.TemporaryDirectory()`**
  that is automatically cleaned up (even on an exception) once
  sorting finishes, so no stray files are left behind regardless
  of how the function exits.
- **An empty input is handled as a dedicated case** - with zero
  runs produced, there is nothing to merge, so the output file is
  simply created empty rather than attempting (and failing) to
  build a heap from no input.

## Usage

```python
from external_merge_sort import external_sort

external_sort("huge_unsorted_numbers.txt", "sorted_output.txt", chunk_size=100000)
```

Input and output files hold one integer per line.

## Tests

`pytest` (8 tests) plus an end-to-end demo: a transaction-log-
sorting scenario forcing many temporary run files, degenerate
chunk-size cases (one run, or one run per value), empty-input and
invalid-chunk-size edge cases, and 20 random inputs (up to 500
values) with random chunk sizes matched against Python's own
`sorted()`.

- `test_many_random_inputs_and_chunk_sizes_match_pythons_own_sorted`
  is the strongest available correctness check - confirming the
  externally sorted output always matches `sorted()`, across many
  random inputs and chunk sizes that exercise both the run-
  generation and k-way merge phases under varied conditions.

## Known limitations

- Operates on newline-separated integers specifically; sorting
  other data types or formats would need adapting the file
  reading/writing, not just passing a different comparator.
- `chunk_size` must be chosen manually based on the available
  memory and expected value size - there is no automatic sizing
  based on actual system memory.
