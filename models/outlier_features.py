import pandas as pd

def prepare_features(df, cat_cols, num_cols, Keep, MISSING = "Unknown"):
    # Select approved features
    out = df[cat_cols + num_cols].copy()

    #clean categorical features
    for i in cat_cols:
        out[i] = (
            out[i]
            .astype("string")
            .replace("unknown",MISSING)
            .fillna(MISSING)
        )

        # applying the category whitelist
        condition = out[i].isin(Keep[i]) | (out[i] == MISSING)
        out[i] = out[i].where(condition, "Other")

    #converting numerical features
    out[num_cols] = (
        out[num_cols]
        .apply(pd.to_numeric, errors="coerce")
        .astype("float64")
    )

    return out
