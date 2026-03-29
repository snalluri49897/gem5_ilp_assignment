/*
 * ilp_benchmark.c
 * Benchmark program for ILP experiments in gem5.
 * Exercises integer arithmetic, floating-point, and memory operations.
 */

#include <stdio.h>
#include <stdlib.h>
#include <math.h>

#define ARRAY_SIZE 1024

int arr_a[ARRAY_SIZE];
int arr_b[ARRAY_SIZE];
int arr_c[ARRAY_SIZE];
double farr_a[ARRAY_SIZE];
double farr_b[ARRAY_SIZE];

/* Integer-heavy loop: tests integer ILP */
void integer_workload() {
    int i;
    for (i = 0; i < ARRAY_SIZE; i++) {
        arr_a[i] = i * 3 + 7;
        arr_b[i] = i * 5 + 11;
    }
    for (i = 0; i < ARRAY_SIZE; i++) {
        arr_c[i] = arr_a[i] + arr_b[i] - (arr_a[i] / 2);
    }
}

/* Floating-point loop: tests FP ILP */
void float_workload() {
    int i;
    for (i = 0; i < ARRAY_SIZE; i++) {
        farr_a[i] = (double)i * 1.5 + 2.7;
        farr_b[i] = (double)i * 3.2 - 1.1;
    }
    double sum = 0.0;
    for (i = 0; i < ARRAY_SIZE; i++) {
        sum += farr_a[i] * farr_b[i];
    }
    /* Prevent optimization from removing sum */
    if (sum > 1e15) printf("Large sum\n");
}

/* Branch-heavy loop: tests branch prediction */
void branch_workload() {
    int i, result = 0;
    for (i = 0; i < ARRAY_SIZE; i++) {
        if (arr_a[i] % 2 == 0) {
            result += arr_a[i];
        } else {
            result -= arr_b[i];
        }
        if (arr_c[i] > 500) {
            result *= 2;
        }
    }
    if (result != 0) printf("Branch result: %d\n", result);
}

/* Memory-intensive loop: tests memory ILP */
void memory_workload() {
    int i;
    int *dyn_a = (int *)malloc(ARRAY_SIZE * sizeof(int));
    int *dyn_b = (int *)malloc(ARRAY_SIZE * sizeof(int));
    for (i = 0; i < ARRAY_SIZE; i++) {
        dyn_a[i] = arr_a[i] + arr_c[i];
        dyn_b[i] = arr_b[i] - arr_c[i];
    }
    free(dyn_a);
    free(dyn_b);
}

int main() {
    printf("Starting ILP benchmark...\n");
    integer_workload();
    float_workload();
    branch_workload();
    memory_workload();
    printf("Benchmark complete.\n");
    return 0;
}
