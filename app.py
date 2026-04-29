"""Streamlit web UI for the Data Validation tool."""

import io
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

from validators.engine import validate_dataframe  # noqa: E402
from validators.schemas import EmployeeRecord, SalesRecord  # noqa: E402

# page config
st.set_page_config(page_title="Data Validation", page_icon="✅", layout="wide")
st.markdown("<style>[data-testid='stSidebar']{background:#111111}</style>", unsafe_allow_html=True)

SCHEMA_MAP = {"Employee Records": EmployeeRecord, "Sales Records": SalesRecord}

SAMPLE_EMPLOYEE = """employee_id,first_name,last_name,email,department,start_date,salary,manager_id
EMP001,Alice,Smith,alice@example.com,Engineering,2022-01-10,95000,EMP010
EMP002,Bob,Jones,bob@example.com,Marketing,2021-06-15,72000,EMP001
BAD_ID,Carol,White,not-an-email,HR,2023-03-01,-5000,EMP001
EMP003,Dave,Brown,dave@example.com,Engineering,2020-11-20,85000,EMP003
"""

SAMPLE_SALES = """transaction_id,product_sku,quantity,unit_price,discount_pct,transaction_date,region
TXN001,SKU-A,10,29.99,0.0,2024-01-15,North
TXN002,SKU-B,-5,14.99,0.0,2024-01-16,South
TXN003,SKU-C,3,0.00,150.0,2024-01-17,East
TXN004,SKU-D,7,49.99,0.05,2024-01-18,West
"""

with st.sidebar:
    st.markdown("## ✅ Data Validation")
    st.markdown("---")
    schema_choice = st.radio("Schema", list(SCHEMA_MAP.keys()))
    st.markdown("---")
    st.caption("Upload a CSV/Excel file or try the built-in sample data.")


def show_results(valid_df, result):
    st.markdown("---")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Rows", result.total_rows)
    m2.metric("Valid", result.valid_rows)
    m3.metric("Invalid", result.invalid_rows)
    m4.metric("Pass Rate", f"{result.pass_rate:.1f}%")
    if result.is_clean:
        st.success("All rows passed validation!")
    else:
        st.error(f"{result.invalid_rows} row(s) failed validation.")
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Valid Rows")
        st.dataframe(valid_df, use_container_width=True) if not valid_df.empty else st.info("No valid rows.")
    with col_b:
        st.subheader("Errors")
        if result.errors:
            st.dataframe(pd.DataFrame(result.errors)[["row","field","message","value"]], use_container_width=True, hide_index=True)
        else:
            st.info("No errors found.")
    if result.errors:
        st.markdown("---")
        c1, c2 = st.columns(2)
        c1.download_button("Download valid rows (CSV)", valid_df.to_csv(index=False).encode(), "valid_rows.csv", "text/csv")
        c2.download_button("Download error report (CSV)", pd.DataFrame(result.errors).to_csv(index=False).encode(), "errors.csv", "text/csv")


st.title("Data Validation")
st.caption(f"Schema: **{schema_choice}** (Pydantic v2)")

tab_upload, tab_sample = st.tabs(["Upload File", "Try Sample Data"])

with tab_upload:
    uploaded = st.file_uploader("Choose a CSV or Excel file", type=["csv","xlsx","xls"])
    if uploaded:
        try:
            df = pd.read_csv(uploaded) if uploaded.name.endswith(".csv") else pd.read_excel(uploaded)
            st.markdown(f"**Rows:** {len(df)} | **Columns:** {len(df.columns)}")
            with st.expander("Preview raw data"):
                st.dataframe(df, use_container_width=True)
            valid_df, result = validate_dataframe(df, SCHEMA_MAP[schema_choice])
            show_results(valid_df, result)
        except Exception as e:
            st.error(f"Could not read file: {e}")

with tab_sample:
    sample_csv = SAMPLE_EMPLOYEE if schema_choice == "Employee Records" else SAMPLE_SALES
    st.caption("Built-in sample data with intentional errors for demonstration.")
    with st.expander("View raw CSV"):
        st.code(sample_csv, language="csv")
    df_sample = pd.read_csv(io.StringIO(sample_csv))
    valid_df_s, result_s = validate_dataframe(df_sample, SCHEMA_MAP[schema_choice])
    show_results(valid_df_s, result_s)
