#include <immintrin.h>
#include <stdint.h>
#include <thread>
#include <vector>

// saxpy using AVX2 with non-temporal (streaming) stores. A normal store first
// reads the destination cache line from memory; a streaming store writes it
// without that read, cutting memory traffic from 4 units per element to 3.
static void saxpyRange(int begin, int end, float scale, const float* X,
                       const float* Y, float* result) {
  const __m256 a = _mm256_set1_ps(scale);
  int i = begin;

  // Streaming stores require a 32 byte aligned destination.
  for (; i < end && (reinterpret_cast<uintptr_t>(result + i) & 31); i++)
    result[i] = scale * X[i] + Y[i];

  for (; i + 8 <= end; i += 8) {
    __m256 product = _mm256_mul_ps(a, _mm256_loadu_ps(X + i));
    _mm256_stream_ps(result + i,
                     _mm256_add_ps(product, _mm256_loadu_ps(Y + i)));
  }

  for (; i < end; i++)
    result[i] = scale * X[i] + Y[i];

  _mm_sfence();
}

void saxpyStream(int N, float scale, const float* X, const float* Y,
                 float* result, int numThreads) {
  std::vector<std::thread> workers;
  int span = N / numThreads;

  for (int t = 1; t < numThreads; t++) {
    int end = (t == numThreads - 1) ? N : (t + 1) * span;
    workers.emplace_back(saxpyRange, t * span, end, scale, X, Y, result);
  }
  saxpyRange(0, numThreads == 1 ? N : span, scale, X, Y, result);

  for (auto& worker : workers)
    worker.join();
}
