// WIDE-KEY variant of offline2.cpp (string keys, n up to 30). offline2.cpp packs a state
// into 64 bits and is only valid for n <= 14; this one is used for longer trains.
// Referee's own brute force, written from SPEC.md only.
// Two stacks in series (A = S1, B = S2). Offline sortability of a given train,
// optionally with the first decision forced:
//   mode 0: no constraint
//   mode 1: the first item has been shifted off S1 before the second item is taken
//   mode 2: the first item is still on S1 when the second item is taken
// No pruning at all except: an "out" is made only when the top of B is the next
// number the output needs (SPEC: any other out loses). In particular the
// "B must be decreasing" fact (F1) is NOT used unless -DUSE_F1 is given.
//
// Sub-commands:
//   offline2 train MODE p1 p2 ... pn      -> prints 1/0 and number of states visited
//   offline2 count N                      -> number of length-N trains sortable offline
//   offline2 twins N                      -> search for "twins" of length N (see PROOFS.md sec. 4)
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <unordered_set>
#include <string>
#include <algorithm>
#include <cstdint>
using namespace std;

static int n, p[32], mode_;
static int A[32], B[32], la, lb;
static unordered_set<string> dead;
static long long visited;

static inline string key(int i) {
    string k;
    k.push_back((char)i); k.push_back((char)la);
    for (int t = 0; t < la; t++) k.push_back((char)A[t]);
    for (int t = 0; t < lb; t++) k.push_back((char)B[t]);
    return k;
}

// i = number of items taken; o = next number the output needs
static bool go(int i, int o) {
    if (o == n + 1) return true;
    string k = key(i);
    if (dead.count(k)) return false;
    visited++;
    // out
    if (lb > 0 && B[lb - 1] == o) {
        lb--;
        bool r = go(i, o + 1);
        B[lb++] = o;
        if (r) return true;
    }
    // shift
    if (la > 0) {
        int x = A[la - 1];
#ifdef USE_F1
        if (lb == 0 || B[lb - 1] > x)
#endif
        {
            la--; B[lb++] = x;
            bool r = go(i, o);
            lb--; A[la++] = x;
            if (r) return true;
        }
    }
    // take
    if (i < n) {
        bool allowed = true;
        if (i == 1) {
            bool onA = (la == 1); // the only item in the machine is the first item
            if (mode_ == 1 && onA) allowed = false;
            if (mode_ == 2 && !onA) allowed = false;
        }
        if (allowed) {
            A[la++] = p[i];
            bool r = go(i + 1, o);
            la--;
            if (r) return true;
        }
    }
    dead.insert(k);
    return false;
}

static bool solve(int mode) {
    mode_ = mode; la = lb = 0; dead.clear(); visited = 0;
    return go(0, 1);
}

int main(int argc, char **argv) {
    if (argc < 3) return 1;
    if (!strcmp(argv[1], "train")) {
        int mode = atoi(argv[2]);
        n = argc - 3;
        for (int i = 0; i < n; i++) p[i] = atoi(argv[3 + i]);
        bool r = solve(mode);
        printf("%d %lld\n", r ? 1 : 0, visited);
        return 0;
    }
    if (!strcmp(argv[1], "count")) {
        n = atoi(argv[2]);
        for (int i = 0; i < n; i++) p[i] = i + 1;
        long long c = 0;
        do { if (solve(0)) c++; } while (next_permutation(p, p + n));
        printf("n=%d sortable offline by 2 stacks: %lld\n", n, c);
        return 0;
    }
    if (!strcmp(argv[1], "twins")) {
        // Two trains that agree in their first n-2 items, are both sortable, and
        // for which neither forced first decision works for both.
        n = atoi(argv[2]);
        int q[32];
        for (int i = 0; i < n; i++) q[i] = i + 1;
        long long pairs = 0, twins = 0, both_sortable = 0;
        do {
            if (q[n - 2] > q[n - 1]) continue; // each pair once
            memcpy(p, q, sizeof(p));
            bool s1 = solve(1), s2 = solve(2);
            swap(p[n - 2], p[n - 1]);
            bool t1 = solve(1), t2 = solve(2);
            pairs++;
            if ((s1 || s2) && (t1 || t2)) {
                both_sortable++;
                if (!(s1 && t1) && !(s2 && t2)) {
                    twins++;
                    if (twins <= 10) {
                        printf("twin:");
                        for (int i = 0; i < n; i++) printf(" %d", q[i]);
                        printf("  (shift-first ok: %d/%d, leave ok: %d/%d)\n", s1, t1, s2, t2);
                    }
                }
            }
        } while (next_permutation(q, q + n));
        printf("n=%d pairs=%lld both_sortable=%lld twins=%lld\n", n, pairs, both_sortable, twins);
        return 0;
    }
    return 1;
}
