import pandas as pd
from pathlib import Path

def load_data(source):
    if hasattr(source, "name"):
        name = source.name.lower()
        if name.endswith(".csv"):
            return pd.read_csv(source)
        if name.endswith((".xlsx", ".xls")):
            return pd.read_excel(source)
        raise ValueError("Unsupported file type. Upload CSV or Excel.")
    path = Path(source)
    if not path.exists():
        raise FileNotFoundError(str(path))
    if path.suffix.lower() == ".csv":
        return pd.read_csv(path)
    if path.suffix.lower() in (".xlsx", ".xls"):
        return pd.read_excel(path)
    raise ValueError("Dataset must be CSV or Excel.")

def _normalize_attrition(series):
    text = series.astype(str).str.strip().str.lower()
    mapping = {
        "yes": 1, "y": 1, "true": 1, "1": 1, "left": 1, "exit": 1, "exited": 1,
        "no": 0, "n": 0, "false": 0, "0": 0, "stayed": 0, "retained": 0, "stay": 0
    }
    return text.map(mapping)

def prepare_data(raw):
    df = raw.copy()
    notes = []
    df.columns = [str(c).strip() for c in df.columns]
    if "Attrition" not in df.columns:
        raise ValueError("Required column 'Attrition' was not found.")
    before = len(df)
    df["Attrition"] = _normalize_attrition(df["Attrition"])
    invalid = int(df["Attrition"].isna().sum())
    if invalid:
        df = df.dropna(subset=["Attrition"]).copy()
        notes.append(f"Removed {invalid} rows with missing or unrecognized Attrition labels.")
    df["Attrition"] = df["Attrition"].astype(int)
    df["AttritionLabel"] = df["Attrition"].map({0: "Retained", 1: "Exited"})
    if len(df) != before:
        notes.append(f"Prepared {len(df):,} of {before:,} input rows.")
    # Standardize string columns without changing the underlying category meaning.
    for col in df.select_dtypes(include=["object"]).columns:
        df[col] = df[col].astype("string").str.strip()
    # Numeric conversion for known numeric fields, where present.
    numeric = [
        "Age", "DailyRate", "DistanceFromHome", "Education", "EnvironmentSatisfaction",
        "HourlyRate", "JobInvolvement", "JobLevel", "JobSatisfaction", "MonthlyIncome",
        "MonthlyRate", "NumCompaniesWorked", "PercentSalaryHike", "PerformanceRating",
        "RelationshipSatisfaction", "StockOptionLevel", "TotalWorkingYears",
        "TrainingTimesLastYear", "WorkLifeBalance", "YearsAtCompany",
        "YearsInCurrentRole", "YearsSinceLastPromotion", "YearsWithCurrManager"
    ]
    for col in numeric:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    if "Age" in df:
        df["AgeGroup"] = pd.cut(
            df["Age"], bins=[0, 24, 34, 44, 54, float("inf")],
            labels=["Under 25", "25–34", "35–44", "45–54", "55+"], include_lowest=True
        )
    return df

def validate_data(df):
    issues = []
    if df.empty:
        issues.append("No valid rows remain.")
    if not set(df["Attrition"].dropna().unique()).issubset({0, 1}):
        issues.append("Attrition contains unexpected values.")
    if "Department" not in df:
        issues.append("Department column missing; department analysis unavailable.")
    if "JobRole" not in df:
        issues.append("JobRole column missing; role analysis unavailable.")
    if df["Attrition"].isna().any():
        issues.append("Some Attrition values are missing.")
    return issues

def apply_filters(df, departments=None, roles=None, tenure=None,
                  overtime="All", travel="All", age_group="All"):
    out = df.copy()
    if departments is not None and "Department" in out:
        out = out[out["Department"].astype(str).isin(departments)]
    if roles is not None and "JobRole" in out:
        out = out[out["JobRole"].astype(str).isin(roles)]
    if tenure is not None and "YearsAtCompany" in out:
        out = out[out["YearsAtCompany"].between(tenure[0], tenure[1])]
    if overtime != "All" and "OverTime" in out:
        out = out[out["OverTime"].astype(str) == overtime]
    if travel != "All" and "BusinessTravel" in out:
        out = out[out["BusinessTravel"].astype(str) == travel]
    if age_group != "All" and "AgeGroup" in out:
        out = out[out["AgeGroup"].astype(str) == age_group]
    return out
