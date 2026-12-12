"""Helpers for the project notebooks.

Keeps the notebooks readable and stops the same function being pasted into
three places with three small differences.

Several functions here exist to guard against a specific way of getting a
result that looks good and is not, and names the pitfall.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score

# metrics


def _as_num(a) -> np.ndarray:
    """Any label or score container -> a plain float numpy array.

    Labels reach these functions as numpy arrays, pandas Series, nullable
    Int64 or boolean columns, or python lists, depending on the caller.
    scikit-learn and numpy indexing accept only the first of those, so
    every entry point coerces here instead of assuming one shape.
    """
    if isinstance(a, (pd.Series, pd.Index)):
        a = a.to_numpy(dtype="float64", na_value=np.nan)
    return np.asarray(a, dtype="float64")


def recall_at_top_k(y_true, scores, k: float = 0.10) -> float:
    """Of all real failures, how many land in the riskiest k fraction."""
    y_true = _as_num(y_true)
    n = max(1, int(len(scores) * k))
    top = np.argsort(_as_num(scores))[::-1][:n]
    positives = y_true.sum()
    return float(y_true[top].sum() / positives) if positives else np.nan


def metric_panel(y_true, scores) -> dict:
    """Several measures, never one.

    Goodhart: a single optimised number stops meaning what it
    meant. PR-AUC is what we tune, so we always report it beside others
    that nobody tuned.
    """
    y_true, scores = _as_num(y_true), _as_num(scores)
    base = float(np.mean(y_true))
    ap = average_precision_score(y_true, scores)
    return {
        "base_rate": base,
        "pr_auc": ap,
        "lift_over_base": ap / base if base else np.nan,
        "roc_auc": roc_auc_score(y_true, scores),
        "recall_top10": recall_at_top_k(y_true, scores, 0.10),
        "recall_top20": recall_at_top_k(y_true, scores, 0.20),
        "brier": brier_score_loss(y_true, scores),
    }


# selection bias


def cohort_funnel(df: pd.DataFrame, steps: list[tuple[str, pd.Series]]) -> pd.DataFrame:
    """Row count after each filter, and what the filter removed.

    Selection bias: which records enter the data can depend on
    the outcome. Printing the funnel makes the filter visible instead of
    implicit.
    """
    rows = []
    mask = pd.Series(True, index=df.index)
    rows.append({"step": "all rows", "n": len(df), "removed": 0, "pct_left": 100.0})
    for name, condition in steps:
        before = int(mask.sum())
        # conditions built from nullable columns come back as nullable booleans
        mask = mask & pd.Series(as_bool(condition), index=df.index)
        after = int(mask.sum())
        rows.append({
            "step": name,
            "n": after,
            "removed": before - after,
            "pct_left": round(100 * after / len(df), 2),
        })
    return pd.DataFrame(rows)


def compare_kept_vs_dropped(df, mask, columns) -> pd.DataFrame:
    """Are the rows we dropped systematically different from the ones we kept?

    If they are, the cohort is not a random sample of trials and every
    result is conditional on that filter. Report it rather than hide it.
    """
    out = []
    for col in columns:
        if col not in df:
            continue
        kept = df.loc[mask, col]
        dropped = df.loc[~mask, col]
        if pd.api.types.is_numeric_dtype(df[col]):
            out.append({"column": col, "kept": kept.mean(), "dropped": dropped.mean(),
                        "kind": "mean"})
        else:
            k = kept.value_counts(normalize=True)
            d = dropped.value_counts(normalize=True)
            top = k.index[0] if len(k) else None
            out.append({"column": col, "kept": k.get(top, np.nan),
                        "dropped": d.get(top, np.nan), "kind": f"share of {top!r}"})
    return pd.DataFrame(out)


# leakage


def time_split(
    df: pd.DataFrame,
    year_col: str = "registration_year",
    train_end: int = 2015,
    val_end: int = 2018,
    gap: int = 1,
) -> pd.Series:
    """Train / val / test by year, with a gap year between blocks.

    Leakage: a random split lets the model look ahead.
    Auto-correlation leakage: near-duplicate records either side
    of a boundary leak across it, so the course remedy is a block split
    "with gaps between blocks". The gap years are dropped, not assigned.
    """
    year = df[year_col]
    split = pd.Series("drop", index=df.index, dtype="object")
    split[year <= train_end] = "train"
    split[(year > train_end + gap) & (year <= val_end)] = "val"
    split[year > val_end + gap] = "test"
    return split


def near_duplicate_across_splits(df, split_col, key_cols, sample=None) -> pd.DataFrame:
    """Find trials that are near-identical but sit in different splits.

    Auto-correlation leakage: the same thing recorded more than once,
    landing in train and in test. Here it is a sponsor running a series
    of almost identical trials.
    """
    work = df.sample(sample, random_state=42) if sample else df
    grouped = work.groupby(key_cols, dropna=False)[split_col].nunique()
    offenders = grouped[grouped > 1]
    if offenders.empty:
        return pd.DataFrame(columns=key_cols + ["n_splits", "n_trials"])
    counts = work.groupby(key_cols, dropna=False).size()
    out = offenders.rename("n_splits").to_frame()
    out["n_trials"] = counts.loc[out.index]
    return out.reset_index().sort_values("n_trials", ascending=False)


def shuffled_label_control(fit_predict, X_train, y_train, X_val, y_val, seed=42) -> dict:
    """Train on shuffled labels. PR-AUC should collapse to the base rate.

    If it does not, something in the features carries the label.
    """
    rng = np.random.default_rng(seed)
    shuffled = rng.permutation(_as_num(y_train))
    # keep the pandas index when there is one, so the caller's fit still lines up
    y_fake = (pd.Series(shuffled, index=y_train.index)
              if isinstance(y_train, pd.Series) else shuffled)
    scores = fit_predict(X_train, y_fake, X_val)
    base = float(np.mean(_as_num(y_val)))
    ap = average_precision_score(y_val, scores)
    return {"control_pr_auc": ap, "base_rate": base, "ratio": ap / base,
            "verdict": "OK" if ap < base * 1.5 else "SUSPECT: check for leakage"}


# multiple testing, Simpson


def benjamini_hochberg(pvalues, alpha: float = 0.05) -> np.ndarray:
    """Which p-values survive once you account for how many you ran.

    p-hacking: with 20 independent tests, P(at least one p<0.05)
    is about 64%. Subgroup tables are exactly this situation.
    """
    p = np.asarray(pvalues, dtype=float)
    n = len(p)
    order = np.argsort(p)
    thresholds = alpha * (np.arange(1, n + 1) / n)
    passed = p[order] <= thresholds
    keep = np.zeros(n, dtype=bool)
    if passed.any():
        cutoff = np.max(np.where(passed)[0])
        keep[order[: cutoff + 1]] = True
    return keep


def subgroup_table(df, y_col, score_col, by, min_n=200, min_pos=10, n_boot=200):
    """PR-AUC per group, with group size and a bootstrap interval.

    Ecological fallacy: a group rate is a statement about the
    group, not about any single trial in it. Sizes stay next to the rates
    so nobody reads a 40-trial group as a finding.
    """
    rng = np.random.default_rng(42)
    rows = []
    for value, group in df.groupby(by, dropna=False):
        n, pos = len(group), int(group[y_col].sum())
        if n < min_n or pos < min_pos:
            rows.append({by: value, "n": n, "positives": pos, "pr_auc": np.nan,
                         "lo": np.nan, "hi": np.nan, "note": "too small"})
            continue
        y, s = _as_num(group[y_col]), _as_num(group[score_col])
        ap = average_precision_score(y, s)
        boots = []
        for _ in range(n_boot):
            idx = rng.integers(0, n, n)
            if y[idx].sum() > 0:
                boots.append(average_precision_score(y[idx], s[idx]))
        lo, hi = (np.percentile(boots, [2.5, 97.5]) if boots else (np.nan, np.nan))
        rows.append({by: value, "n": n, "positives": pos, "base_rate": pos / n,
                     "pr_auc": ap, "lo": lo, "hi": hi, "note": ""})
    return pd.DataFrame(rows).sort_values("n", ascending=False)


def simpson_check(df, outcome, factor, stratifier, min_n=200) -> pd.DataFrame:
    """Does a trend inside every stratum survive pooling?

    Simpson's paradox: a direction that holds in every group can
    reverse once the groups are combined.
    """
    rows = []
    pooled = df.groupby(factor, dropna=False)[outcome].agg(["mean", "size"])
    pooled = pooled[pooled["size"] >= min_n]
    for level, r in pooled.iterrows():
        rows.append({"stratum": "ALL (pooled)", factor: level,
                     "rate": round(float(r["mean"]), 4), "n": int(r["size"])})

    for stratum, chunk in df.groupby(stratifier, dropna=False):
        rates = chunk.groupby(factor, dropna=False)[outcome].agg(["mean", "size"])
        rates = rates[rates["size"] >= min_n // 4]
        for level, r in rates.iterrows():
            rows.append({"stratum": stratum, factor: level,
                         "rate": round(float(r["mean"]), 4), "n": int(r["size"])})

    out = pd.DataFrame(rows)
    if out.empty:
        return out
    # one row per stratum, one column per level: the reversal is then visible
    wide = out.pivot_table(index="stratum", columns=factor, values="rate")
    sizes = out.pivot_table(index="stratum", columns=factor, values="n")
    wide.columns = [f"rate: {c}" for c in wide.columns]
    sizes.columns = [f"n: {c}" for c in sizes.columns]
    joined = wide.join(sizes)
    # put the pooled row first, so a reversal below it stands out
    order = ["ALL (pooled)"] + [i for i in joined.index if i != "ALL (pooled)"]
    return joined.reindex([i for i in order if i in joined.index])


# pitfall ledger


def pitfall_ledger() -> pd.DataFrame:
    """The pitfall checklist, with what this notebook does about each.

    Filled in as the notebook runs. Paste the final table into the report.
    """
    return pd.DataFrame([
        ("Observational data", "Registry entries, not a designed experiment",
         "Review SHAP top features for unintended proxies"),
        ("Selection bias", "UNKNOWN-status trials never enter the cohort",
         "Cohort funnel + kept vs dropped comparison"),
        ("Survivorship bias", "Only finished trials qualify, so recent years skew short",
         "Duration by registration year; note in limitations"),
        ("Berkson / collider", "Filtering on an outcome can induce feature correlations",
         "Report that the cohort conditions on status"),
        ("Data leakage", "Future information reaching training",
         "Time split, fit on train only, feature guard, shuffled-label control"),
        ("Auto-correlation leakage", "Sponsors run near-identical trials",
         "Gap years between blocks + near-duplicate scan across splits"),
        ("Feedback loop", "Not live, so no loop yet",
         "Log every prediction; note the risk if ever deployed"),
        ("Confounding", "Era and sponsor type drive both design and outcome",
         "Stratified subgroup tables"),
        ("p-hacking", "Many subgroup comparisons",
         "Benjamini-Hochberg across subgroup tests; log every run to MLflow"),
        ("Simpson's paradox", "Phase effect may reverse inside sponsor class",
         "Explicit pooled vs stratified comparison"),
        ("Ecological fallacy", "Group stop rates are not individual risks",
         "Group sizes beside every rate; app shows per-trial score only"),
        ("Goodhart's law", "PR-AUC is the tuned proxy",
         "Report ROC-AUC, recall@10%, Brier beside it"),
    ], columns=["Pitfall", "How it applies here", "What we do"])


# distribution panels


def _numeric(frame, cols):
    """Columns as plain float64: nullable Int64 medians are pd.NA, not nan."""
    out = frame[cols].apply(pd.to_numeric, errors="coerce")
    return out.astype("float64") if len(cols) else out


def _f(x, nd=3):
    """float(), but pd.NA and None become nan instead of raising."""
    try:
        v = float(x)
    except (TypeError, ValueError):
        return np.nan
    return round(v, nd) if np.isfinite(v) else np.nan


def distribution_panel(frame, num_cols, cat_cols, title,
                       path=None, log_cols=(), top_n=10, max_panels=12):
    """One picture of what the whole table looks like.

    Histograms for the number columns (log scale where the column is skewed)
    and bar charts for the most common values of the text columns. Missing
    share is printed in each panel title, because a column that is 48% empty
    looks fine in a histogram of the other 52%.
    """
    import matplotlib.pyplot as plt

    num_cols = [c for c in num_cols if c in frame.columns][:max_panels]
    cat_cols = [c for c in cat_cols if c in frame.columns][:max_panels]
    n = len(num_cols) + len(cat_cols)
    if n == 0:
        print("nothing to plot")
        return None
    ncol = 4
    nrow = int(np.ceil(n / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(4 * ncol, 2.8 * nrow))
    axes = np.atleast_1d(axes).ravel()

    num = _numeric(frame, num_cols)
    for ax, c in zip(axes, num_cols):
        s = num[c].dropna()
        miss = float(frame[c].isna().mean())
        if c in log_cols and (s >= 0).all():
            ax.hist(np.log1p(s), bins=40)
            ax.set_title(f"{c} (log1p)\nmissing {miss:.0%}", fontsize=9)
        else:
            ax.hist(s, bins=40)
            ax.set_title(f"{c}\nmissing {miss:.0%}", fontsize=9)
        ax.tick_params(labelsize=7)

    for ax, c in zip(axes[len(num_cols):], cat_cols):
        s = frame[c].astype("string").fillna("Unknown")
        vc = s.value_counts(normalize=True).head(top_n)[::-1]
        ax.barh(vc.index.astype(str), vc.values)
        ax.set_title(f"{c} (top {min(top_n, s.nunique())} of {s.nunique()})",
                     fontsize=9)
        ax.tick_params(labelsize=7)

    for ax in axes[n:]:
        ax.axis("off")
    fig.suptitle(title, y=1.0, fontsize=12)
    fig.tight_layout()
    if path:
        fig.savefig(path, dpi=150, bbox_inches="tight")
        print(f"saved {path}")
    plt.show()
    return fig


def table_shape(frame, label=None, year_col=None, name="table"):
    """One row describing a table: size, label rate, year range, missingness."""
    row = {"table": name, "rows": len(frame), "columns": frame.shape[1],
           "cells missing": _f(frame.isna().mean().mean(), 4)}
    if label and label in frame.columns:
        row["stopped"] = int(_as_num(frame[label]).sum())
        row["stop rate"] = _f(_as_num(frame[label]).mean(), 4)
    if year_col and year_col in frame.columns:
        row["first year"] = int(frame[year_col].min())
        row["last year"] = int(frame[year_col].max())
    return row


def distribution_shift(before, after, num_cols, cat_cols,
                       label=None, year_col=None, top_n=1):
    """What actually moved between two versions of the table.

    A picture shows that something changed; this says how much, so the
    sentence in the report is a number rather than an impression.
    """
    rows = []
    bn, an = _numeric(before, [c for c in num_cols if c in before.columns]), None
    an = _numeric(after, [c for c in num_cols if c in after.columns])
    for c in [c for c in num_cols if c in before.columns and c in after.columns]:
        rows.append({
            "column": c, "kind": "number",
            "before": _f(bn[c].median()),
            "after": _f(an[c].median()),
            "measure": "median",
            "missing before": _f(before[c].isna().mean()),
            "missing after": _f(after[c].isna().mean()),
        })
    for c in [c for c in cat_cols if c in before.columns and c in after.columns]:
        b = before[c].astype("string").fillna("Unknown").value_counts(normalize=True)
        a = after[c].astype("string").fillna("Unknown").value_counts(normalize=True)
        if b.empty:
            continue # column present but no rows to compare
        top = b.index[0]
        rows.append({
            "column": c, "kind": "text",
            "before": _f(b.iloc[0]),
            "after": _f(a.get(top, 0.0)),
            "measure": f"share of '{top}'",
            "missing before": _f(before[c].isna().mean()),
            "missing after": _f(after[c].isna().mean()),
        })
    out = pd.DataFrame(rows)
    if out.empty:
        return out
    out["change"] = (out["after"] - out["before"]).round(3)
    # columns are in different units, so sort by relative movement
    out["change %"] = (100 * out["change"]
                       / out["before"].abs().clip(lower=1e-9)).round(1)
    return (out.sort_values("change %", key=abs, ascending=False)
               .reset_index(drop=True))


def as_bool(s):
    """A pandas nullable boolean -> a plain numpy bool array.

    Columns read from parquet often come back as Int64 or boolean (the
    nullable dtypes). Comparing them gives a nullable BooleanArray, which
    numpy.select rejects with "invalid entry in condlist". Missing becomes
    False, which is what every condition in this project wants: a trial with
    no year cannot be placed in a slice.
    """
    return pd.Series(s).fillna(False).to_numpy(dtype=bool)


# limitations file


def write_limitations(section: str, body: str,
                      path="../reports/docs/limitations.md") -> str:
    """Write or replace one named section of a shared limitations file.

    Each notebook owns its own section and calls this at the end, so the
    numbers are always the ones that notebook just produced. Re-running a
    notebook replaces its section instead of appending a second copy, which
    is what makes the file safe to regenerate.
    """
    import datetime as _dt
    from pathlib import Path as _Path

    p = _Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    head = "# Limitations and caveats\n\n"
    marker_open, marker_close = f"<!-- {section}:start -->", f"<!-- {section}:end -->"
    block = (f"{marker_open}\n## {section}\n\n{body.strip()}\n\n"
             f"*Generated {_dt.date.today().isoformat()}*\n{marker_close}\n")

    text = p.read_text() if p.exists() else head
    if not text.startswith("# "):
        text = head + text
    if marker_open in text and marker_close in text:
        a = text.index(marker_open)
        b = text.index(marker_close) + len(marker_close) + 1
        text = text[:a] + block + text[b:]
    else:
        text = text.rstrip() + "\n\n" + block
    p.write_text(text)
    return str(p)
