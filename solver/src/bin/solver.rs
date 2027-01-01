use solver::*;

fn main() {
    let args: Vec<String> = std::env::args().collect();
    if args.len() < 4 {
        eprintln!("usage: solver K ELL NMAX [NMIN]");
        std::process::exit(2);
    }
    let k: usize = args[1].parse().unwrap();
    let ell: usize = args[2].parse().unwrap();
    let nmax: usize = args[3].parse().unwrap();
    let nmin: usize = if args.len() > 4 { args[4].parse().unwrap() } else { 1 };
    assert!(k >= 1 && k <= MAXK && nmax + k < MAXN);
    let mut sv = Solver::new(k, ell);
    if let Ok(v) = std::env::var("STORE_MIN") {
        sv.store_min = v.parse().unwrap();
    }
    for n in nmin..=nmax {
        let t = std::time::Instant::now();
        let r = sv.sorter_wins(n);
        println!(
            "k={} l={} n={} {} positions={} static_calls={} static_nodes={} secs={:.2}",
            k,
            ell,
            n,
            if r { "W" } else { "L" },
            sv.memo.count,
            sv.static_calls,
            sv.static_nodes,
            t.elapsed().as_secs_f64()
        );
        if std::env::var("STATS").is_ok() {
            println!("  won at candidate index: {:?}", sv.hist);
            println!("  lost positions: {} with {} candidates in all", sv.lost, sv.lost_cands);
        }
        if !r {
            break;
        }
    }
}
