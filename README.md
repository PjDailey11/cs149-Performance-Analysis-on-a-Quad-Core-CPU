# Performance analysis on a multi-core CPU

My work on [Stanford CS149 Assignment 1](https://github.com/stanford-cs149/asst1),
done as self-study: parallelism with `std::thread`, SIMD intrinsics and ISPC, with
each speedup measured and explained.

Starter code and the [assignment handout](HANDOUT.md) are by the CS149 staff.

## Results

Intel i5-12400 (6 cores, 12 threads, AVX2), Linux 6.18, g++ 16.2.1, ISPC 1.32.0.

| Program | What was done | Result | Writeup |
|---|---|---|---|
| 1. Mandelbrot, threads | Interleaved row decomposition | 6.95x on 8 threads (block: 3.99x) | [docs](docs/prog1.md) |
| 2. SIMD intrinsics | Masked `clampedExp`, log-time array sum | 79.8% to 66.3% lane use, width 2 to 16 | [docs](docs/prog2.md) |
| 3. Mandelbrot, ISPC | Tuned task count | 3.65x with SIMD, 32.0x with tasks | [docs](docs/prog3.md) |
| 4. sqrt | Best and worst case inputs, AVX2 version | 0.73x to 5.03x on one core | [docs](docs/prog4.md) |
| 5. saxpy | Streaming stores | 1.43x on one thread, bandwidth bound | [docs](docs/prog5.md) |
| 6. K-means | Profiled, parallelized one function | 2.59x total | [docs](docs/prog6.md) |

The handout targets a 4-core Stanford machine, so these numbers are not comparable
with course results. Program 6 uses generated data.

## Build and run

Needs `g++`, `make`, [ISPC](https://ispc.github.io/) and a CPU with AVX2.

```sh
cd prog1_mandelbrot_threads && make && ./mandelbrot -t 8 --view 1
cd prog2_vecintrin          && make && ./myexp -s 10000
cd prog3_mandelbrot_ispc    && make && ./mandelbrot_ispc --tasks
cd prog4_sqrt               && make && ./sqrt random   # or best, worst
cd prog5_saxpy              && make && ./saxpy
cd prog6_kmeans             && make && ./kmeans --synthetic   # needs ~1 GB of RAM
```

Each line starts from the repository root.

## Reproducing the numbers

```sh
scripts/bench.sh                       # writes docs/results/
python3 -m venv .venv && .venv/bin/pip install -r scripts/requirements.txt
.venv/bin/python scripts/plot.py       # redraws the graphs
```
