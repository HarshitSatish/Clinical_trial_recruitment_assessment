import pandas as pd

def prepare_features(frame, cat_cols, num_cols):
    """Same cleaning for train, val, test, and the app."""
    out = frame[list(cat_cols) + list(num_cols)].copy()
    for c in cat_cols:
        s = out[c].astype("string").fillna("Unknown")
        out[c] = s.where(s.isin(KEEP[c]), "Other").astype(str)
    out[num_cols] = out[num_cols].apply(pd.to_numeric, errors="coerce").astype("float64")
    return out
