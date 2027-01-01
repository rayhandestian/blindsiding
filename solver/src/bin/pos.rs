//! Evaluate arbitrary positions, one per line on stdin:
//!   K L N ; stack1 ; stack2 ; ... ; window
//! Stacks are written bottom first, items separated by spaces. N is the number
//! of values not yet output (so the values in play are 1..N and value 1 is
//! wanted next). Everything in 1..N that is in no stack and not in the window
//! is still hidden. Prints W or L per line.

use solver::*;
use std::io::BufRead;

fn main() {
    let stdin = std::io::stdin();
    let mut solvers: std::collections::HashMap<(usize, usize), Solver> = std::collections::HashMap::new();
    for line in stdin.lock().lines() {
        let line = line.unwrap();
        let parts: Vec<&str> = line.split(';').collect();
        let head: Vec<usize> = parts[0].split_whitespace().map(|x| x.parse().unwrap()).collect();
        let (k, ell, n) = (head[0], head[1], head[2]);
        let mut s = State::new(k, n);
        for i in 0..k {
            for v in parts[1 + i].split_whitespace() {
                let v: u8 = v.parse().unwrap();
                s.push(i, v);
                s.rem &= !(1u32 << (v - 1));
            }
        }
        for v in parts[1 + k].split_whitespace() {
            let v: u8 = v.parse().unwrap();
            s.win[s.wlen as usize] = v;
            s.wlen += 1;
            s.rem &= !(1u32 << (v - 1));
        }
        let sv = solvers.entry((k, ell)).or_insert_with(|| Solver::new(k, ell));
        println!("{}", if sv.win(&s) { "W" } else { "L" });
    }
}
