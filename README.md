# Workforce Attrition Analysis Dashboard

A Streamlit application for descriptive workforce attrition analysis.

## Run locally (Windows PowerShell)

```powershell
# 1. Extract the ZIP and open this folder in VS Code
cd Workforce_Attrition_Analysis

# 2. Create and activate a virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start the application
streamlit run app.py
```

The application opens in your browser, usually at http://localhost:8501.

## Add your dataset

The supplied employee dataset is included at `dataset/employee_attrition.csv`, so the dashboard runs immediately. You may also upload another CSV or Excel file using the uploader in the left sidebar. Alternatively, save it as:

`dataset/employee_attrition.csv`

The file must contain an `Attrition` column. The application accepts common encodings such as Yes/No, 1/0, True/False, Left/Stayed. Other project columns are used when available.

## Dashboard modules

- Overview: employee count, exits, attrition and retention rates, data-quality checks.
- Department & Role: attrition rates, exit counts and group-size tables.
- Demographics: age bands, gender, education field and marital status.
- Tenure & Career: tenure buckets and career-stage distributions.
- Workload & Mobility: overtime, business travel and distance-from-home analysis.
- Downloads: filtered employee data and department KPI summary.

## Notes

- Group attrition rate = exits in group / employees in group × 100.
- Always interpret rates alongside group sizes.
- The analysis is descriptive; it does not establish causation.
- Verify the dataset source before claiming that records are actual Palo Alto Networks employees.
- Do not publish employee-identifiable data. Restrict access to raw data and follow applicable privacy rules.


## Included dataset and baseline outputs

The included CSV has 1,470 records and 31 columns. Verified baseline: 237 exits, 1,233 retained employees, 16.12% attrition and 83.88% retention. Group summaries are available in `outputs/`. Verify dataset provenance before describing these records as actual Palo Alto Networks employees.

## Run tests

```powershell
pip install pytest
pytest -q
```
