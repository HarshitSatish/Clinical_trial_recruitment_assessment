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

        # FIXED: these two lines were outside the loop, so `i` held the last column
        # and only that one column was capped. Every other categorical feature went
        # into the encoder with all of its values, which is why the matrix came out
        # at 301 columns instead of the top-30 width the EDA contract asks for.
        condition = out[i].isin(Keep[i]) | (out[i] == MISSING)
        out[i] = out[i].where(condition, "Other")

    #converting numerical features
    out[num_cols] = (
        out[num_cols]
        .apply(pd.to_numeric, errors="coerce")
        .astype("float64")
    )

    return out
