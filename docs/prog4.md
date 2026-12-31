# Program 4: iterative sqrt

Code: [`prog4_sqrt/`](../prog4_sqrt)

## Problem

Compute the square root of 20 million floats with Newton's method on
`1/x^2 - S = 0`. The number of iterations depends on the input: none for `S = 1`,
many for values near 3.

## Results

`./sqrt random|best|worst`, fastest of three launches, each of which takes the
fastest of three runs. Raw output: [`results/prog4.txt`](results/prog4.txt).

| Input | Serial | ISPC, 1 core | ISPC, tasks | Hand AVX2, 1 core |
|---|---|---|---|---|
| random in (0, 3) | 731.1 ms | 187.7 ms (3.96x) | 19.0 ms (39.3x) | 158.2 ms (4.82x) |
| best: all 2.999 | 1389.7 ms | 304.4 ms (5.03x) | 34.9 ms (44.8x) | 221.1 ms (6.61x) |
| worst: one 2.999 per 8 | 198.6 ms | 299.8 ms (0.73x) | 34.8 ms (6.47x) | 214.7 ms (0.98x) |

Each speedup is measured against the serial run of the same launch.

**Random input.** SIMD gives about 4x of an ideal 8x. Tasks add roughly another
10x on 6 cores and 12 hardware threads.

**Best case.** Every lane needs the same, large number of iterations, so no lane
waits and SIMD speedup rises from 3.96x to 5.03x. The multi-core factor (task
time against single-core ISPC time) does not improve: about 9x, against about 10x
for random input. The change in input helps SIMD efficiency, not core scaling.

It is still below 8x. Divergence cannot be the reason here, so the cause is in the
generated code or the hardware. I did not isolate it.

**Worst case.** One lane in each gang of 8 needs many iterations and the other 7
need none. The vector code runs as long as the slow lane, doing 8 lanes of work to
advance one. The serial code skips the easy values almost for free, so ISPC ends
up slower than serial (0.73x).

## Hand-written AVX2 (extra credit)

[`sqrtAVX2.cpp`](../prog4_sqrt/sqrtAVX2.cpp) processes 8 floats at a time. A
compare builds the mask of unconverged lanes, `movemask` ends the loop when it is
empty, and `blendv` updates only the lanes still running. Its output passes the
same check as the other versions.

It ran faster than the ISPC build on all three inputs. The two are compiled
differently, and I did not compare the generated assembly to find out why.
