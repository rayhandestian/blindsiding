//! Promise version of the game: the adversary has to present a train that is
//! sortable offline by the same k stacks. Prints, for each length n, whether a
//! sorter with lookahead ELL can sort every such train.

use solver::promise::*;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    if args.len() < 4 {
        eprintln!("usage: promise K ELL NMAX [NMIN]");
        std::process::exit(2);
    }
    let k: usize = args[1].parse().unwrap();
    let ell: usize = args[2].parse().unwrap();
    let nmax: usize = args[3].parse().unwrap();
    let nmin: usize = if args.len() > 4 { args[4].parse().unwrap() } else { 1 };
    assert!(nmax <= 12);
    for n in nmin..=nmax {
        let t = std::time::Instant::now();
        let mut p = Promise::new(k, ell, n);
        p.build();
        let tb = t.elapsed().as_secs_f64();
        let r = p.sorter_wins();
        println!(
            "promise k={} l={} n={} {} sortable={} prefixes={} positions={} build_secs={:.1} secs={:.1}",
            k,
            ell,
            n,
            if r { "W" } else { "L" },
            p.sortable,
            p.ext.len(),
            p.memo.len(),
            tb,
            t.elapsed().as_secs_f64()
        );
        if !r {
            if std::env::var("FAMILY").is_ok() {
                let fam = p.family();
                println!("family of {} trains:", fam.len());
                for f in fam.iter() {
                    let strs: Vec<String> = f.iter().map(|v| v.to_string()).collect();
                    println!("  {}", strs.join(" "));
                }
            }
            break;
        }
    }
}
