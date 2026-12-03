import numpy as np
import pandas as pd
import pytest

import ground_truth_soc as gt
from ground_truth_soc import cli
from ground_truth_soc.features import (COMPACT_FEATURES, REQUIRED_COLUMNS,
                                       CompactFeatures, load_clean, split_holdout)

import notebook_reference as nb


def test_features_match_notebook(data_csv):
    df_nb = nb.load_clean(str(data_csv))
    X_nb, cats_nb = nb.build_features(df_nb, "compact")

    df = load_clean(data_csv)
    X = CompactFeatures().fit_transform(df)

    assert list(X.columns) == list(X_nb.columns) == COMPACT_FEATURES
    assert cats_nb == ["comparisontype"]
    pd.testing.assert_frame_equal(X.reset_index(drop=True),
                                  X_nb.reset_index(drop=True), check_dtype=False)


def test_holdout_split_matches_notebook(data_csv):
    _, hold_nb = nb.split_holdout(nb.load_clean(str(data_csv)))
    _, hold = split_holdout(load_clean(data_csv))
    assert sorted(hold.sitecode.unique()) == sorted(hold_nb.sitecode.unique())


def test_common_types_frozen_at_fit(data_csv):
    df = load_clean(data_csv)
    fe = CompactFeatures().fit(df)
    one_row = df.iloc[[0]]
    # a single row would collapse to "other" if counts were recomputed
    assert fe.transform(one_row)["comparisontype"].iloc[0] == (
        one_row["comparisontype"].iloc[0]
        if one_row["comparisontype"].iloc[0] in fe.common_types_ else "other")


@pytest.mark.parametrize("fit_on", ["all", "dev"])
def test_train_save_load_predict(data_csv, tmp_path, fit_on):
    bundle = gt.train(data_csv, fit_on=fit_on)
    path = tmp_path / "m.joblib"
    gt.save(bundle, path)
    loaded = gt.load(path)

    df = load_clean(data_csv)
    p1 = bundle["pipeline"].predict(df)
    p2 = gt.predict(loaded, df[REQUIRED_COLUMNS])   # only the needed columns
    np.testing.assert_allclose(p1, p2)

    one = gt.predict(loaded, df[REQUIRED_COLUMNS].iloc[0].to_dict())
    assert one.shape == (1,) and np.isfinite(one).all()
    assert loaded["metadata"]["fit_on"] == fit_on
    assert loaded["metadata"]["holdout_check"]["holdout_sites"] > 0


def test_unseen_category_and_missing_column(data_csv):
    bundle = gt.train(data_csv)
    row = load_clean(data_csv)[REQUIRED_COLUMNS].iloc[0].to_dict()
    row["comparisontype"] = "never seen before"
    assert np.isfinite(gt.predict(bundle, row)).all()
    del row["site_precip"]
    with pytest.raises(ValueError, match="site_precip"):
        gt.predict(bundle, row)


def test_cli(data_csv, tmp_path, capsys):
    model_path, out = tmp_path / "m.joblib", tmp_path / "preds.csv"
    cli.train_main(["--data", str(data_csv), "--out", str(model_path)])
    cli.predict_main(["--model", str(model_path), "--input", str(data_csv),
                      "--output", str(out)])
    preds = pd.read_csv(out)
    assert "pred_soc_diff" in preds and preds.pred_soc_diff.notna().all()
    cli.predict_main(["--model", str(model_path), "--info"])
    assert '"fit_on": "all"' in capsys.readouterr().out
