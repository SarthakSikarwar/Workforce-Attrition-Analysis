import pandas as pd
from src.data_utils import prepare_data, apply_filters
from src.metrics import overall_metrics, group_metrics

def test_dataset_load_and_overall_metrics():
    df = prepare_data(pd.read_csv("dataset/employee_attrition.csv"))
    m = overall_metrics(df)
    assert m["employees"] == 1470
    assert m["exits"] == 237
    assert round(m["attrition_rate"], 2) == 16.12

def test_department_group_rates():
    df = prepare_data(pd.read_csv("dataset/employee_attrition.csv"))
    s = group_metrics(df, "Department")
    assert set(s["Department"]) == set(df["Department"].dropna().unique())
    assert (s["Employees"] >= s["Exits"]).all()

def test_filtering():
    df = prepare_data(pd.read_csv("dataset/employee_attrition.csv"))
    filtered = apply_filters(df, departments=["Sales"])
    assert set(filtered["Department"]) == {"Sales"}
