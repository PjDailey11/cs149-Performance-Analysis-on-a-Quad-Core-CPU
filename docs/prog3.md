# Program 3: Mandelbrot with ISPC

Code: [`prog3_mandelbrot_ispc/mandelbrot.ispc`](../prog3_mandelbrot_ispc/mandelbrot.ispc)

## Part 1: SIMD on one core

ISPC compiles for 8-wide AVX2, so the ideal speedup is 8x.

| View | Speedup, 1 core |
|---|---|
| 1 | 3.65x |
| 2 | 2.85x |

The 8 pixels in a gang run together until the last one finishes. Lanes whose pixel
escaped early are masked off and do nothing. This costs most where neighbouring
pixels have very different iteration counts, which is along the boundary of the
set. View 2 is a zoom full of boundary detail, and its speedup is lower.

## Part 2: tasks

The starter code launches 2 tasks, one per half of the image. I made the count a
compile-time setting and measured it:

| Tasks | View 1 | View 2 |
|---|---|---|
| 2 | 6.96x | 4.72x |
| 6 | 11.4x | 9.66x |
| 12 | 19.9x | 12.4x |
| 24 | 30.4x | 17.3x |
| 48 | 31.2x | 22.4x |
| 100 | **32.0x** | 24.2x |
| 200 | 32.3x | 25.2x |
| 400 | 31.9x | 25.4x |

![Speedup by task count](prog3_tasks.png)

Speedup is the fastest serial time over the fastest task time, 5 launches per
setting, with other processes running on the machine.

**Why many more tasks than threads.** With 12 tasks on 12 hardware threads, each
thread gets one band of rows and the slowest band decides the run time. With many
small tasks, a thread that finishes early takes another one. The gain levels off
once tasks are small enough to balance. I chose 100 (8 rows each): it is on the
flat part of the curve for view 1, and going further changes little.

## Threads against ISPC tasks (extra credit)

`std::thread` creates an operating system thread, with its own stack and
scheduling state, and `join` waits for that specific thread. An ISPC task is a
unit of work handed to a runtime that runs it on a pool of worker threads, and all
tasks launched by a function are joined before it returns.

Launching 10,000 tasks mostly adds 10,000 queue entries. Creating 10,000 threads
pays for 10,000 stacks and kernel objects, then spends time context switching
among them, and may hit a system limit. Tasks say what can run in parallel.
Threads say how many things exist.
