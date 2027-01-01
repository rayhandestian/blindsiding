//! Fast solver for the lookahead stack-sorting game.
//!
//! k stacks in series, a permutation of 1..n on the input, a sorter that sees
//! the next `ell` input items, and an adversary that reveals items as late as
//! it may. The sorter wins if it can always finish with 1..n on the output.
//!
//! Positions are stored with values relabelled so that the next value wanted
//! on the output is always 1. A position is then (stacks, window, N) where N
//! is the number of values not yet output; the unrevealed values are whatever
//! part of 1..N is in neither the stacks nor the window. Positions reached
//! for different train lengths coincide, so the table is shared.
//!
//! Independent of reference/ref.py, which is the specification.

use std::collections::HashSet;

pub mod promise;
use std::hash::{BuildHasherDefault, Hasher};

pub const MAXK: usize = 4;
pub const MAXN: usize = 24;

#[derive(Default, Clone, Copy)]
pub struct Mix(u64);
impl Hasher for Mix {
    fn finish(&self) -> u64 {
        self.0
    }
    fn write(&mut self, bytes: &[u8]) {
        for &b in bytes {
            self.0 = (self.0 ^ b as u64).wrapping_mul(0x100000001b3);
        }
    }
    fn write_u128(&mut self, x: u128) {
        let a = x as u64;
        let b = (x >> 64) as u64;
        let mut h = a.wrapping_mul(0x9E3779B97F4A7C15) ^ b.wrapping_mul(0xC2B2AE3D27D4EB4F);
        h ^= h >> 29;
        h = h.wrapping_mul(0xBF58476D1CE4E5B9);
        h ^= h >> 32;
        self.0 = h;
    }
}
type Set = HashSet<u128, BuildHasherDefault<Mix>>;

#[derive(Clone, Copy)]
pub struct State {
    pub k: u8,
    pub n: u8,
    pub len: [u8; MAXK],
    pub st: [[u8; MAXN]; MAXK],
    pub wlen: u8,
    pub win: [u8; MAXN],
    pub rem: u32,
    /// how many values have been output since the start (not part of the key)
    pub out: u8,
}

impl State {
    pub fn new(k: usize, n: usize) -> State {
        State {
            k: k as u8,
            n: n as u8,
            len: [0; MAXK],
            st: [[0; MAXN]; MAXK],
            wlen: 0,
            win: [0; MAXN],
            rem: if n == 0 { 0 } else { (1u32 << n) - 1 },
            out: 0,
        }
    }
    #[inline]
    pub fn top(&self, i: usize) -> u8 {
        if self.len[i] == 0 {
            0
        } else {
            self.st[i][self.len[i] as usize - 1]
        }
    }
    #[inline]
    pub fn push(&mut self, i: usize, v: u8) {
        self.st[i][self.len[i] as usize] = v;
        self.len[i] += 1;
    }
    #[inline]
    pub fn pop(&mut self, i: usize) -> u8 {
        self.len[i] -= 1;
        self.st[i][self.len[i] as usize]
    }
    /// Pass value 1 to the output while it is on top of a stack; relabel.
    /// Returns true if stack 1 lost an item.
    pub fn normalize(&mut self) -> bool {
        let k = self.k as usize;
        let mut touched_first = false;
        loop {
            let mut found = false;
            for i in 0..k {
                if self.top(i) == 1 {
                    self.len[i] -= 1;
                    if i == 0 {
                        touched_first = true;
                    }
                    for a in 0..k {
                        for b in 0..self.len[a] as usize {
                            self.st[a][b] -= 1;
                        }
                    }
                    for b in 0..self.wlen as usize {
                        self.win[b] -= 1;
                    }
                    self.rem >>= 1;
                    self.n -= 1;
                    self.out += 1;
                    found = true;
                    break;
                }
            }
            if !found {
                break;
            }
        }
        // The largest remaining value at the bottom of the last stack is inert:
        // it leaves last and nothing can be placed under it.
        let last = k - 1;
        while self.len[last] > 0 && self.st[last][0] == self.n {
            for b in 1..self.len[last] as usize {
                self.st[last][b - 1] = self.st[last][b];
            }
            self.len[last] -= 1;
            self.n -= 1;
        }
        touched_first
    }
    /// Stacks only (used for the static test).
    pub fn pack_stacks(&self) -> u128 {
        let mut key: u128 = 0;
        let mut sh = 0;
        for i in 0..self.k as usize {
            for b in 0..self.len[i] as usize {
                key |= (self.st[i][b] as u128) << sh;
                sh += 5;
            }
            sh += 5;
        }
        key
    }
    /// Stacks, window and N.
    pub fn pack(&self) -> u128 {
        let mut key: u128 = 0;
        let mut sh = 0;
        for i in 0..self.k as usize {
            for b in 0..self.len[i] as usize {
                key |= (self.st[i][b] as u128) << sh;
                sh += 5;
            }
            sh += 5;
        }
        for b in 0..self.wlen as usize {
            key |= (self.win[b] as u128) << sh;
            sh += 5;
        }
        debug_assert!(sh <= 120);
        key | ((self.n as u128) << 120)
    }
}

/// Open-addressing table of positions. Each slot holds the packed position
/// (always nonzero) with the result in bit 127.
pub struct Table {
    slots: Vec<u128>,
    mask: usize,
    pub count: usize,
}
pub const RES: u128 = 1u128 << 127;
#[inline]
pub fn hash128(x: u128) -> u64 {
    let a = x as u64;
    let b = (x >> 64) as u64;
    let mut h = a.wrapping_mul(0x9E3779B97F4A7C15) ^ b.wrapping_mul(0xC2B2AE3D27D4EB4F);
    h ^= h >> 29;
    h = h.wrapping_mul(0xBF58476D1CE4E5B9);
    h ^= h >> 32;
    h
}
impl Table {
    pub fn new(bits: u32) -> Table {
        Table { slots: vec![0u128; 1usize << bits], mask: (1usize << bits) - 1, count: 0 }
    }
    #[inline]
    pub fn get(&self, key: u128) -> Option<bool> {
        let mut i = hash128(key) as usize & self.mask;
        loop {
            let s = self.slots[i];
            if s == 0 {
                return None;
            }
            if s & !RES == key {
                return Some(s & RES != 0);
            }
            i = (i + 1) & self.mask;
        }
    }
    pub fn insert(&mut self, key: u128, val: bool) {
        if (self.count + 1) * 10 > self.slots.len() * 7 {
            self.grow();
        }
        let mut i = hash128(key) as usize & self.mask;
        loop {
            let s = self.slots[i];
            if s == 0 {
                self.slots[i] = key | if val { RES } else { 0 };
                self.count += 1;
                return;
            }
            if s & !RES == key {
                return;
            }
            i = (i + 1) & self.mask;
        }
    }
    fn grow(&mut self) {
        let old = std::mem::take(&mut self.slots);
        let nl = old.len() * 2;
        self.slots = vec![0u128; nl];
        self.mask = nl - 1;
        self.count = 0;
        for s in old {
            if s != 0 {
                let key = s & !RES;
                let mut i = hash128(key) as usize & self.mask;
                while self.slots[i] != 0 {
                    i = (i + 1) & self.mask;
                }
                self.slots[i] = s;
                self.count += 1;
            }
        }
    }
    pub fn iter(&self) -> impl Iterator<Item = (u128, bool)> + '_ {
        self.slots.iter().filter(|&&s| s != 0).map(|&s| (s & !RES, s & RES != 0))
    }
}

const CACHE_BITS: u32 = 23;

pub struct Solver {
    pub k: usize,
    pub ell: usize,
    pub memo: Table,
    /// lossy cache of exact static results, keyed by the pattern of the stacks
    cache: Vec<u128>,
    pub nodes: u64,
    pub static_calls: u64,
    pub static_nodes: u64,
    pub hist: [u64; 16],
    pub lost: u64,
    pub lost_cands: u64,
    /// positions with fewer unrevealed-or-visible items than this are not stored
    pub store_min: usize,
}

impl Solver {
    pub fn new(k: usize, ell: usize) -> Solver {
        Solver {
            k,
            ell,
            memo: Table::new(16),
            cache: vec![0u128; 1usize << CACHE_BITS],
            nodes: 0,
            static_calls: 0,
            static_nodes: 0,
            hist: [0; 16],
            lost: 0,
            lost_cands: 0,
            store_min: 0,
        }
    }

    /// Can the stacks be emptied in increasing order with no more input?
    /// Only the relative order of the items matters, so the stacks are first
    /// reduced to their pattern. Exact; the cache only saves time.
    pub fn unloadable(&mut self, s: &State) -> bool {
        let k = self.k;
        let last = k - 1;
        for b in 1..s.len[last] as usize {
            if s.st[last][b] > s.st[last][b - 1] {
                return false;
            }
        }
        let mut total = 0;
        let mut present: u32 = 0;
        for i in 0..k {
            total += s.len[i];
            for b in 0..s.len[i] as usize {
                present |= 1u32 << s.st[i][b];
            }
        }
        if total == s.len[last] {
            return true;
        }
        // reduce to pattern
        let mut t = *s;
        t.wlen = 0;
        for i in 0..k {
            for b in 0..t.len[i] as usize {
                let v = t.st[i][b];
                t.st[i][b] = (present & ((1u32 << v) - 1)).count_ones() as u8 + 1;
            }
        }
        self.static_calls += 1;
        self.unload_rec(&mut t, 1)
    }

    /// Stacks hold a pattern on the values lo..; lo is the smallest present.
    fn unload_rec(&mut self, s: &mut State, mut lo: u8) -> bool {
        let k = self.k;
        let last = k - 1;
        // eager output
        loop {
            let mut found = false;
            for i in 0..k {
                if s.top(i) == lo {
                    s.len[i] -= 1;
                    lo += 1;
                    found = true;
                    break;
                }
            }
            if !found {
                break;
            }
        }
        let mut total = 0;
        for i in 0..k {
            total += s.len[i];
        }
        if total == s.len[last] {
            // everything left is in the last stack, which is kept decreasing
            return true;
        }
        // lo is buried in the last stack: lost
        for b in 0..s.len[last] as usize {
            if s.st[last][b] == lo {
                return false;
            }
        }
        let key = s.pack_stacks() | ((lo as u128) << 120);
        let slot = hash128(key) as usize & ((1usize << CACHE_BITS) - 1);
        let c = self.cache[slot];
        if c & !RES == key {
            return c & RES != 0;
        }
        self.static_nodes += 1;
        let mut res = false;
        // moves, later stacks first
        for i in (0..k - 1).rev() {
            if s.len[i] == 0 {
                continue;
            }
            let v = s.top(i);
            if i + 1 == last && s.len[last] > 0 && v > s.top(last) {
                continue; // would bury a smaller item in the last stack
            }
            let mut t = *s;
            t.len[i] -= 1;
            t.push(i + 1, v);
            if self.unload_rec(&mut t, lo) {
                res = true;
                break;
            }
        }
        self.cache[slot] = key | if res { RES } else { 0 };
        res
    }

    /// Positions the sorter may choose to be in before the next take.
    /// Only positions that are the start, or were produced by a step that
    /// removed an item from stack 1, are returned: any other reachable
    /// position can still be reached after the take.
    pub fn candidates(&mut self, s: &State, all: bool) -> Vec<State> {
        let k = self.k;
        let mut seen: Set = Set::default();
        let mut out: Vec<State> = Vec::new();
        let mut queue: Vec<State> = Vec::new();
        seen.insert(s.pack());
        out.push(*s);
        queue.push(*s);
        let mut head = 0;
        let mut cand_keys: Set = Set::default();
        cand_keys.insert(s.pack());
        while head < queue.len() {
            let u = queue[head];
            head += 1;
            for i in 0..k - 1 {
                if u.len[i] == 0 {
                    continue;
                }
                let mut t = u;
                let v = t.pop(i);
                t.push(i + 1, v);
                let touched = t.normalize() || i == 0;
                if !self.unloadable(&t) {
                    continue;
                }
                let key = t.pack();
                if seen.insert(key) {
                    queue.push(t);
                }
                if (touched || all) && cand_keys.insert(key) {
                    out.push(t);
                }
            }
        }
        out
    }

    /// Sorter to move in position s. True if the sorter can always finish.
    pub fn win(&mut self, s0: &State) -> bool {
        let mut s = *s0;
        s.normalize();
        if !self.unloadable(&s) {
            return false;
        }
        if s.wlen == 0 && s.rem == 0 {
            return true;
        }
        // Positions with few unrevealed items are cheap to redo and are most of
        // the positions there are; they are not stored.
        let store = s.rem.count_ones() as usize + s.wlen as usize >= self.store_min;
        let key = s.pack();
        if store {
            if let Some(r) = self.memo.get(key) {
                return r;
            }
        }
        self.nodes += 1;
        // Doing nothing before the take is right most of the time; try it
        // before working out the other options.
        let mut res = self.adversary_fails(&s);
        if res {
            self.hist[0] += 1;
        } else {
            let cands = self.candidates(&s, false);
            for (idx, c) in cands.iter().enumerate().skip(1) {
                if self.adversary_fails(c) {
                    res = true;
                    self.hist[idx.min(15)] += 1;
                    break;
                }
            }
            if !res {
                self.lost += 1;
                self.lost_cands += cands.len() as u64;
            }
        }
        if store {
            self.memo.insert(key, res);
        }
        res
    }

    /// True if every continuation the adversary can choose is a sorter win.
    pub fn adversary_fails(&mut self, c: &State) -> bool {
        if self.ell == 0 {
            let mut r = c.rem;
            // try large values first: they tend to be the awkward ones
            while r != 0 {
                let b = 31 - r.leading_zeros();
                r &= !(1u32 << b);
                let mut t = *c;
                t.rem &= !(1u32 << b);
                t.push(0, (b + 1) as u8);
                if !self.win(&t) {
                    return false;
                }
            }
            true
        } else {
            let mut t = *c;
            let x = t.win[0];
            for b in 1..t.wlen as usize {
                t.win[b - 1] = t.win[b];
            }
            t.wlen -= 1;
            t.push(0, x);
            if t.rem == 0 {
                return self.win(&t);
            }
            let mut r = t.rem;
            while r != 0 {
                let b = 31 - r.leading_zeros();
                r &= !(1u32 << b);
                let mut u = t;
                u.rem &= !(1u32 << b);
                u.win[u.wlen as usize] = (b + 1) as u8;
                u.wlen += 1;
                if !self.win(&u) {
                    return false;
                }
            }
            true
        }
    }

    /// Does the sorter win for train length n?
    pub fn sorter_wins(&mut self, n: usize) -> bool {
        let s = State::new(self.k, n);
        if self.ell == 0 {
            return self.win(&s);
        }
        let w = self.ell.min(n);
        self.initial(&s, w)
    }

    pub fn initial(&mut self, s: &State, left: usize) -> bool {
        if left == 0 {
            return self.win(s);
        }
        let mut r = s.rem;
        while r != 0 {
            let b = 31 - r.leading_zeros();
            r &= !(1u32 << b);
            let mut t = *s;
            t.rem &= !(1u32 << b);
            t.win[t.wlen as usize] = (b + 1) as u8;
            t.wlen += 1;
            if !self.initial(&t, left - 1) {
                return false;
            }
        }
        true
    }
}

