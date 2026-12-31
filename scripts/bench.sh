#!/usr/bin/env bash
# Re-runs every measurement used in docs/ and writes the raw output to
# docs/results/. Run from any directory, on an otherwise idle machine.
#
#   scripts/bench.sh            all programs
#   scripts/bench.sh 1 3        only programs 1 and 3
#
# REPS (default 3) is how many times each configuration is launched. The graphs
# and tables use the best run of each.
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)
out="$root/docs/results"
reps=${REPS:-3}
mkdir -p "$out"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

build() { make -C "$1" clean >/dev/null && make -C "$1" "${@:2}" >/dev/null 2>&1; }

# Copies the tree as it was at the commit whose subject matches $1.
snapshot() {
  local commit
  commit=$(git -C "$root" log --format=%H -n1 --grep="$1")
  mkdir -p "$tmp/$2"
  git -C "$root" archive "$commit" | tar -x -C "$tmp/$2"
}

machine() {
  lscpu | grep -E '^(Model name|CPU\(s\)|Core|Thread|L1d|L2|L3)'
  uname -r
  g++ --version | head -1
  ispc --version
  echo "load at start: $(cut -d' ' -f1-3 /proc/loadavg)"
}

prog1() {
  snapshot "prog1: block decomposition" block
  build "$tmp/block/prog1_mandelbrot_threads"
  build "$root/prog1_mandelbrot_threads"
  for name in block interleaved; do
    dir="$root/prog1_mandelbrot_threads"
    [ $name = block ] && dir="$tmp/block/prog1_mandelbrot_threads"
    for view in 1 2; do
      for t in 1 2 3 4 5 6 7 8 12 16 24 32; do
        for _ in $(seq "$reps"); do
          echo "## $name view=$view threads=$t"
          (cd "$dir" && ./mandelbrot -v $view -t $t)
        done
      done
    done
  done > "$out/prog1.txt"
}

prog2() {
  local header="$root/prog2_vecintrin/CS149intrin.h"
  cp "$header" "$tmp/CS149intrin.h"
  for w in 2 4 8 16; do
    sed -i "s/^#define VECTOR_WIDTH .*/#define VECTOR_WIDTH $w/" "$header"
    build "$root/prog2_vecintrin"
    echo "## width=$w"
    "$root/prog2_vecintrin/myexp" -s 10000
  done > "$out/prog2.txt"
  cp "$tmp/CS149intrin.h" "$header"
  build "$root/prog2_vecintrin"
}

prog3() {
  local dir="$root/prog3_mandelbrot_ispc"
  local flags="-O3 --target=avx2-i32x8 --arch=x86-64 --opt=disable-fma --pic"
  for n in 2 6 12 24 36 48 64 100 200 400; do
    build "$dir" ISPCFLAGS="$flags -DTASK_COUNT=$n"
    for view in 1 2; do
      for _ in $(seq "$reps"); do
        echo "## tasks=$n view=$view"
        (cd "$dir" && ./mandelbrot_ispc -v $view --tasks)
      done
    done
  done > "$out/prog3.txt"
  build "$dir"
}

prog4() {
  build "$root/prog4_sqrt"
  for mode in random best worst; do
    for _ in $(seq "$reps"); do
      echo "## $mode"
      "$root/prog4_sqrt/sqrt" $mode
    done
  done > "$out/prog4.txt"
}

prog5() {
  build "$root/prog5_saxpy"
  for _ in $(seq "$reps"); do
    echo "## run"
    "$root/prog5_saxpy/saxpy"
  done > "$out/prog5.txt"
}

prog6() {
  snapshot "prog6: add synthetic data" serial
  build "$tmp/serial/prog6_kmeans"
  build "$root/prog6_kmeans"
  for _ in $(seq "$reps"); do
    echo "## serial"
    (cd "$tmp/serial/prog6_kmeans" && ./kmeans --synthetic)
    echo "## parallel"
    (cd "$root/prog6_kmeans" && ./kmeans --synthetic)
    # the parallel version must end in exactly the same clustering
    cmp "$tmp/serial/prog6_kmeans/end.log" "$root/prog6_kmeans/end.log"
  done > "$out/prog6.txt"
}

machine > "$out/machine.txt"
for p in "${@:-1 2 3 4 5 6}"; do
  for n in $p; do
    echo "running program $n"
    "prog$n"
  done
done
