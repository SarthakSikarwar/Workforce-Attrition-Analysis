import pandas as pd

def overall_metrics(df):
    total = int(len(df))
    exits = int(df["Attrition"].sum()) if total else 0
    retained = total - exits
    return {
        "employees": total,
        "exits": exits,
        "retained": retained,
        "attrition_rate": (exits / total * 100) if total else 0.0,
        "retention_rate": (retained / total * 100) if total else 0.0,
    }

def group_metrics(df, group_col):
    if group_col not in df.columns or df.empty:
        return pd.DataFrame(columns=[group_col, "Employees", "Exits", "Attrition rate (%)"])
    work = df[[group_col, "Attrition"]].copy()
    work[group_col] = work[group_col].astype("string").fillna("Unknown")
    result = (work.groupby(group_col, dropna=False)
              .agg(Employees=("Attrition", "size"), Exits=("Attrition", "sum"))
              .reset_index())
    result["Attrition rate (%)"] = (result["Exits"] / result["Employees"] * 100).round(2)
    return result.sort_values("Attrition rate (%)", ascending=False)

def make_bins(df, source_col, bins, labels, output_col):
    out = df.copy()
    out[output_col] = pd.cut(out[source_col], bins=bins, labels=labels, include_lowest=True)
    out[output_col] = out[output_col].astype("string").fillna("Unknown")
    return out
