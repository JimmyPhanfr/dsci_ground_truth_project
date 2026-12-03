"""Command-line entry points: gt-train and gt-predict."""

import argparse
import json
import sys

import pandas as pd

from . import model


def train_main(argv=None):
    ap = argparse.ArgumentParser(description="Train the Ground Truth SOC model.")
    ap.add_argument("--data", required=True, help="path to ml_dataset3.csv")
    ap.add_argument("--out", default="ground_truth_rf.joblib", help="model file to write")
    ap.add_argument("--fit-on", choices=["all", "dev"], default="all",
                    help="all = refit on every row (default); dev = development sites only")
    args = ap.parse_args(argv)

    bundle = model.train(args.data, fit_on=args.fit_on)
    model.save(bundle, args.out)
    meta = bundle["metadata"]
    h = meta["holdout_check"]
    print(f"saved {args.out} (fit on {meta['fit_on']}: "
          f"{meta['train_rows']} rows / {meta['train_sites']} sites)")
    print(f"holdout check, {h['holdout_rows']} rows / {h['holdout_sites']} sites:")
    for k in ("model", "zero_baseline"):
        s = h[k]
        print(f"  {k:14s} R2 {s['r2']:+.3f}  MAE {s['mae']:.4f}  RMSE {s['rmse']:.4f}")
    print(f"  direction AUC  {h['direction_auc']:.3f}")


def predict_main(argv=None):
    ap = argparse.ArgumentParser(description="Predict SOC change for new comparisons.")
    ap.add_argument("--model", required=True, help="model file from gt-train")
    ap.add_argument("--input", help="CSV of rows to score")
    ap.add_argument("--output", help="CSV to write (default: stdout)")
    ap.add_argument("--info", action="store_true", help="print model metadata and exit")
    args = ap.parse_args(argv)

    bundle = model.load(args.model)
    if args.info:
        print(json.dumps(bundle["metadata"], indent=2, default=str))
        return
    if not args.input:
        ap.error("--input is required unless --info is given")
    df = pd.read_csv(args.input)
    out = df.copy()
    out["pred_soc_diff"] = model.predict(bundle, df)
    if args.output:
        out.to_csv(args.output, index=False)
        print(f"wrote {len(out)} predictions to {args.output}")
    else:
        out.to_csv(sys.stdout, index=False)
