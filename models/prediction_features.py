"""Input preparation for the stopped-early model.

Load prediction_preprocessor.pkl for the fitted numbers and pass it in as `state`.
"""
import pandas as pd


def prepare_features(frame, state):
    cat, num = state["cat_features"], state["num_features"]
    out = frame[num + cat].copy()
    for c in cat:
        out[c] = (out[c].astype("object").where(out[c].notna(),
                  state["unknown_level"]).astype(str))
    out[num] = out[num].apply(pd.to_numeric, errors="coerce")
    if state["use_imputation"]:
        out[num] = out[num].fillna(pd.Series(state["medians"]))
    return out[num + cat]
