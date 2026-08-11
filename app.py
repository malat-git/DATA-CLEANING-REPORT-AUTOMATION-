import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from io import BytesIO

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Data Cleaning & Reporting Automation",
    page_icon="🧹",
    layout="wide"
)

# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown("""
<style>
    .main-title {
        font-size: 38px;
        font-weight: 700;
    }

    .subtitle {
        font-size: 18px;
        color: #666;
    }

    .section-title {
        font-size: 24px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# =========================================================
# TITLE
# =========================================================

st.markdown(
    '<div class="main-title">🧹 Data Cleaning & Reporting Automation</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Automated data preprocessing, cleaning, analysis and reporting using Python.'
    '</div>',
    unsafe_allow_html=True
)

st.divider()

# =========================================================
# LOAD DATA
# =========================================================

@st.cache_data
def load_data():

    file_path = "data/SampleSuperstore.csv"

    df = pd.read_csv(
        file_path,
        encoding="latin1"
    )

    return df


try:
    df = load_data()

except Exception as e:

    st.error(
        "Unable to load the dataset."
    )

    st.info(
        "Make sure SampleSuperstore.csv is inside the data folder."
    )

    st.stop()


# =========================================================
# ORIGINAL DATA INFORMATION
# =========================================================

original_df = df.copy()

original_rows = len(df)
original_columns = len(df.columns)

missing_before = int(df.isnull().sum().sum())
duplicates_before = int(df.duplicated().sum())


# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.header("⚙️ Cleaning Options")

remove_duplicates = st.sidebar.checkbox(
    "Remove duplicate records",
    value=True
)

fill_missing = st.sidebar.checkbox(
    "Handle missing values",
    value=True
)

standardize_text = st.sidebar.checkbox(
    "Standardize text columns",
    value=True
)

convert_dates = st.sidebar.checkbox(
    "Convert date columns",
    value=True
)


# =========================================================
# DATA CLEANING
# =========================================================

cleaned_df = df.copy()


# ---------------------------------------------------------
# Remove duplicate records
# ---------------------------------------------------------

if remove_duplicates:

    cleaned_df = cleaned_df.drop_duplicates()


# ---------------------------------------------------------
# Handle missing values
# ---------------------------------------------------------

if fill_missing:

    numeric_columns = cleaned_df.select_dtypes(
        include=np.number
    ).columns

    text_columns = cleaned_df.select_dtypes(
        include="object"
    ).columns

    # Numeric columns → median
    for column in numeric_columns:

        if cleaned_df[column].isnull().sum() > 0:

            cleaned_df[column] = cleaned_df[column].fillna(
                cleaned_df[column].median()
            )

    # Text columns → Unknown
    for column in text_columns:

        if cleaned_df[column].isnull().sum() > 0:

            cleaned_df[column] = cleaned_df[column].fillna(
                "Unknown"
            )


# ---------------------------------------------------------
# Standardize text
# ---------------------------------------------------------

if standardize_text:

    text_columns = cleaned_df.select_dtypes(
        include="object"
    ).columns

    for column in text_columns:

        cleaned_df[column] = (
            cleaned_df[column]
            .astype(str)
            .str.strip()
        )


# ---------------------------------------------------------
# Convert date columns
# ---------------------------------------------------------

if convert_dates:

    for column in cleaned_df.columns:

        if "date" in column.lower():

            try:

                cleaned_df[column] = pd.to_datetime(
                    cleaned_df[column],
                    errors="coerce"
                )

            except Exception:
                pass


# =========================================================
# CLEANED DATA INFORMATION
# =========================================================

rows_after = len(cleaned_df)

columns_after = len(cleaned_df.columns)

missing_after = int(
    cleaned_df.isnull().sum().sum()
)

duplicates_after = int(
    cleaned_df.duplicated().sum()
)

rows_removed = original_rows - rows_after

missing_fixed = missing_before - missing_after


# =========================================================
# KPI DASHBOARD
# =========================================================

st.subheader("📊 Data Quality Summary")

c1, c2, c3, c4 = st.columns(4)

with c1:

    st.metric(
        "Original Records",
        f"{original_rows:,}"
    )

with c2:

    st.metric(
        "Cleaned Records",
        f"{rows_after:,}"
    )

with c3:

    st.metric(
        "Missing Values Fixed",
        f"{missing_fixed:,}"
    )

with c4:

    st.metric(
        "Duplicates Removed",
        f"{rows_removed:,}"
    )


st.divider()


# =========================================================
# DATA QUALITY COMPARISON
# =========================================================

st.subheader("🔍 Before vs After Cleaning")

comparison = pd.DataFrame({
    "Metric": [
        "Rows",
        "Columns",
        "Missing Values",
        "Duplicate Rows"
    ],

    "Before Cleaning": [
        original_rows,
        original_columns,
        missing_before,
        duplicates_before
    ],

    "After Cleaning": [
        rows_after,
        columns_after,
        missing_after,
        duplicates_after
    ]
})

st.dataframe(
    comparison,
    use_container_width=True,
    hide_index=True
)


# =========================================================
# MISSING VALUES ANALYSIS
# =========================================================

st.subheader("⚠️ Missing Value Analysis")

missing_data = (
    original_df.isnull()
    .sum()
    .reset_index()
)

missing_data.columns = [
    "Column",
    "Missing Values"
]

missing_data = missing_data[
    missing_data["Missing Values"] > 0
]


if len(missing_data) > 0:

    fig_missing = px.bar(
        missing_data,
        x="Column",
        y="Missing Values",
        title="Missing Values by Column"
    )

    fig_missing.update_layout(
        xaxis_tickangle=-45
    )

    st.plotly_chart(
        fig_missing,
        use_container_width=True
    )

else:

    st.success(
        "✅ No missing values found in the original dataset."
    )


# =========================================================
# DUPLICATE ANALYSIS
# =========================================================

st.subheader("🔁 Duplicate Record Analysis")

duplicate_chart = pd.DataFrame({
    "Type": [
        "Duplicate Rows",
        "Unique Rows"
    ],

    "Count": [
        duplicates_before,
        original_rows - duplicates_before
    ]
})


fig_duplicates = px.pie(
    duplicate_chart,
    names="Type",
    values="Count",
    title="Duplicate vs Unique Records"
)

st.plotly_chart(
    fig_duplicates,
    use_container_width=True
)


# =========================================================
# SALES SUMMARY
# =========================================================

st.subheader("💰 Sales Summary")

if "Sales" in cleaned_df.columns:

    total_sales = cleaned_df["Sales"].sum()

    average_sales = cleaned_df["Sales"].mean()

    maximum_sale = cleaned_df["Sales"].max()

    minimum_sale = cleaned_df["Sales"].min()

    s1, s2, s3, s4 = st.columns(4)

    with s1:
        st.metric(
            "Total Sales",
            f"${total_sales:,.2f}"
        )

    with s2:
        st.metric(
            "Average Sale",
            f"${average_sales:,.2f}"
        )

    with s3:
        st.metric(
            "Highest Sale",
            f"${maximum_sale:,.2f}"
        )

    with s4:
        st.metric(
            "Lowest Sale",
            f"${minimum_sale:,.2f}"
        )


# =========================================================
# SALES BY CATEGORY
# =========================================================

if "Category" in cleaned_df.columns and "Sales" in cleaned_df.columns:

    st.subheader("📦 Sales by Category")

    category_sales = (
        cleaned_df
        .groupby("Category")["Sales"]
        .sum()
        .reset_index()
    )

    fig_category = px.bar(
        category_sales,
        x="Category",
        y="Sales",
        text_auto=".2s",
        title="Sales by Category"
    )

    st.plotly_chart(
        fig_category,
        use_container_width=True
    )


# =========================================================
# SALES BY REGION
# =========================================================

if "Region" in cleaned_df.columns and "Sales" in cleaned_df.columns:

    st.subheader("🌍 Sales by Region")

    region_sales = (
        cleaned_df
        .groupby("Region")["Sales"]
        .sum()
        .reset_index()
    )

    fig_region = px.pie(
        region_sales,
        names="Region",
        values="Sales",
        title="Sales Distribution by Region"
    )

    st.plotly_chart(
        fig_region,
        use_container_width=True
    )


# =========================================================
# PROFIT ANALYSIS
# =========================================================

if "Profit" in cleaned_df.columns:

    st.subheader("📈 Profit Analysis")

    profit_data = (
        cleaned_df
        .groupby("Category")["Profit"]
        .sum()
        .reset_index()
    )

    fig_profit = px.bar(
        profit_data,
        x="Category",
        y="Profit",
        text_auto=".2s",
        title="Profit by Category"
    )

    st.plotly_chart(
        fig_profit,
        use_container_width=True
    )


# =========================================================
# MONTHLY REPORT
# =========================================================

if "Order Date" in cleaned_df.columns and "Sales" in cleaned_df.columns:

    st.subheader("📅 Monthly Sales Report")

    monthly_data = (
        cleaned_df
        .set_index("Order Date")
        .resample("ME")["Sales"]
        .sum()
        .reset_index()
    )

    fig_monthly = px.line(
        monthly_data,
        x="Order Date",
        y="Sales",
        markers=True,
        title="Monthly Sales Trend"
    )

    st.plotly_chart(
        fig_monthly,
        use_container_width=True
    )


# =========================================================
# CLEANED DATASET PREVIEW
# =========================================================

st.subheader("🧹 Cleaned Dataset")

st.dataframe(
    cleaned_df,
    use_container_width=True,
    height=400
)


# =========================================================
# DOWNLOAD CLEANED DATASET
# =========================================================

st.subheader("📥 Download Cleaned Dataset")

csv_data = cleaned_df.to_csv(
    index=False
).encode("utf-8")


st.download_button(
    label="Download Cleaned CSV",
    data=csv_data,
    file_name="Cleaned_SampleSuperstore.csv",
    mime="text/csv"
)


# =========================================================
# AUTOMATED REPORT
# =========================================================

st.subheader("📑 Automated Data Quality Report")


report = f"""
DATA CLEANING & REPORTING AUTOMATION
====================================

DATASET SUMMARY
----------------
Original Rows      : {original_rows}
Cleaned Rows       : {rows_after}
Original Columns   : {original_columns}
Cleaned Columns    : {columns_after}

DATA QUALITY
------------
Missing Values Before : {missing_before}
Missing Values After  : {missing_after}
Missing Values Fixed  : {missing_fixed}

Duplicate Rows Before : {duplicates_before}
Duplicate Rows After  : {duplicates_after}

ROWS REMOVED
------------
{rows_removed}

SALES SUMMARY
-------------
Total Sales    : ${cleaned_df["Sales"].sum():,.2f}
Average Sales  : ${cleaned_df["Sales"].mean():,.2f}
"""


st.code(
    report,
    language="text"
)


# =========================================================
# DOWNLOAD REPORT
# =========================================================

st.download_button(
    label="📄 Download Data Quality Report",
    data=report,
    file_name="Data_Cleaning_Report.txt",
    mime="text/plain"
)


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.markdown(
    """
    <div style="text-align:center">

    <h4>Data Cleaning & Reporting Automation</h4>

    <p>
    Developed using Python • Pandas • Streamlit • Plotly
    </p>

    </div>
    """,
    unsafe_allow_html=True
)