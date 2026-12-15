"""Summarize two equal series of per-run millisecond values. No quality or causality inference."""
import argparse
import math
import statistics


def compare(a,b):
    if len(a)!=len(b) or len(a)<5:
        raise ValueError("Supply the same number of runs on both sides, at least five each.")
    if not all(math.isfinite(v) and v>0 for v in a+b):
        raise ValueError("All times must be finite and positive.")
    delta=statistics.median(b)-statistics.median(a)
    return delta,100*delta/statistics.median(a),max(min(a),min(b))<=min(max(a),max(b))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("before","after"):
        parser.add_argument("--"+name,nargs="+",type=float,required=True)
    args=parser.parse_args()
    try:
        diff,pct,overlap=compare(args.before,args.after)
    except ValueError as exc:
        parser.error(str(exc))
    for label,series in vars(args).items():
        print(f"{label} | {len(series)} runs | median {statistics.median(series):.3f} ms | range {min(series):.3f}–{max(series):.3f} ms")
    print(f"Change {diff:+.3f} ms ({pct:+.1f}%) | negative means lower frame time")
    if overlap:
        print("Ranges overlap. Investigate noise before drawing conclusions.")
