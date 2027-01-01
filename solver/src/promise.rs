//! The game restricted to a given set of trains: the adversary may only
//! present trains from the set. Used for the promise version (all trains that
//! are sortable offline) and for checking small families of trains.

use crate::*;
use std::collections::{HashMap, HashSet};

pub struct Promise {
    pub k: usize,
    pub ell: usize,
    pub n: usize,
    pub sv: Solver,
    /// prefixes (packed, original labels) of sortable trains
    pub ext: HashSet<u128>,
    pub memo: HashMap<(u128, u128), bool>,
    pub sortable: u64,
}

#[inline]
pub fn pack_prefix(p: &[u8]) -> u128 {
    assert!(p.len() <= 24);
    let mut key: u128 = (p.len() as u128) << 120;
    for (i, &v) in p.iter().enumerate() {
        key |= (v as u128) << (5 * i);
    }
    key
}

impl Promise {
    /// Offline test with the whole train visible, by the ordinary game solver.
    fn offline(&mut self, off: &mut Solver, p: &[u8]) -> bool {
        let mut s = State::new(self.k, p.len());
        s.rem = 0;
        for (i, &v) in p.iter().enumerate() {
            s.win[i] = v;
        }
        s.wlen = p.len() as u8;
        if off.memo.count > 30_000_000 {
            off.memo = Table::new(16);
        }
        off.win(&s)
    }

    pub fn build(&mut self) {
        let n = self.n;
        let mut off = Solver::new(self.k, n.max(1));
        let mut p: Vec<u8> = Vec::new();
        let mut used = vec![false; n + 1];
        self.ext.clear();
        self.sortable = 0;
        self.rec_build(&mut off, &mut p, &mut used);
    }

    fn rec_build(&mut self, off: &mut Solver, p: &mut Vec<u8>, used: &mut Vec<bool>) -> bool {
        let n = self.n;
        if p.len() == n {
            if self.offline(off, p) {
                self.sortable += 1;
                self.ext.insert(pack_prefix(p));
                return true;
            }
            return false;
        }
        let mut any = false;
        for v in 1..=n {
            if !used[v] {
                used[v] = true;
                p.push(v as u8);
                if self.rec_build(off, p, used) {
                    any = true;
                }
                p.pop();
                used[v] = false;
            }
        }
        if any {
            self.ext.insert(pack_prefix(p));
        }
        any
    }

    /// s: position in relative labels; rev: revealed items in original labels
    /// (taken items, then the window); off: how many values have been output.
    pub fn win(&mut self, s0: &State, rev: &mut Vec<u8>) -> bool {
        let mut s = *s0;
        s.normalize();
        if !self.sv.unloadable(&s) {
            return false;
        }
        if s.wlen == 0 && rev.len() == self.n {
            return true;
        }
        let key = (s.pack(), pack_prefix(rev));
        if let Some(&r) = self.memo.get(&key) {
            return r;
        }
        let cands = self.sv.candidates(&s, false);
        let mut res = false;
        for c in cands.iter() {
            if self.adversary_fails(c, rev) {
                res = true;
                break;
            }
        }
        self.memo.insert(key, res);
        res
    }

    fn adversary_fails(&mut self, c: &State, rev: &mut Vec<u8>) -> bool {
        let shift = c.out as i32;
        let n = self.n;
        let mut revealed = [false; 32];
        for &v in rev.iter() {
            revealed[v as usize] = true;
        }
        let mut t = *c;
        if self.ell > 0 {
            let x = t.win[0];
            for b in 1..t.wlen as usize {
                t.win[b - 1] = t.win[b];
            }
            t.wlen -= 1;
            t.push(0, x);
        }
        let mut any = false;
        for v in 1..=n {
            if revealed[v] {
                continue;
            }
            rev.push(v as u8);
            let ok = self.ext.contains(&pack_prefix(rev));
            if ok {
                any = true;
                let mut u = t;
                let rel = (v as i32 - shift) as u8;
                if self.ell == 0 {
                    u.push(0, rel);
                } else {
                    u.win[u.wlen as usize] = rel;
                    u.wlen += 1;
                }
                let r = self.win(&u, rev);
                if !r {
                    rev.pop();
                    return false;
                }
            }
            rev.pop();
        }
        if !any {
            // nothing more to reveal
            debug_assert!(rev.len() == n);
            if self.ell == 0 {
                return true; // cannot happen: blind take with nothing left
            }
            return self.win(&t, rev);
        }
        true
    }


    /// Precondition: the sorter loses from (s, rev). Collects a set of trains
    /// that together defeat every sorter: one adversary reply per sorter option,
    /// preferring replies that stay on trains already collected.
    fn collect(
        &mut self,
        s0: &State,
        rev: &mut Vec<u8>,
        out: &mut std::collections::BTreeSet<Vec<u8>>,
        pref: &mut HashSet<u128>,
    ) {
        let mut s = *s0;
        s.normalize();
        let n = self.n;
        if !self.sv.unloadable(&s) {
            // already lost: complete the train in the first way that keeps it sortable,
            // preferring collected trains
            let mut full = rev.clone();
            while full.len() < n {
                let mut pick = 0u8;
                for pass in 0..2 {
                    for v in 1..=n as u8 {
                        if full.contains(&v) {
                            continue;
                        }
                        full.push(v);
                        let key = pack_prefix(&full);
                        let ok = self.ext.contains(&key) && (pass == 1 || pref.contains(&key));
                        full.pop();
                        if ok {
                            pick = v;
                            break;
                        }
                    }
                    if pick != 0 {
                        break;
                    }
                }
                assert!(pick != 0);
                full.push(pick);
            }
            for i in 0..=n {
                pref.insert(pack_prefix(&full[..i]));
            }
            out.insert(full);
            return;
        }
        assert!(!(s.wlen == 0 && rev.len() == n));
        let cands = self.sv.candidates(&s, false);
        for c in cands.iter() {
            let shift = c.out as i32;
            let mut t = *c;
            if self.ell > 0 {
                let x = t.win[0];
                for b in 1..t.wlen as usize {
                    t.win[b - 1] = t.win[b];
                }
                t.wlen -= 1;
                t.push(0, x);
            }
            let mut options: Vec<u8> = Vec::new();
            for pass in 0..2 {
                for v in 1..=n as u8 {
                    if rev.contains(&v) {
                        continue;
                    }
                    rev.push(v);
                    let key = pack_prefix(rev);
                    let inpref = pref.contains(&key);
                    let ok = self.ext.contains(&key) && ((pass == 0) == inpref);
                    rev.pop();
                    if ok {
                        options.push(v);
                    }
                }
            }
            if options.is_empty() {
                assert!(self.ell > 0);
                assert!(!self.win(&t, rev));
                self.collect(&t, rev, out, pref);
                continue;
            }
            let mut done = false;
            for &v in options.iter() {
                let mut u = t;
                let rel = (v as i32 - shift) as u8;
                if self.ell == 0 {
                    u.push(0, rel);
                } else {
                    u.win[u.wlen as usize] = rel;
                    u.wlen += 1;
                }
                rev.push(v);
                if !self.win(&u, rev) {
                    self.collect(&u, rev, out, pref);
                    rev.pop();
                    done = true;
                    break;
                }
                rev.pop();
            }
            assert!(done);
        }
    }

    /// A family of sortable trains that no sorter with this lookahead sorts.
    pub fn family(&mut self) -> Vec<Vec<u8>> {
        let n = self.n;
        let mut s0 = State::new(self.k, n);
        s0.rem = 0;
        let mut out = std::collections::BTreeSet::new();
        let mut pref = HashSet::new();
        if self.ell == 0 {
            let mut rev = Vec::new();
            self.collect(&s0, &mut rev, &mut out, &mut pref);
        } else {
            let w = self.ell.min(n);
            let mut firsts: Vec<Vec<u8>> = vec![vec![]];
            for _ in 0..w {
                let mut next = Vec::new();
                for p in firsts.iter() {
                    for v in 1..=n as u8 {
                        if !p.contains(&v) {
                            let mut q = p.clone();
                            q.push(v);
                            if self.ext.contains(&pack_prefix(&q)) {
                                next.push(q);
                            }
                        }
                    }
                }
                firsts = next;
            }
            for f in firsts.iter() {
                let mut t = s0;
                for (i, &v) in f.iter().enumerate() {
                    t.win[i] = v;
                }
                t.wlen = f.len() as u8;
                let mut rev = f.clone();
                if !self.win(&t, &mut rev) {
                    self.collect(&t, &mut rev, &mut out, &mut pref);
                    break;
                }
            }
        }
        out.into_iter().collect()
    }

    pub fn sorter_wins(&mut self) -> bool {
        let n = self.n;
        let s = State::new(self.k, n);
        let mut s0 = s;
        s0.rem = 0;
        if self.ell == 0 {
            let mut rev = Vec::new();
            return self.win(&s0, &mut rev);
        }
        let w = self.ell.min(n);
        // all w-prefixes of sortable trains
        let mut firsts: Vec<Vec<u8>> = vec![vec![]];
        for _ in 0..w {
            let mut next = Vec::new();
            for p in firsts.iter() {
                for v in 1..=n as u8 {
                    if !p.contains(&v) {
                        let mut q = p.clone();
                        q.push(v);
                        if self.ext.contains(&pack_prefix(&q)) {
                            next.push(q);
                        }
                    }
                }
            }
            firsts = next;
        }
        for f in firsts.iter() {
            let mut t = s0;
            for (i, &v) in f.iter().enumerate() {
                t.win[i] = v;
            }
            t.wlen = f.len() as u8;
            let mut rev = f.clone();
            if !self.win(&t, &mut rev) {
                return false;
            }
        }
        true
    }
}


impl Promise {
    pub fn new(k: usize, ell: usize, n: usize) -> Promise {
        Promise {
            k,
            ell,
            n,
            sv: Solver::new(k, ell),
            ext: HashSet::new(),
            memo: HashMap::new(),
            sortable: 0,
        }
    }
    /// Restrict the adversary to the given trains.
    pub fn set_trains(&mut self, trains: &[Vec<u8>]) {
        self.ext.clear();
        self.memo.clear();
        for t in trains {
            assert!(t.len() == self.n);
            for i in 0..=t.len() {
                self.ext.insert(pack_prefix(&t[..i]));
            }
        }
    }
}
