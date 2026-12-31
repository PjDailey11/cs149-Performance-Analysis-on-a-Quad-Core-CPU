# Program 5: saxpy

Code: [`prog5_saxpy/`](../prog5_saxpy)

## Problem

`result = scale * X + Y` over 20 million floats. There is one multiply and one add
for every three array elements, so the loop mostly moves memory.

## Results

Fastest of three launches. Raw output: [`results/prog5.txt`](results/prog5.txt).

| Version | Time | Speedup over single-core ISPC |
|---|---|---|
| ISPC, 1 core | 9.21 ms | 1.00x |
| ISPC, 64 tasks | 5.90 ms | 1.56x |
| AVX2 streaming stores, 1 thread | 6.42 ms | 1.43x |
| AVX2 streaming stores, 12 threads | 5.73 ms | 1.61x |

**Why tasks give only 1.56x on 6 cores.** The work is independent and perfectly
balanced, but every core shares one memory system, and it is close to saturated
with little help. **Near linear speedup is not possible** by rearranging the
threading, because the data for each iteration has to come from DRAM.

## Why TOTAL_BYTES is 4 * N * sizeof(float) (extra credit)

Per element the program reads `X` and reads `Y`, then writes `result`. With a
normal write-back cache, a store to a line that is not cached first reads that
line from memory (read for ownership). The line is written back later. So
`result` costs two transfers, for four in total.

## Streaming stores (extra credit)

[`saxpyStream.cpp`](../prog5_saxpy/saxpyStream.cpp) writes with
`_mm256_stream_ps`, which skips the read for ownership and leaves three transfers
per element. That predicts about 4/3 = 1.33x.

- On one thread it measured 1.43x. The extra may come from other differences
  between the intrinsics loop and ISPC's code; I did not separate them.
- On 12 threads it is only slightly faster than on one, and about the same as the
  64-task version. Memory bandwidth is still the limit.

So the gain is real for a single thread and small once all cores are busy. The
"GB/s" figure printed for the stream runs counts three transfers per element,
while the ISPC lines count four.
