// Independent checker: k stacks in series, sorter with lookahead L vs adaptive adversary.
// Written from SPEC.md only.  (scratch_buggy_v1/game_v1_buggy.cpp is an earlier draft with a bug in undoing "out";
// it is kept only as a record and must not be used.)
//
// Usage:
//   game W k L n            decide W(k,L,n)            (unrestricted game)
//   game Wseq k L nmax      decide W(k,L,n) for n = 1..nmax in one process (table shared when relabel=1)
//   game R k L file         decide the restricted game on the family F read from file
//   game count k n          number of trains of length n sortable offline by k stacks
//   game list k n           print the trains of length n sortable offline by k stacks
//   game c k L nmax         for n=1..nmax: restricted game on F = {offline k-sortable trains of length n}
//   game sortable k file    how many trains in file are offline sortable by k stacks
//
// Options (after the positional arguments), each "name=value".  Every one of the "shortcuts" can be
// switched off, and the result must not change.
//   greedy=0|1   shortcut G: while the top of Sk is the next number needed, play "out" (nothing else is considered)
//   dead=0|1     shortcut D: a move that puts a larger item on top of a smaller item in Sk is treated as losing
//   relabel=0|1  shortcut R: (unrestricted game only) subtract the number m of items already output from
//                every label and key the table by (n-m, ...); the table is then shared between different n
//   closed=0|1   shortcut C: a position is lost if its stacks + visible window alone (all unseen items
//                deleted, rest renumbered) cannot be sorted
//   closed1=0|1  shortcut C1: same, keeping one unseen item at the end of the queue (default off: not worth it)
//   empty=0|1    shortcut E: if S1 is empty and the queue is not, only "take" is considered
//   etc=0|1      before searching the replies to a move, look all of them up in the table (order only)
//   adv=0|1      order in which the adversary's choices are tried (0 ascending, 1 descending)   (order only)
//   orde=, ordf= order in which sorter moves are tried when S1 is empty / not empty              (order only)
//                letters: t take, a shift 1, b shifts 2..k-1, u all shifts upward, d all shifts downward
//   compact=0|1  use 64-bit keys when they fit (unrestricted game with relabel=1), else 128-bit keys
//   maxmb=N      the table may grow to at most N megabytes; after that old entries get overwritten
//   tablemb=N    allocate a table of N megabytes at once (no growing)
//   timelimit=S  give up after S seconds
//   verify=1     (debug) after every recursive call check that the position was restored exactly
// Defaults: greedy=1 dead=1 relabel=1 closed=1 closed1=0 empty=1 etc=1 adv=1 orde=bt ordf=abt compact=1 maxmb=2048

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <array>
#include <string>
#include <algorithm>
#include <chrono>
#include <fstream>
#include <sstream>
#include <iostream>
#include <sys/mman.h>

typedef unsigned __int128 u128;
static const int MAXN = 15;   // items are 1..15 (one nibble each)
static const int MAXK = 4;

// ---------------- options ----------------
static int optGreedy = 1, optDead = 1, optRelabel = 1, optClosed = 1, optClosed1 = 0, optEmpty = 1, optEtc = 1;
static int optAdv = 1, optCompact = 1, optVerify = 0;
static long optMaxMB = 2048, optTableMB = 0;
static double optTimeLimit = 0;
static const char* optOrdEmpty = "bt";
static const char* optOrdFull = "abt";

static double now() {
    return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();
}
static double tStart;

// ---------------- position ----------------
static int n, k, L;
static uint8_t st[MAXK][MAXN + 1];
static int sz[MAXK];                       // stacks; st[i][sz[i]-1] is the top of S(i+1)
static int m;                              // number of items already output (they are 1..m)
static uint8_t pre[MAXN + 1];              // revealed items in order of revelation
static int r;                              // number of revealed items
static int t;                              // number of taken items: pre[0..t) taken, pre[t..r) = visible window
static uint32_t unseen;                    // bit x set <=> item x not yet revealed
static int qlen;                           // number of items that pass through the queue in total (n in the real game)
static bool closedMode = false;            // true while a "closed" sub-position (shortcut C) is being evaluated
// restricted game
static bool restricted = false;
static std::vector<std::array<int, MAXN + 1>> trie;  // trie[node][x] = child reached by revealing x (0 = none)
static int node;                           // current trie node (1 = root)

static inline bool outAvail() { return sz[k - 1] > 0 && st[k - 1][sz[k - 1] - 1] == m + 1; }
static inline void doOut() { sz[k - 1]--; m++; }
static inline void undoOut() { st[k - 1][sz[k - 1]++] = (uint8_t)m; m--; }   // the item that left was number m

// ---------------- hash table ----------------
// Maps key -> 1 bit.  Two storage layouts:
//   wide    : one u128 per slot = (key << 1) | value      (key < 2^127, key != 0)
//   compact : one u64 per slot = key (key != 0), value in a separate bit array
// Linear probing.  When the table may not grow any more ("lossy" mode) a new entry overwrites one of the
// 8 slots starting at its home slot; a lookup then inspects those 8 slots only.  Because the full key is
// stored and compared, a lookup can never return the value of a different position; an overwritten
// position is simply searched again.
static bool tCompact = false, tLossy = false, tFixed = false;
static uint64_t* t64 = nullptr;
static uint64_t* tbits = nullptr;
static u128* t128 = nullptr;
static uint64_t tslots = 0, tcount = 0, tOverwrites = 0, tRot = 0;
static bool keyHasWindow = false;   // compact keys: is there a window-length field
static int keyNmax = 0;             // compact keys: width of the item field in nibbles

static void* bigAlloc(uint64_t bytes) {
    void* p = mmap(nullptr, bytes, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (p == MAP_FAILED) { fprintf(stderr, "FATAL: cannot allocate %llu bytes\n", (unsigned long long)bytes); exit(3); }
    madvise(p, bytes, MADV_HUGEPAGE);
    return p;   // zero filled
}
static void bigFree(void* p, uint64_t bytes) { if (p) munmap(p, bytes); }
static inline uint64_t slotBytes() { return tCompact ? 8 : 16; }

static inline uint64_t mix(u128 x) {
    uint64_t a = (uint64_t)x, b = (uint64_t)(x >> 64);
    a ^= b * 0x9E3779B97F4A7C15ULL;
    a ^= a >> 30; a *= 0xBF58476D1CE4E5B9ULL;
    a ^= a >> 27; a *= 0x94D049BB133111EBULL;
    a ^= a >> 31;
    return a;
}
static inline uint64_t home(u128 key) { return (uint64_t)(((u128)mix(key) * tslots) >> 64); }

static void tableAllocate(uint64_t slots) {
    tslots = slots;
    if (tCompact) {
        t64 = (uint64_t*)bigAlloc(slots * 8);
        tbits = (uint64_t*)bigAlloc((slots / 64 + 1) * 8);
    } else
        t128 = (u128*)bigAlloc(slots * 16);
}
static void tableRelease() {
    if (t64) bigFree(t64, tslots * 8);
    if (tbits) bigFree(tbits, (tslots / 64 + 1) * 8);
    if (t128) bigFree(t128, tslots * 16);
    t64 = nullptr; tbits = nullptr; t128 = nullptr;
}
// (re)start with an empty table.  compactOK says whether the keys of this run fit the compact layout.
static void tableInit(bool compactOK) {
    tableRelease();
    tCompact = compactOK; tLossy = false; tcount = 0; tOverwrites = 0;
    if (optTableMB > 0) { tFixed = true; tableAllocate((uint64_t)optTableMB * 1048576 / slotBytes()); }
    else { tFixed = false; tableAllocate(1 << 16); }
}
static inline void rawInsert(u128 key, int v) {   // key known to be absent, table not full
    uint64_t h = home(key);
    if (tCompact) {
        while (t64[h]) { if (++h == tslots) h = 0; }
        t64[h] = (uint64_t)key;
        if (v) tbits[h >> 6] |= (uint64_t)1 << (h & 63); else tbits[h >> 6] &= ~((uint64_t)1 << (h & 63));
    } else {
        while (t128[h]) { if (++h == tslots) h = 0; }
        t128[h] = (key << 1) | (u128)(v & 1);
    }
}
static void tableGrow() {
    uint64_t oldSlots = tslots, newSlots = tslots * 2;
    // while rehashing, old and new table exist together
    if (tFixed || (oldSlots + newSlots) * slotBytes() > (uint64_t)optMaxMB * 1048576 * 3 / 2) {
        tLossy = true;
        fprintf(stderr, "note: table full (%llu slots, %llu entries); old entries will now be overwritten\n",
                (unsigned long long)tslots, (unsigned long long)tcount);
        return;
    }
    uint64_t* o64 = t64; uint64_t* obits = tbits; u128* o128 = t128;
    t64 = nullptr; tbits = nullptr; t128 = nullptr;
    tableAllocate(newSlots);
    if (tCompact) {
        for (uint64_t i = 0; i < oldSlots; i++) if (o64[i]) rawInsert(o64[i], (int)(obits[i >> 6] >> (i & 63) & 1));
        bigFree(o64, oldSlots * 8); bigFree(obits, (oldSlots / 64 + 1) * 8);
    } else {
        for (uint64_t i = 0; i < oldSlots; i++) if (o128[i]) rawInsert(o128[i] >> 1, (int)(o128[i] & 1));
        bigFree(o128, oldSlots * 16);
    }
}
static inline void tablePrefetch(u128 key) {
    uint64_t h = home(key);
    if (tCompact) __builtin_prefetch(&t64[h]); else __builtin_prefetch(&t128[h]);
}
static inline int tableGet(u128 key) {
    uint64_t h = home(key);
    if (tCompact) {
        uint64_t k64 = (uint64_t)key;
        for (int probe = 0; !tLossy || probe < 8; probe++) {
            uint64_t e = t64[h];
            if (!e) return -1;
            if (e == k64) return (int)(tbits[h >> 6] >> (h & 63) & 1);
            if (++h == tslots) h = 0;
        }
    } else {
        for (int probe = 0; !tLossy || probe < 8; probe++) {
            u128 e = t128[h];
            if (!e) return -1;
            if ((e >> 1) == key) return (int)(e & 1);
            if (++h == tslots) h = 0;
        }
    }
    return -1;
}
static inline void tablePut(u128 key, int v) {
    if (tCompact && (key >> 64) != 0) { fprintf(stderr, "INTERNAL ERROR: compact key too wide\n"); exit(4); }
    if (!tLossy && (tcount + 1) * 10 > tslots * 8) tableGrow();
    if (!tLossy) { rawInsert(key, v); tcount++; return; }
    // lossy mode: first empty slot among the 8, else overwrite one of them
    uint64_t h0 = home(key), h = h0;
    int freeAt = -1;
    for (int probe = 0; probe < 8; probe++) {
        bool empty = tCompact ? (t64[h] == 0) : (t128[h] == 0);
        if (empty) { freeAt = probe; break; }
        if (++h == tslots) h = 0;
    }
    if (freeAt < 0) { h = h0 + (tRot++ & 7); if (h >= tslots) h -= tslots; tOverwrites++; }
    else tcount++;
    if (tCompact) {
        t64[h] = (uint64_t)key;
        if (v) tbits[h >> 6] |= (uint64_t)1 << (h & 63); else tbits[h >> 6] &= ~((uint64_t)1 << (h & 63));
    } else
        t128[h] = (key << 1) | (u128)(v & 1);
}

// ---------------- key ----------------
// Wide key = sequence of nibbles:
//     marker (1 = real position, 2 = closed sub-position), header, S1 items, 0, S2 items, 0, ..., Sk items, 0,
//     then the window items (unrestricted) or a 32-bit trie node id (restricted).
//   header = m (no relabel) or n-m (relabel; then every item has m subtracted).
//   The leading marker makes the nibble sequence recoverable from the number; exactly k zeros follow the
//   header before the tail, so distinct positions have distinct keys.
//   Unrestricted: (m, stacks, window) determine the unseen set (everything above m that is not listed) and t, r.
//   Restricted: the trie node determines the whole revealed prefix, and t = m + total stack size.
// Compact key (only unrestricted + relabel), fields from the top:
//     n-m (4 bits), |S1|, ..., |S(k-1)| (4 bits each), [window length (4 bits) if keyHasWindow],
//     then 4*keyNmax bits holding the items of S1, ..., Sk, window, in that order, right aligned, each - m.
//   Every item nibble is non-zero, so the number of items is recoverable, hence also |Sk|.
//   In this layout a closed sub-position is keyed exactly like the real position that has the same
//   stacks and queue and nothing unseen; that is the same game situation, so sharing the entry is sound.
static inline u128 makeKey() {
    if (tCompact) {
        int off = m;
        if (!keyHasWindow && r != t) { fprintf(stderr, "INTERNAL ERROR: window without window field\n"); exit(4); }
        uint64_t x = (uint64_t)(n - m);
        for (int i = 0; i + 1 < k; i++) x = (x << 4) | (uint64_t)sz[i];
        if (keyHasWindow) x = (x << 4) | (uint64_t)(r - t);
        uint64_t items = 0;
        for (int i = 0; i < k; i++)
            for (int j = 0; j < sz[i]; j++) items = (items << 4) | (uint64_t)(st[i][j] - off);
        for (int j = t; j < r; j++) items = (items << 4) | (uint64_t)(pre[j] - off);
        return (u128)((x << (4 * keyNmax)) | items);
    }
    u128 x = closedMode ? 2 : 1;
    int off = 0;
    if (!restricted && optRelabel) { off = m; x = (x << 4) | (u128)(n - m); }
    else x = (x << 4) | (u128)m;
    for (int i = 0; i < k; i++) {
        for (int j = 0; j < sz[i]; j++) x = (x << 4) | (u128)(st[i][j] - off);
        x <<= 4;
    }
    if (restricted) x = (x << 32) | (u128)(uint32_t)node;
    else
        for (int j = t; j < r; j++) x = (x << 4) | (u128)(pre[j] - off);
    return x;
}
// Can the unrestricted game (kk stacks, trains up to nn, window field or not) use compact keys?
static bool compactFits(int kk, int nn, bool window) {
    return optCompact && optRelabel && nn >= 1 && 4 + 4 * (kk - 1) + (window ? 4 : 0) + 4 * nn <= 64;
}

// ---------------- debugging aid ----------------
struct Snapshot {
    int n, k, L, m, r, t, qlen, node; uint32_t unseen; bool closedMode, restricted;
    int sz[MAXK]; uint8_t st[MAXK][MAXN + 1]; uint8_t pre[MAXN + 1];
};
static void snap(Snapshot& s) {
    memset(&s, 0, sizeof(s));
    s.n = n; s.k = k; s.L = L; s.m = m; s.r = r; s.t = t; s.qlen = qlen; s.node = node; s.unseen = unseen;
    s.closedMode = closedMode; s.restricted = restricted;
    for (int i = 0; i < k; i++) { s.sz[i] = sz[i]; for (int j = 0; j < sz[i]; j++) s.st[i][j] = st[i][j]; }
    for (int j = 0; j < r; j++) s.pre[j] = pre[j];
}
static void checkSame(const Snapshot& a, const char* where) {
    Snapshot b; snap(b);
    if (memcmp(&a, &b, sizeof(Snapshot)) != 0) { fprintf(stderr, "INTERNAL ERROR: position not restored (%s)\n", where); exit(4); }
}

// ---------------- search ----------------
static uint64_t statNew = 0, statWin = 0, statLossSearch = 0, statLossClosed = 0, statClosedStates = 0, statCalls = 0;
static bool solve();
static bool solveCore();
static int peek();

static void checkTime() {
    if (optTimeLimit > 0 && now() - tStart > optTimeLimit) {
        printf("ABORTED: time limit of %.0f s reached; no result (table entries=%llu)\n", optTimeLimit,
               (unsigned long long)tcount);
        exit(5);
    }
}

// ----- shortcut C: closed sub-position -----
// Forget every unseen item: keep only the stacks and the visible window (which becomes the whole remaining
// queue), renumbered 1..j in the same relative order, nothing output yet.  If that fully-known position
// cannot be sorted, the real position is lost (delete the unseen items from any successful run of the
// real position and you get a successful run of the closed one).
struct ClosedSave {
    int n, m, t, r, L, qlen, node; uint32_t unseen; bool restricted;
    uint8_t st[MAXK][MAXN + 1]; uint8_t pre[MAXN + 1];
};
static inline void enterClosed(ClosedSave& s) {
    s.n = n; s.m = m; s.t = t; s.r = r; s.L = L; s.qlen = qlen; s.node = node; s.unseen = unseen; s.restricted = restricted;
    memcpy(s.st, st, sizeof(st)); memcpy(s.pre, pre, sizeof(pre));
    uint32_t present = 0;
    for (int i = 0; i < k; i++) for (int j = 0; j < sz[i]; j++) present |= 1u << st[i][j];
    for (int j = t; j < r; j++) present |= 1u << pre[j];
    uint8_t rank[MAXN + 2]; int cnt = 0;
    for (int x = 1; x <= MAXN; x++) if (present >> x & 1) rank[x] = (uint8_t)++cnt;
    for (int i = 0; i < k; i++) for (int j = 0; j < sz[i]; j++) st[i][j] = rank[s.st[i][j]];
    int w = 0;
    for (int j = s.t; j < s.r; j++) pre[w++] = rank[s.pre[j]];
    n = cnt; m = 0; t = 0; r = w; qlen = w; L = 0; unseen = 0; restricted = false; closedMode = true;
}
static inline void leaveClosed(const ClosedSave& s) {
    closedMode = false;
    n = s.n; m = s.m; t = s.t; r = s.r; L = s.L; qlen = s.qlen; node = s.node; unseen = s.unseen; restricted = s.restricted;
    memcpy(st, s.st, sizeof(st)); memcpy(pre, s.pre, sizeof(pre));
}
static bool closedLost() {
    ClosedSave s;
    enterClosed(s);
    bool win = solve();
    leaveClosed(s);
    return !win;
}
// Shortcut C1: as C but keep ONE unseen item x, placed at the end of the queue (after the window).
static bool closed1Lost() {
    bool lost = false;
    for (int x = 1; x <= n && !lost; x++) if (unseen >> x & 1) {
        pre[r++] = (uint8_t)x;
        lost = closedLost();
        r--;
    }
    return lost;
}
static inline bool closedApplies() { return optClosed && !closedMode && unseen != 0; }

// ask the CPU to fetch the table slots that peek() will read for the current position
static void prefetchPeek() {
    int c = 0;
    if (optGreedy) while (outAvail()) { doOut(); c++; }
    if (m < n) {
        tablePrefetch(makeKey());
        if (closedApplies()) {
            ClosedSave s; enterClosed(s);
            int c2 = 0;
            if (optGreedy) while (outAvail()) { doOut(); c2++; }
            if (m < n) tablePrefetch(makeKey());
            while (c2--) undoOut();
            leaveClosed(s);
        }
    }
    while (c--) undoOut();
}

// Cheap look at the current position: 1 = known win, 0 = known loss, -1 = not known yet.
// Never searches the real game (it may solve a closed sub-position, shortcut C).
static int peek() {
    int c = 0;
    if (optGreedy) while (outAvail()) { doOut(); c++; }
    int v;
    if (m == n) v = 1;
    else {
        v = tableGet(makeKey());
        if (v < 0 && closedApplies() && closedLost()) v = 0;
    }
    while (c--) undoOut();
    return v;
}

// ----- the moves -----
static inline bool deadPush(int i, int x) {   // shortcut D: would pushing x on stack index i bury a smaller item in Sk?
    return optDead && i == k - 1 && sz[i] > 0 && x > st[i][sz[i] - 1];
}
// mode 0: search the position after the move; mode 1: peek at it; mode 2: prefetch for a later peek
static int afterTake(int mode) {
    int x = pre[t];
    if (deadPush(0, x)) return 0;
    st[0][sz[0]++] = (uint8_t)x; t++;
    int v = -1;
    if (mode == 0) v = solve() ? 1 : 0; else if (mode == 1) v = peek(); else prefetchPeek();
    t--; sz[0]--;
    return v;
}
static int afterShift(int i, int mode) {
    int x = st[i][sz[i] - 1];
    if (deadPush(i + 1, x)) return 0;
    sz[i]--; st[i + 1][sz[i + 1]++] = (uint8_t)x;
    int v = -1;
    if (mode == 0) v = solve() ? 1 : 0; else if (mode == 1) v = peek(); else prefetchPeek();
    sz[i + 1]--; st[i][sz[i]++] = (uint8_t)x;
    return v;
}

// value of the sorter move "take": true = the sorter still wins whatever the adversary reveals
static bool takeMove() {
    int target = std::min(n, t + 1 + L);   // number of items that must be revealed once the take is done
    if (r >= target) return afterTake(0) == 1;
    // The adversary reveals exactly one more item (with L = 0 this is the item being taken).
    // pass -1: prefetch.  pass 0: only look the resulting positions up; stop if one is known lost.
    // pass 1: search those not already known to be won.
    uint32_t knownWin = 0;
    for (int pass = optEtc ? -1 : 1; pass < 2; pass++) {
        for (int idx = 1; idx <= n; idx++) {
            int x = optAdv ? (n + 1 - idx) : idx;
            if (knownWin >> x & 1) continue;
            int save = node;
            if (restricted) { int c = trie[node][x]; if (!c) continue; node = c; }
            else if (!(unseen >> x & 1)) continue;
            pre[r++] = (uint8_t)x; unseen &= ~(1u << x);
            int v = afterTake(pass == -1 ? 2 : (pass == 0 ? 1 : 0));
            unseen |= (1u << x); r--; node = save;
            if (pass == -1) continue;
            if (v == 0) return false;
            if (v == 1) knownWin |= 1u << x;
        }
    }
    return true;
}

// true <=> the sorter, to move, wins from the current position
static bool solve() {
    Snapshot sn;
    if (optVerify) snap(sn);
    bool res;
    if (optGreedy) {   // shortcut G
        int c = 0;
        while (outAvail()) { doOut(); c++; }
        res = solveCore();
        while (c--) undoOut();
    } else
        res = solveCore();
    if (optVerify) checkSame(sn, "solve");
    return res;
}

static bool solveCore() {
    if (m == n) return true;   // everything is on the output, in order
    u128 key = makeKey();
    int v = tableGet(key);
    if (v >= 0) return v != 0;
    if ((++statCalls & 0xFFFFF) == 0) checkTime();
    if (closedApplies()) {
        if (closedLost()) { statLossClosed++; return false; }   // not stored: cheap to find again
        if (optClosed1 && closed1Lost()) { statLossClosed++; tablePut(key, 0); return false; }
    }
    bool res = false;
    if (optEmpty && sz[0] == 0 && t < qlen) {
        // shortcut E
        res = takeMove();
    } else {
        // out (only reached with greedy=0): the only "out" that does not lose at once is that of the
        // next number needed
        if (outAvail()) { doOut(); res = solve(); undoOut(); }
        // first only look up the positions after each shift: if one is already known won, we are done;
        // those already known lost are not searched again.
        uint32_t shiftLost = 0;
        if (optEtc && !res)
            for (int i = 0; i <= k - 2 && !res; i++) if (sz[i] > 0) {
                int pv = afterShift(i, 1);
                if (pv == 1) res = true; else if (pv == 0) shiftLost |= 1u << i;
            }
        // order in which the sorter's moves are tried; affects speed only
        const char* ord = sz[0] == 0 ? optOrdEmpty : optOrdFull;
        bool didTake = false; uint32_t didShift = 0;
        for (int pass = 0; pass < 2 && !res; pass++) {
            // pass 0 follows the requested order; pass 1 makes sure no move was left out by the order string
            const char* p = pass == 0 ? ord : "ut";
            for (; *p && !res; p++) {
                if (*p == 't') {
                    if (t < qlen && !didTake) { didTake = true; res = takeMove(); }
                } else {
                    int lo = 0, hi = k - 2, step = 1;
                    if (*p == 'a') hi = std::min(hi, 0); else if (*p == 'b') lo = 1; else if (*p == 'd') step = -1;
                    for (int i = (step > 0 ? lo : hi); i >= lo && i <= hi && !res; i += step)
                        if (sz[i] > 0 && !(didShift >> i & 1)) {
                            didShift |= 1u << i;
                            if (!(shiftLost >> i & 1)) res = afterShift(i, 0) == 1;
                        }
                }
            }
        }
    }
    statNew++;
    if (closedMode) statClosedStates++; else if (res) statWin++; else statLossSearch++;
    tablePut(key, res);
    return res;
}

// Before the first sorter move the adversary reveals the first min(L, n) items, one by one.
static bool initialReveal() {
    if (r >= std::min(L, n)) return solve();
    for (int idx = 1; idx <= n; idx++) {
        int x = optAdv ? (n + 1 - idx) : idx;
        int save = node;
        if (restricted) { int c = trie[node][x]; if (!c) continue; node = c; }
        else if (!(unseen >> x & 1)) continue;
        pre[r++] = (uint8_t)x; unseen &= ~(1u << x);
        bool w = initialReveal();
        unseen |= (1u << x); r--; node = save;
        if (!w) return false;
    }
    return true;
}

static void resetPosition() {
    for (int i = 0; i < MAXK; i++) sz[i] = 0;
    memset(st, 0, sizeof(st)); memset(pre, 0, sizeof(pre));
    m = 0; r = 0; t = 0; qlen = n; closedMode = false;
    unseen = 0;
    for (int x = 1; x <= n; x++) unseen |= 1u << x;
    node = 1;
}

// ---------------- unrestricted ----------------
// (the caller has initialised the table)
static bool W(int kk, int LL, int nn) {
    k = kk; L = LL; n = nn; restricted = false;
    resetPosition();
    return initialReveal();
}
static void initGameTable(int kk, int LL, int nmax) {
    keyHasWindow = LL > 0 || optClosed1; keyNmax = nmax;
    tableInit(compactFits(kk, nmax, keyHasWindow));
}

// ---------------- restricted ----------------
static void buildTrie(const std::vector<std::vector<int>>& F) {
    trie.clear();
    std::array<int, MAXN + 1> z; z.fill(0);
    trie.push_back(z);  // index 0 unused (= "no child")
    trie.push_back(z);  // index 1 = root
    for (auto& p : F) {
        int cur = 1;
        for (int x : p) {
            if (!trie[cur][x]) { trie.push_back(z); trie[cur][x] = (int)trie.size() - 1; }
            cur = trie[cur][x];
        }
    }
}
static bool Rgame(int kk, int LL, const std::vector<std::vector<int>>& F) {
    k = kk; L = LL; n = (int)F[0].size(); restricted = true;
    buildTrie(F);
    resetPosition();
    tableInit(false);
    return initialReveal();
}

// ---------------- offline sortability ----------------
// A single fixed train, everything revealed from the start: the adversary never has a choice.
// Uses the unrestricted machinery with r = n (key = (m, stacks, rest of the queue)); the table may be
// shared between trains because the key contains the whole remaining queue.
static bool sortableOffline(int kk, const std::vector<int>& p) {
    k = kk; n = (int)p.size(); L = n; restricted = false;
    resetPosition();
    for (int i = 0; i < n; i++) pre[i] = (uint8_t)p[i];
    r = n; unseen = 0;
    return solve();
}
static void initOfflineTable(int kk, int nn) {
    keyHasWindow = true; keyNmax = nn;
    tableInit(compactFits(kk, nn, true));
}
static std::vector<std::vector<int>> sortableList(int kk, int nn) {
    std::vector<std::vector<int>> F;
    std::vector<int> p(nn);
    for (int i = 0; i < nn; i++) p[i] = i + 1;
    initOfflineTable(kk, nn);
    do {
        if (sortableOffline(kk, p)) F.push_back(p);
    } while (std::next_permutation(p.begin(), p.end()));
    return F;
}

static std::vector<std::vector<int>> readFamily(const char* fn) {
    std::vector<std::vector<int>> F;
    std::ifstream in(fn);
    if (!in) { fprintf(stderr, "cannot open %s\n", fn); exit(2); }
    std::string line;
    while (std::getline(in, line)) {
        std::istringstream ss(line);
        std::vector<int> p; int x;
        while (ss >> x) p.push_back(x);
        if (p.empty()) continue;
        F.push_back(p);
    }
    if (F.empty()) { fprintf(stderr, "empty family\n"); exit(2); }
    size_t len = F[0].size();
    if (len > (size_t)MAXN) { fprintf(stderr, "train too long\n"); exit(2); }
    for (auto& p : F) {
        if (p.size() != len) { fprintf(stderr, "trains of different lengths\n"); exit(2); }
        std::vector<int> q = p; std::sort(q.begin(), q.end());
        for (size_t i = 0; i < len; i++) if (q[i] != (int)i + 1) { fprintf(stderr, "not a permutation\n"); exit(2); }
    }
    return F;
}

static void printStats() {
    if (!getenv("GAME_STATS")) return;
    fprintf(stderr, "stats: stored=%llu (win=%llu lossSearch=%llu closedSub=%llu) lossClosed(not stored)=%llu overwrites=%llu %s\n",
            (unsigned long long)statNew, (unsigned long long)statWin, (unsigned long long)statLossSearch,
            (unsigned long long)statClosedStates, (unsigned long long)statLossClosed, (unsigned long long)tOverwrites,
            tCompact ? "compact-keys" : "wide-keys");
}

int main(int argc, char** argv) {
    if (argc < 2) { fprintf(stderr, "see source for usage\n"); return 2; }
    std::string cmd = argv[1];
    std::vector<std::string> pos;
    for (int i = 2; i < argc; i++) {
        std::string a = argv[i];
        size_t e = a.find('=');
        if (e == std::string::npos) { pos.push_back(a); continue; }
        std::string nm = a.substr(0, e), vs = a.substr(e + 1); long val = atol(vs.c_str());
        if (nm == "greedy") optGreedy = (int)val;
        else if (nm == "dead") optDead = (int)val;
        else if (nm == "relabel") optRelabel = (int)val;
        else if (nm == "closed") optClosed = (int)val;
        else if (nm == "closed1") optClosed1 = (int)val;
        else if (nm == "empty") optEmpty = (int)val;
        else if (nm == "etc") optEtc = (int)val;
        else if (nm == "adv") optAdv = (int)val;
        else if (nm == "compact") optCompact = (int)val;
        else if (nm == "verify") optVerify = (int)val;
        else if (nm == "maxmb") optMaxMB = val;
        else if (nm == "tablemb") optTableMB = val;
        else if (nm == "timelimit") optTimeLimit = (double)val;
        else if (nm == "orde") optOrdEmpty = strdup(vs.c_str());
        else if (nm == "ordf") optOrdFull = strdup(vs.c_str());
        else { fprintf(stderr, "unknown option %s\n", nm.c_str()); return 2; }
    }
    tStart = now();
    double t0 = tStart;
    if (cmd == "W" && pos.size() == 3) {
        int kk = atoi(pos[0].c_str()), LL = atoi(pos[1].c_str()), nn = atoi(pos[2].c_str());
        if (kk < 1 || kk > MAXK || nn < 1 || nn > MAXN || LL < 0) { fprintf(stderr, "bad args\n"); return 2; }
        initGameTable(kk, LL, nn);
        bool w = W(kk, LL, nn);
        printf("W(%d,%d,%d) = %s   stored=%llu  time=%.2fs\n", kk, LL, nn, w ? "TRUE" : "FALSE",
               (unsigned long long)statNew, now() - t0);
    } else if (cmd == "Wseq" && pos.size() == 3) {
        int kk = atoi(pos[0].c_str()), LL = atoi(pos[1].c_str()), nmax = atoi(pos[2].c_str());
        if (kk < 1 || kk > MAXK || nmax < 1 || nmax > MAXN || LL < 0) { fprintf(stderr, "bad args\n"); return 2; }
        initGameTable(kk, LL, nmax);
        for (int nn = 1; nn <= nmax; nn++) {
            double t1 = now();
            if (!optRelabel) tableInit(false);   // without relabelling, entries for one n mean nothing for another
            bool w = W(kk, LL, nn);
            printf("W(%d,%d,%d) = %s   stored(cumulative)=%llu  time=%.2fs\n", kk, LL, nn, w ? "TRUE" : "FALSE",
                   (unsigned long long)statNew, now() - t1);
            fflush(stdout);
        }
    } else if (cmd == "R" && pos.size() == 3) {
        int kk = atoi(pos[0].c_str()), LL = atoi(pos[1].c_str());
        if (kk < 1 || kk > MAXK || LL < 0) { fprintf(stderr, "bad args\n"); return 2; }
        auto F = readFamily(pos[2].c_str());
        bool w = Rgame(kk, LL, F);
        printf("R(k=%d,L=%d,%s; |F|=%zu, n=%d) = %s   stored=%llu  time=%.2fs\n", kk, LL, pos[2].c_str(), F.size(),
               n, w ? "SOME SORTER SORTS ALL OF F" : "NO SORTER SORTS ALL OF F", (unsigned long long)statNew,
               now() - t0);
    } else if ((cmd == "count" || cmd == "list") && pos.size() == 2) {
        int kk = atoi(pos[0].c_str()), nn = atoi(pos[1].c_str());
        if (kk < 1 || kk > MAXK || nn < 1 || nn > MAXN) { fprintf(stderr, "bad args\n"); return 2; }
        auto F = sortableList(kk, nn);
        if (cmd == "list") {
            for (auto& p : F) { for (size_t i = 0; i < p.size(); i++) printf(i ? " %d" : "%d", p[i]); printf("\n"); }
        } else
            printf("sortable(k=%d,n=%d) = %zu   stored=%llu  time=%.2fs\n", kk, nn, F.size(),
                   (unsigned long long)statNew, now() - t0);
    } else if (cmd == "c" && pos.size() == 3) {
        int kk = atoi(pos[0].c_str()), LL = atoi(pos[1].c_str()), nmax = atoi(pos[2].c_str());
        if (kk < 1 || kk > MAXK || nmax < 1 || nmax > MAXN || LL < 0) { fprintf(stderr, "bad args\n"); return 2; }
        for (int nn = 1; nn <= nmax; nn++) {
            double t1 = now();
            auto F = sortableList(kk, nn);
            uint64_t before = statNew;
            bool w = Rgame(kk, LL, F);
            printf("k=%d L=%d n=%d |F|=%zu : %s   stored=%llu  time=%.2fs\n", kk, LL, nn, F.size(),
                   w ? "some sorter sorts all of F" : "NO sorter sorts all of F", (unsigned long long)(statNew - before),
                   now() - t1);
            fflush(stdout);
            if (!w) { printf("c(%d,%d) = %d\n", kk, LL, nn); break; }
            if (nn == nmax) printf("c(%d,%d) > %d\n", kk, LL, nn);
        }
    } else if (cmd == "sortable" && pos.size() == 2) {
        int kk = atoi(pos[0].c_str());
        auto F = readFamily(pos[1].c_str());
        initOfflineTable(kk, (int)F[0].size());
        size_t cnt = 0;
        for (auto& p : F) if (sortableOffline(kk, p)) cnt++;
        printf("%zu of %zu trains in %s are offline sortable by %d stacks\n", cnt, F.size(), pos[1].c_str(), kk);
    } else {
        fprintf(stderr, "bad command\n");
        return 2;
    }
    printStats();
    return 0;
}
