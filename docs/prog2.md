# Program 2: vectorizing with SIMD intrinsics

Code: [`prog2_vecintrin/main.cpp`](../prog2_vecintrin/main.cpp)

## Problem

Raise each `values[i]` to the integer power `exponents[i]` and clamp the result at
9.999999, using the course's simulated vector instructions. Elements in one vector
need different numbers of multiplications, so control flow has to become masks.

## clampedExpVector

1. Build a `valid` mask of `min(VECTOR_WIDTH, N - i)` lanes. This handles a final
   partial vector without writing past the array.
2. Load `x` and the exponent `count`, and set `result` to 1.
3. While any lane has `count > 0`: multiply `result` by `x` and decrement `count`,
   only in those lanes.
4. Set lanes where `result > 9.999999` to the limit, then store the valid lanes.

Starting at 1 means an exponent of 0 needs no special case.

## Utilization by vector width

`./myexp -s 10000`:

| Vector width | Vector instructions | Lane utilization |
|---|---|---|
| 2 | 162515 | 79.8% |
| 4 | 94571 | 72.1% |
| 8 | 51627 | 68.1% |
| 16 | 26967 | 66.3% |

![Lane utilization by vector width](prog2_utilization.png)

**Utilization falls as the width grows.** The multiply loop runs until the largest
exponent in the vector is finished, and lanes with smaller exponents sit idle for
the rest. Exponents are drawn uniformly from 0 to 9, so a wider vector is more
likely to contain a large one, and the gap between the typical lane and the
slowest lane grows. The fall flattens because the largest exponent cannot exceed 9.

The instruction count still drops by almost half at each doubling, so wider
vectors remain much faster despite wasting more lanes.

## arraySumVector (extra credit)

- Add the array into a vector of partial sums: `N / VECTOR_WIDTH` steps.
- Repeat `hadd` then `interleave` `log2(VECTOR_WIDTH)` times. `hadd` sums
  neighbouring lanes and `interleave` brings different sums next to each other.
  Every lane then holds the total.

This adds the values in a different order than the serial loop. Float addition is
not associative, so the two results can differ slightly. They agree within the
test's tolerance for the sizes tested.

## Checks

All widths (2, 4, 8, 16) pass at N = 3, 16, 17, 64 and 10000. The array sum runs
only when `N` is a multiple of the width, as the handout allows.
