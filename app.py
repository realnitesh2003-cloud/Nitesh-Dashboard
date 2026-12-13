
import io
import json
import re
from datetime import datetime

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Nitesh Analytics Studio",
    page_icon="📊",
    layout="wide"
)

# =============== PREMIUM TECH DESIGN ===============
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

.stApp {
    background: #080f1e;
    color: #edf3ff;
    font-family: 'DM Sans', sans-serif;
}
[data-testid="stSidebar"] {
    background: #101b30;
    border-right: 1px solid #344c70;
}
[data-testid="stHeader"] {
    background: rgba(8,15,30,.9);
}
.block-container {
    max-width: 1800px;
    padding-top: 1.5rem;
}
.hero {
    padding: 30px;
    border: 1px solid #41628c;
    border-radius: 22px;
    background: linear-gradient(120deg,#203b62,#101b30);
    margin-bottom: 22px;
    box-shadow: 0 10px 35px #0005;
}
.hero h1 {
    color: white;
    font-size: 38px;
    font-weight: 800;
}
.hero p {
    color: #b9c9e2;
}
.kpi {
    background: linear-gradient(145deg,#1b304e,#111d32);
    border: 1px solid #45648b;
    border-radius: 16px;
    padding: 18px;
    min-height: 110px;
}
.kpi-label {
    color: #9fb8d8;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1px;
}
.kpi-value {
    color: white;
    font-size: 27px;
    font-weight: 800;
    margin-top: 10px;
}
.section {
    font-size: 21px;
    font-weight: 800;
    color: white;
    margin: 22px 0 12px;
}
div[data-testid="stMetric"] {
    background: #152741;
    border: 1px solid #3b587d;
    border-radius: 14px;
    padding: 14px;
}
.stButton button, .stDownloadButton button {
    border-radius: 10px;
    font-weight: 700;
}
</style>
""", unsafe_allow_html=True)


# =============== FILE READER ===============
def read_file(file):
    name = file.name.lower()
    raw = file.getvalue()

    if name.endswith((".xlsx", ".xls")):
        return pd.read_excel(io.BytesIO(raw))

    if name.endswith(".csv"):
        try:
            return pd.read_csv(io.BytesIO(raw))
        except UnicodeDecodeError:
            return pd.read_csv(io.BytesIO(raw), encoding="latin-1")

    if name.endswith(".json"):
        data = json.loads(raw.decode("utf-8-sig"))
        if isinstance(data, list):
            return pd.json_normalize(data)
        if isinstance(data, dict):
            for value in data.values():
                if isinstance(value, list):
                    return pd.json_normalize(value)
            return pd.json_normalize(data)

    if name.endswith(".txt"):
        text = raw.decode("utf-8", errors="replace")
        try:
            return pd.read_csv(io.StringIO(text), sep=None, engine="python")
        except Exception:
            return pd.DataFrame({
                "Extracted Text": [
                    x for x in text.splitlines() if x.strip()
                ]
            })

    if name.endswith(".pdf"):
        import pdfplumber
        with pdfplumber.open(io.BytesIO(raw)) as pdf:
            tables = []
            for page in pdf.pages:
                tables.extend(page.extract_tables() or [])
            if tables:
                table = max(tables, key=len)
                if len(table) > 1:
                    return pd.DataFrame(table[1:], columns=table[0])
            text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        return pd.DataFrame({
            "Extracted Text": [x for x in text.splitlines() if x.strip()]
        })

    if name.endswith((".png", ".jpg", ".jpeg", ".tiff", ".bmp")):
        from PIL import Image
        import pytesseract
        image = Image.open(io.BytesIO(raw))
        text = pytesseract.image_to_string(image)
        return pd.DataFrame({
            "Extracted Text": [x for x in text.splitlines() if x.strip()]
        })

    raise ValueError("Unsupported file format")


# =============== DATA CLEANING ===============
def clean_data(data):
    df = data.copy()

    df.columns = [
        re.sub(r"\s+", "_", str(c).strip()).strip("_") or f"Column_{i+1}"
        for i, c in enumerate(df.columns)
    ]

    df = df.dropna(how="all")
    df = df.drop_duplicates()

    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].map(
            lambda x: x.strip() if isinstance(x, str) else x
        )
        df[col] = df[col].replace("", pd.NA)

    for col in df.columns:
        if df[col].dtype == "object":
            values = df[col].dropna()
            if len(values):
                converted = pd.to_numeric(
                    values.astype(str).str.replace(",", "", regex=False),
                    errors="coerce"
                )
                if converted.notna().mean() >= 0.85:
                    df[col] = pd.to_numeric(
                        df[col].astype(str).str.replace(",", "", regex=False),
                        errors="coerce"
                    )

    return df


# =============== EXCEL EXPORT ===============
def excel_export(df):
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Dashboard Data")
    return buffer.getvalue()


# =============== HEADER ===============
st.markdown("""
<div class="hero">
    <div style="color:#ffad62;letter-spacing:3px;font-weight:800;">
        YOUR DATA · SMARTER DECISIONS
    </div>
    <h1>◈ NITESH ANALYTICS STUDIO</h1>
    <p>Dynamic Business Intelligence · Data Automation · Interactive Reports</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## ◈ NITESH STUDIO")
    st.caption("DATA INTELLIGENCE WORKSPACE")
    st.divider()
    st.markdown("### Dashboard Modules")
    st.write("01 · Data Upload")
    st.write("02 · Edit Data")
    st.write("03 · Dynamic Filters")
    st.write("04 · Analytics & Trends")
    st.write("05 · Export Reports")
    st.divider()
    st.caption("Excel · CSV · JSON · TXT · PDF · Images")


# =============== UPLOAD ===============
uploaded = st.file_uploader(
    "📂 Upload your data file",
    type=[
        "xlsx", "xls", "csv", "json", "txt",
        "pdf", "jpg", "jpeg", "png", "tiff", "bmp"
    ]
)

if uploaded is None:
    st.info("Upload your data file to activate the dashboard.")

    a, b, c = st.columns(3)
    for col, label, value in [
        (a, "01 · IMPORT", "Multiple File Formats"),
        (b, "02 · EDIT", "Editable Data Table"),
        (c, "03 · ANALYZE", "Dynamic Analytics"),
    ]:
        col.markdown(
            f"""
            <div class="kpi">
                <div class="kpi-label">{label}</div>
                <div class="kpi-value">{value}</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    st.stop()


# =============== PROCESS FILE ===============
try:
    original_df = read_file(uploaded)
    df = clean_data(original_df)

    if df.empty:
        st.error("No usable data found.")
        st.stop()

except Exception as error:
    st.error(f"File processing error: {error}")
    st.stop()


# =============== EDITABLE DATA ===============
st.markdown(
    '<div class="section">01 / EDIT YOUR DATA</div>',
    unsafe_allow_html=True
)

st.caption(
    "Edit cells directly below. Changes will update the dashboard and exports."
)

edited_df = st.data_editor(
    df,
    num_rows="dynamic",
    use_container_width=True,
    hide_index=True,
    key="editable_data",
)

# Use edited data for all subsequent calculations.
df = edited_df.copy()

# Convert date-like columns.
numeric_cols = df.select_dtypes(include="number").columns.tolist()
date_cols = []

for col in df.columns:
    if col not in numeric_cols and df[col].notna().any():
        parsed = pd.to_datetime(df[col], errors="coerce")
        if parsed.notna().mean() >= 0.75:
            df[col] = parsed
            date_cols.append(col)

categorical_cols = [
    c for c in df.columns
    if c not in numeric_cols and c not in date_cols
]


# =============== DYNAMIC FILTERS ===============
st.markdown(
    '<div class="section">02 / DYNAMIC FILTER SYSTEM</div>',
    unsafe_allow_html=True
)

filtered = df.copy()

def find_column(names):
    for col in categorical_cols:
        normalized = str(col).lower().replace("_", " ").strip()
        if normalized in names:
            return col
    return None

state_col = find_column(["state", "state name", "province"])
district_col = find_column(["district", "district name"])
category_col = find_column(["category", "product category", "segment"])

with st.container(border=True):
    f1, f2, f3 = st.columns(3)

    # STATE FILTER
    if state_col:
        states = sorted(df[state_col].dropna().astype(str).unique())
        with f1:
            selected_states = st.multiselect(
                "Select State",
                states,
                default=states
            )
        filtered = filtered[
            filtered[state_col].astype(str).isin(selected_states)
        ]

    # DISTRICT FILTER - options depend on selected State
    if district_col:
        districts = sorted(
            filtered[district_col].dropna().astype(str).unique()
        )
        with f2:
            selected_districts = st.multiselect(
                "Select District",
                districts,
                default=districts
            )
        filtered = filtered[
            filtered[district_col].astype(str).isin(selected_districts)
        ]

    # CATEGORY FILTER
    if category_col:
        categories = sorted(
            filtered[category_col].dropna().astype(str).unique()
        )
        with f3:
            selected_categories = st.multiselect(
                "Select Category",
                categories,
                default=categories
            )
        filtered = filtered[
            filtered[category_col].astype(str).isin(selected_categories)
        ]

    # Other categorical filters
    other_cols = [
        c for c in categorical_cols
        if c not in [state_col, district_col, category_col]
    ]

    for col in other_cols[:4]:
        options = sorted(df[col].dropna().astype(str).unique())
        if 1 < len(options) <= 200:
            selected = st.multiselect(
                f"Filter {col}",
                options,
                default=options,
                key=f"other_{col}"
            )
            filtered = filtered[
                filtered[col].astype(str).isin(selected)
            ]

    # Date filter
    if date_cols:
        date_field = st.selectbox("Select Date Field", date_cols)
        dates = filtered[date_field].dropna()

        if not dates.empty:
            date_range = st.date_input(
                "Select Date Range",
                value=(dates.min().date(), dates.max().date()),
                key="date_range"
            )

            if isinstance(date_range, tuple) and len(date_range) == 2:
                start_date, end_date = date_range
                filtered = filtered[
                    filtered[date_field].dt.date.between(
                        start_date, end_date
                    )
                ]


# =============== KPI DASHBOARD ===============
st.markdown(
    '<div class="section">03 / LIVE BUSINESS OVERVIEW</div>',
    unsafe_allow_html=True
)

quality = 100 * (
    1 - df.isna().sum().sum() / max(1, df.size)
)

kpi_values = [
    ("TOTAL RECORDS", f"{len(filtered):,}"),
    ("TOTAL FIELDS", f"{len(df.columns):,}"),
    ("NUMERIC FIELDS", f"{len(numeric_cols):,}"),
    ("CATEGORIES", f"{len(categorical_cols):,}"),
    ("DATA QUALITY", f"{quality:.1f}%"),
]

cols = st.columns(5)

for col, (label, value) in zip(cols, kpi_values):
    col.markdown(
        f"""
        <div class="kpi">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


# =============== ANALYTICS & TRENDS ===============
st.markdown(
    '<div class="section">04 / INTERACTIVE ANALYTICS</div>',
    unsafe_allow_html=True
)

if filtered.empty:
    st.warning("No data matches these filters. Change your selection.")

else:
    if numeric_cols:
        metric = st.selectbox(
            "Select Primary Metric",
            numeric_cols
        )

        total = filtered[metric].sum()
        average = filtered[metric].mean()

        m1, m2, m3 = st.columns(3)

        m1.metric("TOTAL " + metric, f"{total:,.2f}")
        m2.metric("AVERAGE " + metric, f"{average:,.2f}")
        m3.metric("FILTERED RECORDS", f"{len(filtered):,}")

        if categorical_cols:
            category = st.selectbox(
                "Select Chart Category",
                categorical_cols
            )

            grouped = (
                filtered.groupby(category, dropna=False)[metric]
                .sum()
                .reset_index()
                .sort_values(metric, ascending=False)
                .head(30)
            )

            c1, c2 = st.columns(2)

            with c1:
                fig = px.bar(
                    grouped,
                    x=category,
                    y=metric,
                    title=f"{metric} by {category}",
                    template="plotly_dark"
                )
                st.plotly_chart(fig, use_container_width=True)

            with c2:
                fig = px.pie(
                    grouped,
                    names=category,
                    values=metric,
                    title=f"{metric} Share",
                    hole=0.45,
                    template="plotly_dark"
                )
                st.plotly_chart(fig, use_container_width=True)

        # DATA TREND
        if date_cols:
            st.markdown("### 📈 Dynamic Data Trend")

            trend_date = st.selectbox(
                "Select Trend Date",
                date_cols,
                key="trend_date"
            )

            trend_data = filtered.dropna(
                subset=[trend_date]
            ).copy()

            if not trend_data.empty:
                trend_data["Period"] = (
                    trend_data[trend_date]
                    .dt.to_period("M")
                    .astype(str)
                )

                trend = (
                    trend_data.groupby("Period")[metric]
                    .sum()
                    .reset_index()
                )

                fig = px.line(
                    trend,
                    x="Period",
                    y=metric,
                    markers=True,
                    title=f"{metric} Monthly Trend",
                    template="plotly_dark"
                )

                fig.update_traces(
                    line_width=3,
                    marker_size=9
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

    else:
        st.info("No numeric columns found for metric charts.")

    # RELATIONSHIP CHART
    if len(categorical_cols) >= 2:
        st.markdown("### Category Relationship")

        x = st.selectbox(
            "Select X Axis",
            categorical_cols,
            key="rel_x"
        )

        y_options = [c for c in categorical_cols if c != x]

        y = st.selectbox(
            "Select Segment",
            y_options,
            key="rel_y"
        )

        counts = (
            filtered.groupby([x, y])
            .size()
            .reset_index(name="Records")
        )

        fig = px.bar(
            counts,
            x=x,
            y="Records",
            color=y,
            barmode="stack",
            template="plotly_dark"
        )

        st.plotly_chart(fig, use_container_width=True)


# =============== DOWNLOAD SYSTEM ===============
st.markdown(
    '<div class="section">05 / DOWNLOAD YOUR REPORT</div>',
    unsafe_allow_html=True
)

st.caption(
    "Exports include your edited data and currently selected filters."
)

d1, d2 = st.columns(2)

with d1:
    st.download_button(
        "⬇ DOWNLOAD FILTERED CSV",
        data=filtered.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name="Nitesh_Filtered_Data.csv",
        mime="text/csv",
        use_container_width=True,
        disabled=filtered.empty
    )

with d2:
    st.download_button(
        "⬇ DOWNLOAD FILTERED EXCEL",
        data=excel_export(filtered),
        file_name="Nitesh_Filtered_Data.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
        disabled=filtered.empty
    )

st.markdown(
    '<div class="section">06 / FINAL DATA TABLE</div>',
    unsafe_allow_html=True
)

st.dataframe(
    filtered,
    use_container_width=True,
    hide_index=True
)

st.divider()

st.caption(
    "Nitesh Analytics Studio · Dynamic Business Intelligence · "
    + datetime.now().strftime("%d %b %Y · %I:%M %p")
)
