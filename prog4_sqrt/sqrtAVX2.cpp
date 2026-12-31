#include <immintrin.h>
#include <math.h>

// Hand-written AVX2 version of sqrt_ispc: Newton's method on 1/x^2 - S = 0,
// eight values at a time. A lane stops updating once it has converged, and the
// block finishes when every lane is done.
void sqrtAVX2(int N, float initialGuess, const float* values, float* output) {
  const __m256 threshold = _mm256_set1_ps(0.00001f);
  const __m256 one = _mm256_set1_ps(1.f);
  const __m256 three = _mm256_set1_ps(3.f);
  const __m256 half = _mm256_set1_ps(0.5f);
  const __m256 signBit = _mm256_set1_ps(-0.f);

  int i = 0;
  for (; i + 8 <= N; i += 8) {
    __m256 x = _mm256_loadu_ps(values + i);
    __m256 guess = _mm256_set1_ps(initialGuess);

    while (true) {
      __m256 error = _mm256_sub_ps(
          _mm256_mul_ps(_mm256_mul_ps(guess, guess), x), one);
      __m256 active = _mm256_cmp_ps(_mm256_andnot_ps(signBit, error),
                                    threshold, _CMP_GT_OQ);
      if (_mm256_movemask_ps(active) == 0)
        break;

      __m256 cube = _mm256_mul_ps(
          _mm256_mul_ps(_mm256_mul_ps(x, guess), guess), guess);
      __m256 next = _mm256_mul_ps(
          _mm256_sub_ps(_mm256_mul_ps(three, guess), cube), half);
      guess = _mm256_blendv_ps(guess, next, active);
    }

    _mm256_storeu_ps(output + i, _mm256_mul_ps(x, guess));
  }

  // Scalar tail for N not divisible by 8.
  for (; i < N; i++) {
    float x = values[i];
    float guess = initialGuess;
    while (fabsf(guess * guess * x - 1.f) > 0.00001f)
      guess = (3.f * guess - x * guess * guess * guess) * 0.5f;
    output[i] = x * guess;
  }
}
