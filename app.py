"""Streamlit web UI for the Data Validation tool."""

import io
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

from validators.engine import validate_dataframe  # noqa: E402
from validators.schemas import EmployeeRecord, SalesRecord, ProductRecord  # noqa: E402
from data.sample_data import (  # noqa: E402
    get_sample_employees,
    get_sample_sales,
    get_sample_products,
)

# ── Page config ───────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Data Validation",
    page_icon=":material/fact_check:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────

st.markdown(
    """
    <style>
    /* Sidebar – adapts to light and dark themes */
    [data-testid="stSidebar"] {
        background: var(--background-color, transparent);
    }
    [data-testid="stSidebar"] * {
        color: var(--text-color, inherit) !important;
    }
    .field-row {
        background: #f8f9fa;
        border: 1px solid #e9ecef;
        border-radius: 8px;
        padding: 10px 14px;
        margin-bottom: 8px;
        font-size: 13px;
    }
    .field-name { font-weight: 600; color: #1a1a2e; }
    .field-type { color: #6c757d; font-size: 12px; }
    .field-rule { color: #495057; margin-top: 4px; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Schema registry ───────────────────────────────────────────────────────────

SCHEMA_MAP = {
    "Employee Records": EmployeeRecord,
    "Sales Records": SalesRecord,
    "Product Inventory": ProductRecord,
}

SAMPLE_FN = {
    "Employee Records": get_sample_employees,
    "Sales Records": get_sample_sales,
    "Product Inventory": get_sample_products,
}

SCHEMA_DOCS = {
    "Employee Records": {
        "description": "Validates employee import files from HR systems.",
        "fields": [
            ("employee_id", "str", "Must start with EMP followed by digits, e.g. EMP001"),
            ("first_name", "str", "Required"),
            ("last_name", "str", "Required"),
            ("email", "EmailStr", "Must be a valid email address"),
            ("department", "str", "Required"),
            ("start_date", "date", "ISO date format YYYY-MM-DD"),
            ("salary", "float", "Must be > 0"),
            ("manager_id", "str (optional)", "Cannot equal employee_id (no self-management)"),
        ],
    },
    "Sales Records": {
        "description": "Validates sales transaction exports from the CRM or POS.",
        "fields": [
            ("transaction_id", "str", "Required unique identifier"),
            ("product_sku", "str", "Required"),
            ("quantity", "int", "Must be >= 1"),
            ("unit_price", "float", "Required"),
            ("discount_pct", "float", "Must be between 0 and 100"),
            ("transaction_date", "date", "ISO date format YYYY-MM-DD"),
            ("region", "str", f"Must be one of: North, South, East, West, EMEA, APAC, AMER"),
        ],
    },
    "Product Inventory": {
        "description": "Validates product catalogue / inventory feed from the warehouse system.",
        "fields": [
            ("sku", "str", "Must be in format SKU-XXXX (min length 6)"),
            ("name", "str", "Required"),
            ("category", "str", "Required"),
            ("unit_cost", "float", "Must be >= 0"),
            ("unit_price", "float", "Must be >= 0; must not be less than unit_cost"),
            ("stock_qty", "int", "Must be >= 0"),
            ("reorder_point", "int", "Must be >= 0"),
            ("supplier_id", "str", "Required"),
        ],
    },
}

# ── Session state: run history ────────────────────────────────────────────────

if "run_history" not in st.session_state:
    st.session_state.run_history = []


def record_run(schema_name: str, source: str, result) -> None:
    st.session_state.run_history.append(
        {
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "schema": schema_name,
            "source": source,
            "total": result.total_rows,
            "valid": result.valid_rows,
            "invalid": result.invalid_rows,
            "pass_rate": f"{result.pass_rate:.1f}%",
        }
    )


# ── Helpers ───────────────────────────────────────────────────────────────────

def show_results(valid_df: pd.DataFrame, result, schema_name: str, source: str) -> None:
    record_run(schema_name, source, result)

    st.markdown("---")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Rows", result.total_rows)
    m2.metric("Valid", result.valid_rows)
    m3.metric("Invalid", result.invalid_rows)
    m4.metric("Pass Rate", f"{result.pass_rate:.1f}%")

    if result.is_clean:
        st.success("All rows passed validation.")
    else:
        st.error(f"{result.invalid_rows} row(s) failed validation.")

    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Valid Rows")
        if not valid_df.empty:
            st.dataframe(valid_df, use_container_width=True)
        else:
            st.info("No valid rows.")
    with col_b:
        st.subheader("Errors")
        if result.errors:
            err_df = pd.DataFrame(result.errors)[["row", "field", "message", "value"]]
            st.dataframe(err_df, use_container_width=True, hide_index=True)

            # Error breakdown by field
            st.markdown("**Errors by field**")
            field_counts = err_df["field"].value_counts().rename_axis("field").reset_index(name="count")
            st.bar_chart(field_counts.set_index("field"))
        else:
            st.info("No errors found.")

    if result.errors:
        st.markdown("---")
        c1, c2 = st.columns(2)
        c1.download_button(
            "Download valid rows (CSV)",
            icon=":material/download:",
            data=valid_df.to_csv(index=False).encode(),
            file_name="valid_rows.csv",
            mime="text/csv",
        )
        c2.download_button(
            "Download error report (CSV)",
            icon=":material/download:",
            data=pd.DataFrame(result.errors).to_csv(index=False).encode(),
            file_name="errors.csv",
            mime="text/csv",
        )


# ── Sidebar ───────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("## Data Validation")
    st.markdown("---")

    page = st.radio(
        "Navigation",
        ["Validate", "Schema Reference", "Run History"],
        label_visibility="collapsed",
    )

    st.markdown("---")
    total_runs = len(st.session_state.run_history)
    st.metric("Runs this session", total_runs)
    st.caption(f"Schemas available: {len(SCHEMA_MAP)}")


# ── Pages ─────────────────────────────────────────────────────────────────────

# ── VALIDATE ─────────────────────────────────────────────────────────────────
if page == "Validate":
    st.title("Data Validation")
    st.caption("Validate CSV or Excel files against a Pydantic schema, or explore built-in sample data.")

    schema_choice = st.selectbox("Schema", list(SCHEMA_MAP.keys()))
    schema = SCHEMA_MAP[schema_choice]

    tab_upload, tab_sample = st.tabs(["Upload File", "Sample Data"])

    with tab_upload:
        uploaded = st.file_uploader(
            "Choose a CSV or Excel file",
            type=["csv", "xlsx", "xls"],
        )
        if uploaded:
            try:
                df = pd.read_csv(uploaded) if uploaded.name.endswith(".csv") else pd.read_excel(uploaded)
                st.markdown(f"**Rows:** {len(df)} | **Columns:** {len(df.columns)}")
                with st.expander("Preview raw data"):
                    st.dataframe(df, use_container_width=True)
                valid_df, result = validate_dataframe(df, schema)
                show_results(valid_df, result, schema_choice, f"upload: {uploaded.name}")
            except Exception as e:
                st.error(f"Could not read file: {e}")

    with tab_sample:
        st.caption("Built-in sample data with intentional errors for demonstration.")
        df_sample = SAMPLE_FN[schema_choice]()
        with st.expander("View raw data"):
            st.dataframe(df_sample, use_container_width=True)
        if st.button("Run Validation", icon=":material/play_arrow:", type="primary"):
            valid_df_s, result_s = validate_dataframe(df_sample, schema)
            show_results(valid_df_s, result_s, schema_choice, "sample data")
        else:
            st.info("Click Run Validation to validate the sample data above.")


# ── SCHEMA REFERENCE ─────────────────────────────────────────────────────────
elif page == "Schema Reference":
    st.title("Schema Reference")
    st.caption("Field definitions and validation rules for each available schema.")

    for schema_name, info in SCHEMA_DOCS.items():
        with st.expander(schema_name, expanded=True):
            st.markdown(f"_{info['description']}_")
            st.markdown("")
            header = st.columns([2, 2, 4])
            header[0].markdown("**Field**")
            header[1].markdown("**Type**")
            header[2].markdown("**Rule**")
            st.divider()
            for field_name, field_type, rule in info["fields"]:
                row = st.columns([2, 2, 4])
                row[0].markdown(f"`{field_name}`")
                row[1].markdown(f"_{field_type}_")
                row[2].markdown(rule)


# ── RUN HISTORY ───────────────────────────────────────────────────────────────
elif page == "Run History":
    st.title("Run History")
    st.caption("Validation runs from this session.")

    if not st.session_state.run_history:
        st.info("No runs yet. Go to Validate and run a validation.")
    else:
        if st.button("Clear history", icon=":material/delete:"):
            st.session_state.run_history = []
            st.rerun()

        history_df = pd.DataFrame(reversed(st.session_state.run_history))
        st.dataframe(history_df, use_container_width=True, hide_index=True)

        st.markdown("---")
        st.subheader("Pass rate over runs")
        chart_df = pd.DataFrame(st.session_state.run_history)
        chart_df["pass_rate_num"] = chart_df["pass_rate"].str.rstrip("%").astype(float)
        chart_df.index = chart_df.index + 1
        st.line_chart(chart_df["pass_rate_num"], y_label="Pass Rate (%)")
