# Program 6: speeding up K-means

Code: [`prog6_kmeans/kmeansThread.cpp`](../prog6_kmeans/kmeansThread.cpp)

## Data set

The course's `data.dat` is on Stanford servers, which I cannot access. These runs
use the generator that ships in `main.cpp`, enabled with `./kmeans --synthetic`:
M = 1,000,000 points, N = 100 dimensions, K = 3 clusters, epsilon = 0.1, fixed
seed. **The speedup here is not comparable to the course's 2.1x target**, because
the data is different.

## Step 1: measure

I added a timer around each of the three phases. Serial version, 22 iterations:

| Phase | Time | Share |
|---|---|---|
| computeAssignments | 90.8 s | 75% |
| computeCost | 30.0 s | 25% |
| computeCentroids | 0.7 s | under 1% |

## Step 2: choose what to parallelize

Only one function may be parallelized, and `computeAssignments` is the largest.
It loops over K = 3 clusters and M = 1,000,000 points. Splitting over K would use
at most 3 threads, so I split over M.

Each thread gets its own range of points and writes only its own entries of
`clusterAssignments`, so no synchronization is needed. I also swapped the loops to
point-outer, cluster-inner, which replaces the `minDist` array of M doubles with a
single local variable. I did not time that change separately.

## Step 3: result

| | computeAssignments | Total |
|---|---|---|
| Serial | 90.8 s | 121.4 s |
| 12 threads | 16.0 s | 46.9 s |
| Speedup | 5.7x | **2.59x** |

Both versions take 22 iterations, and their `end.log` files (a 1% sample of
assignments plus the final centroids) are identical.

## What limits it

With 75% of the time parallelized, Amdahl's law caps the total speedup near 4x
even with unlimited cores. `computeCost`, still serial, is now most of the run.

`dist` is also slow for what it does. The compiler emits a real call to the libm
`pow` function for `pow(x[i] - y[i], 2)` instead of one multiply, which I
confirmed in the object file. The handout allows editing `dist`, but I kept it
unchanged so that the before and after numbers isolate the effect of threading.
Replacing the call with a multiply is the first thing to try next; I have not
measured it.
