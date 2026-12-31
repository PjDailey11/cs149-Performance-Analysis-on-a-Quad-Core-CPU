# Program 1: Mandelbrot with std::thread

Code: [`prog1_mandelbrot_threads/mandelbrotThread.cpp`](../prog1_mandelbrot_threads/mandelbrotThread.cpp)

## Problem

Render a 1600 x 1200 Mandelbrot image with several threads and no synchronization.
Pixel cost varies enormously: points inside the set run all 256 iterations, points
far outside stop almost immediately.

## Two decompositions

- **Block:** thread `t` computes one contiguous band of `height / T` rows. The
  last thread also takes the remainder.
- **Interleaved:** thread `t` computes rows `t, t + T, t + 2T, ...`.

The block version is in the history (`prog1: block decomposition ...`), and
`scripts/bench.sh` builds it from there for comparison.

## Speedup

![Speedup by thread count](prog1_speedup.png)

| Threads | Block, view 1 | Interleaved, view 1 | Block, view 2 | Interleaved, view 2 |
|---|---|---|---|---|
| 2 | 1.96 | 1.95 | 1.67 | 1.95 |
| 3 | 1.61 | 2.91 | 2.18 | 2.97 |
| 4 | 2.40 | 3.88 | 2.54 | 3.92 |
| 6 | 3.20 | 5.25 | 3.19 | 4.89 |
| 8 | 3.99 | 6.95 | 3.98 | 6.46 |
| 12 | 5.60 | 7.45 | 5.30 | 6.77 |
| 16 | 7.16 | 8.58 | 6.82 | 7.90 |
| 32 | 7.46 | 8.77 | 7.53 | 7.99 |

Speedup is the fastest serial time for that view divided by the fastest threaded
time, over all launches (5 per configuration).

**Measurement conditions:** other processes were using the machine during this
sweep. Taking the fastest run reduces the effect but does not remove it, so treat
differences of a few tenths as noise.

## Why block speedup is not linear

On view 1, three threads are slower than two. Per-thread times explain it (fastest
observed for each thread):

| Block, view 1 | Per-thread time (ms), thread 0 first |
|---|---|
| 3 threads | 64, 198, 65 |
| 8 threads | 5, 26, 53, 79, 80, 54, 27, 5 |

The expensive part of the set sits in the middle rows. The program finishes only
when the slowest thread does, so the middle band sets the run time while the outer
threads sit idle.

## Why interleaving fixes it

Neighbouring rows cost about the same, so dealing them out round robin gives each
thread a near equal mix. With 8 threads on view 1 the per-thread times are all
between 41 and 45 ms. The assignment is static and needs no communication, and the
same rule works for every thread count.

The handout asks for about 7x to 8x with 8 threads. I measured 6.95x on view 1 and
6.46x on view 2. This CPU has 6 cores, so 8 threads means two cores run two
threads each and those threads share execution units.

## 16 threads against 8

On a CPU with 12 hardware threads, 16 threads are faster than 8 (8.58x against
6.95x on view 1), mostly because 8 threads leave 4 hardware threads unused. 16 is
also above 12. My guess is that with other processes running, more and smaller
shares of work let the scheduler even things out. I did not test that on an idle
machine.
