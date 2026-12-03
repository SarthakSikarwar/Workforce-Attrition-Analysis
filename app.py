import streamlit as st
import pandas as pd
import plotly.express as px
from src.data_utils import load_data, prepare_data, validate_data, apply_filters
from src.metrics import overall_metrics, group_metrics, make_bins

st.set_page_config(page_title="Workforce Attrition Analytics", page_icon="📊", layout="wide")

st.title("Workforce Attrition Patterns & Risk Hotspot Analysis")
st.caption("Interactive workforce analytics dashboard | Palo Alto Networks business scenario")

with st.sidebar:
    st.header("Data source")
    uploaded = st.file_uploader("Upload employee dataset (CSV or Excel)", type=["csv", "xlsx", "xls"])
    st.caption("Expected outcome column: Attrition (Yes/No or 1/0).")
    st.divider()

try:
    if uploaded is not None:
        raw = load_data(uploaded)
        source_name = uploaded.name
    else:
        raw = load_data("dataset/employee_attrition.csv")
        source_name = "dataset/employee_attrition.csv"
    df = prepare_data(raw)
    cleaning_notes = []
except FileNotFoundError:
    st.info("Upload your employee attrition CSV/Excel file to start. You can also place it at "
            "`dataset/employee_attrition.csv` and restart the app.")
    st.subheader("Expected dataset fields")
    st.code("Attrition, Age, Department, JobRole, YearsAtCompany, OverTime, BusinessTravel")
    st.stop()
except Exception as exc:
    st.error(f"Could not read or prepare the dataset: {exc}")
    st.stop()

issues = validate_data(df)
if "Attrition" not in df.columns or df["Attrition"].dropna().empty:
    st.error("The dataset must contain a valid Attrition column with Yes/No or 1/0 values.")
    st.stop()

with st.sidebar:
    st.header("Dashboard filters")
    departments = sorted(df["Department"].dropna().astype(str).unique()) if "Department" in df else []
    selected_departments = st.multiselect("Department", departments, default=departments)
    roles = sorted(df["JobRole"].dropna().astype(str).unique()) if "JobRole" in df else []
    selected_roles = st.multiselect("Job role", roles, default=roles)

    if "YearsAtCompany" in df and df["YearsAtCompany"].notna().any():
        ymin = int(max(0, df["YearsAtCompany"].min()))
        ymax = int(df["YearsAtCompany"].max())
        tenure = st.slider("Years at company", ymin, max(ymin, ymax), (ymin, max(ymin, ymax)))
    else:
        tenure = None

    overtime_options = ["All"] + (sorted(df["OverTime"].dropna().astype(str).unique().tolist()) if "OverTime" in df else [])
    overtime = st.selectbox("Overtime", overtime_options)
    travel_options = ["All"] + (sorted(df["BusinessTravel"].dropna().astype(str).unique().tolist()) if "BusinessTravel" in df else [])
    travel = st.selectbox("Business travel", travel_options)

    age_options = ["All"] + (sorted(df["AgeGroup"].dropna().astype(str).unique().tolist()) if "AgeGroup" in df else [])
    age_group = st.selectbox("Age group", age_options)

filtered = apply_filters(
    df,
    departments=selected_departments if departments else None,
    roles=selected_roles if roles else None,
    tenure=tenure,
    overtime=overtime,
    travel=travel,
    age_group=age_group,
)

if filtered.empty:
    st.warning("No employees match the selected filters. Adjust the filters to continue.")
    st.stop()

m = overall_metrics(filtered)
st.caption(f"Data source: {source_name} · {len(df):,} valid employee records before filters")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Employees in view", f"{m['employees']:,}")
c2.metric("Employees exited", f"{m['exits']:,}")
c3.metric("Attrition rate", f"{m['attrition_rate']:.2f}%")
c4.metric("Retention rate", f"{m['retention_rate']:.2f}%")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Overview", "Department & Role", "Demographics", "Tenure & Career", "Workload & Mobility"
])

with tab1:
    left, right = st.columns(2)
    with left:
        dist = pd.DataFrame({"Status": ["Retained", "Exited"], "Employees": [m["retained"], m["exits"]]})
        fig = px.pie(dist, names="Status", values="Employees", hole=0.55, title="Retained vs Exited")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        if "Attrition" in filtered:
            fig = px.histogram(filtered, x="AttritionLabel", color="AttritionLabel",
                               title="Employee outcome distribution", text_auto=True)
            st.plotly_chart(fig, use_container_width=True)
    st.subheader("Dataset quality checks")
    st.write(f"Rows loaded: **{len(raw):,}** | Rows after preparation: **{len(df):,}**")
    if cleaning_notes:
        for note in cleaning_notes:
            st.write("• " + note)
    if issues:
        st.warning(" | ".join(issues))
    else:
        st.success("No critical schema or outcome validation issues detected.")

with tab2:
    for col, title in [("Department", "Department attrition"), ("JobRole", "Job-role attrition")]:
        if col in filtered:
            summary = group_metrics(filtered, col)
            st.subheader(title)
            if not summary.empty:
                fig = px.bar(summary.sort_values("Attrition rate (%)", ascending=True),
                             x="Attrition rate (%)", y=col, orientation="h",
                             hover_data=["Employees", "Exits"],
                             title=f"Attrition rate by {col}")
                st.plotly_chart(fig, use_container_width=True)
                st.dataframe(summary, use_container_width=True, hide_index=True)

with tab3:
    cols = [("AgeGroup", "Attrition by age group"), ("Gender", "Attrition by gender"),
            ("EducationField", "Attrition by education field"), ("MaritalStatus", "Attrition by marital status")]
    available = [(c, t) for c, t in cols if c in filtered]
    if not available:
        st.info("Demographic columns are not available in this dataset.")
    for col, title in available:
        st.subheader(title)
        summary = group_metrics(filtered, col)
        fig = px.bar(summary, x=col, y="Attrition rate (%)",
                     hover_data=["Employees", "Exits"], title=title)
        st.plotly_chart(fig, use_container_width=True)

with tab4:
    if "YearsAtCompany" in filtered:
        tenure_df = make_bins(filtered, "YearsAtCompany",
                              [-0.01, 0.99, 2, 5, 10, float("inf")],
                              ["<1 year", "1–2 years", "3–5 years", "6–10 years", ">10 years"],
                              "TenureGroup")
        summary = group_metrics(tenure_df, "TenureGroup")
        st.subheader("Attrition by tenure")
        fig = px.bar(summary, x="TenureGroup", y="Attrition rate (%)",
                     hover_data=["Employees", "Exits"])
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(summary, use_container_width=True, hide_index=True)
    career_cols = [c for c in ["YearsInCurrentRole", "YearsSinceLastPromotion", "TotalWorkingYears"] if c in filtered]
    if career_cols:
        selected = st.selectbox("Career measure", career_cols)
        st.subheader(f"{selected} distribution by attrition")
        fig = px.box(filtered, x="AttritionLabel", y=selected, color="AttritionLabel")
        st.plotly_chart(fig, use_container_width=True)

with tab5:
    for col, title in [("OverTime", "Attrition by overtime"), ("BusinessTravel", "Attrition by business travel")]:
        if col in filtered:
            st.subheader(title)
            summary = group_metrics(filtered, col)
            fig = px.bar(summary, x=col, y="Attrition rate (%)",
                         hover_data=["Employees", "Exits"], title=title)
            st.plotly_chart(fig, use_container_width=True)
    if "DistanceFromHome" in filtered:
        st.subheader("Attrition by distance from home")
        distance_df = make_bins(filtered, "DistanceFromHome",
                                [-float("inf"), 5, 10, 20, float("inf")],
                                ["0–5", "6–10", "11–20", ">20"], "DistanceGroup")
        summary = group_metrics(distance_df, "DistanceGroup")
        fig = px.bar(summary, x="DistanceGroup", y="Attrition rate (%)",
                     hover_data=["Employees", "Exits"])
        st.plotly_chart(fig, use_container_width=True)

st.divider()
st.subheader("Filtered employee data")
st.dataframe(filtered, use_container_width=True, hide_index=True)
csv = filtered.to_csv(index=False).encode("utf-8")
st.download_button("Download filtered data as CSV", csv, "filtered_attrition_data.csv", "text/csv")
summary_csv = group_metrics(filtered, "Department").to_csv(index=False) if "Department" in filtered else ""
if summary_csv:
    st.download_button("Download department KPI summary", summary_csv, "department_attrition_summary.csv", "text/csv")

with st.expander("Methodology and interpretation"):
    st.markdown("""
    - Attrition rate = employees marked as exited ÷ employees in the selected population × 100.
    - Group attrition rate = exits in that group ÷ all employees in that group × 100.
    - Counts and rates are shown together because large groups can have more exits simply because they contain more employees.
    - These are descriptive associations, not proof that overtime, travel, age, or another factor causes attrition.
    - Confirm dataset provenance before describing these records as actual Palo Alto Networks employee data.
    """)
