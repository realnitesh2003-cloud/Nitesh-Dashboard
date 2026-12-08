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
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Premium UI ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: #0b1020; color: #eef2ff; }
[data-testid="stHeader"] { background: rgba(11,16,32,.92); }
.block-container { padding-top: 1.6rem; max-width: 1800px; }
[data-testid="stSidebar"] { background: #10182b; border-right: 1px solid #26334d; }
.hero {
  padding: 28px 32px; border: 1px solid #263653; border-radius: 22px;
  background: radial-gradient(circle at 85% 10%, #243d70 0, #172440 30%, #111a2e 72%);
  margin-bottom: 22px;
}
.hero h1 { font-size: clamp(28px, 3vw, 44px); font-weight: 800; margin: 0; color: #fff; }
.hero p { color: #b8c5dc; font-size: 15px; margin: 8px 0 0; }
.eyebrow { color: #78a9ff; letter-spacing: 2px; font-size: 11px; font-weight: 800; }
.kpi {
  background: linear-gradient(145deg,#17243b,#111a2c); border: 1px solid #293b5b;
  border-radius: 16px; padding: 16px 18px; min-height: 105px;
}
.kpi-label { color: #9fb0ca; font-size: 12px; font-weight: 600; }
.kpi-value { color: #fff; font-size: 25px; font-weight: 800; margin-top: 8px; }
.section-title { color: #f2f5ff; font-size: 19px; font-weight: 750; margin: 12px 0; }
div[data-testid="stMetric"] { background:#17243b; border:1px solid #293b5b; padding:14px; border-radius:14px; }
.stButton button { border-radius: 10px; font-weight: 700; }
[data-testid="stDataFrame"] { border: 1px solid #293b5b; border-radius: 12px; }
small, .muted { color:#9fb0ca; }
</style>
""", unsafe_allow_html=True)

def read_upload(file):
    name = file.name.lower()
    raw = file.getvalue()
    if name.endswith((".xlsx", ".xls")):
        book = pd.ExcelFile(io.BytesIO(raw))
        sheet = st.sidebar.selectbox("Select worksheet", book.sheet_names)
        return pd.read_excel(io.BytesIO(raw), sheet_name=sheet), "Spreadsheet"
    if name.endswith(".csv"):
        try:
            return pd.read_csv(io.BytesIO(raw)), "CSV"
        except UnicodeDecodeError:
            return pd.read_csv(io.BytesIO(raw), encoding="latin-1"), "CSV"
    if name.endswith(".json"):
        obj = json.loads(raw.decode("utf-8-sig"))
        if isinstance(obj, list):
            return pd.json_normalize(obj), "JSON"
        if isinstance(obj, dict):
            for value in obj.values():
                if isinstance(value, list) and value and isinstance(value[0], dict):
                    return pd.json_normalize(value), "JSON"
            return pd.json_normalize(obj), "JSON"
    if name.endswith(".txt"):
        text = raw.decode("utf-8", errors="replace")
        try:
            return pd.read_csv(io.StringIO(text), sep=None, engine="python"), "Text table"
        except Exception:
            lines = [x.strip() for x in text.splitlines() if x.strip()]
            return pd.DataFrame({"Extracted text": lines}), "Text"
    if name.endswith(".pdf"):
        try:
            import pdfplumber
            tables = []
            with pdfplumber.open(io.BytesIO(raw)) as pdf:
                for page in pdf.pages:
                    tables.extend(page.extract_tables() or [])
            if tables:
                table = max(tables, key=len)
                return pd.DataFrame(table[1:], columns=table[0]), "PDF table"
            with pdfplumber.open(io.BytesIO(raw)) as pdf:
                text = "\n".join((p.extract_text() or "") for p in pdf.pages)
            lines = [x.strip() for x in text.splitlines() if x.strip()]
            return pd.DataFrame({"Extracted text": lines}), "PDF text"
        except ImportError:
            raise ValueError("PDF support needs pdfplumber. Add it to requirements.txt.")
    if name.endswith((".png", ".jpg", ".jpeg", ".tiff", ".bmp")):
        try:
            from PIL import Image
            import pytesseract
            image = Image.open(io.BytesIO(raw))
            text = pytesseract.image_to_string(image)
            lines = [x.strip() for x in text.splitlines() if x.strip()]
            if not lines:
                raise ValueError("No readable text found in this image.")
            # OCR text is preserved as rows; tabular OCR may need review.
            return pd.DataFrame({"Extracted text": lines}), "Image OCR"
        except ImportError:
            raise ValueError("Image OCR needs Pillow and pytesseract. Install Tesseract OCR on the server too.")
    raise ValueError("Unsupported file type. Upload XLSX, XLS, CSV, JSON, TXT, PDF, JPG or PNG.")

def clean_data(source):
    df = source.copy()
    report = []
    before_rows, before_cols = df.shape

    # Normalize headers and remove fully empty rows/columns.
    old_cols = list(df.columns)
    df.columns = [re.sub(r"\s+", "_", str(c).strip()).strip("_") or f"Column_{i+1}"
                  for i, c in enumerate(df.columns)]
    if old_cols != list(df.columns):
        report.append("Standardized column names.")
    empty_cols = df.columns[df.isna().all()].tolist()
    if empty_cols:
        df = df.drop(columns=empty_cols)
        report.append(f"Removed {len(empty_cols)} completely empty column(s).")
    empty_rows = int(df.isna().all(axis=1).sum())
    if empty_rows:
        df = df.dropna(how="all")
        report.append(f"Removed {empty_rows} completely empty row(s).")
    duplicates = int(df.duplicated().sum())
    if duplicates:
        df = df.drop_duplicates()
        report.append(f"Removed {duplicates} exact duplicate row(s).")

    # Trim whitespace in text columns and normalize blank strings.
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].map(lambda x: x.strip() if isinstance(x, str) else x)
        df[col] = df[col].replace("", pd.NA)

    # Convert columns that are overwhelmingly numeric or date-like.
    for col in df.columns:
        if df[col].dtype == "object":
            non_null = df[col].dropna()
            if len(non_null) > 0:
                numeric = pd.to_numeric(non_null.astype(str).str.replace(",", "", regex=False)
                                         .str.replace(r"^[₹$€£]\s*", "", regex=True), errors="coerce")
                if numeric.notna().mean() >= 0.85:
                    cleaned = df[col].astype("string").str.replace(",", "", regex=False)
                    cleaned = cleaned.str.replace(r"^[₹$€£]\s*", "", regex=True)
                    df[col] = pd.to_numeric(cleaned, errors="coerce")
                    report.append(f"Converted '{col}' to numeric.")
    missing_cells = int(df.isna().sum().sum())
    if not report:
        report.append("No structural issues found; data was checked and whitespace normalized.")
    return df, {
        "rows_before": before_rows, "rows_after": len(df),
        "columns_before": before_cols, "columns_after": len(df.columns),
        "duplicates_removed": duplicates, "missing_cells": missing_cells,
        "actions": report,
    }

def fmt_num(value):
    try:
        return f"{value:,.2f}" if isinstance(value, float) and not value.is_integer() else f"{value:,.0f}"
    except Exception:
        return str(value)

# ---------- Brand / Landing ----------
st.markdown("""
<div class="hero">
  <div class="eyebrow">YOUR DATA. CLEARER DECISIONS.</div>
  <h1>Nitesh Analytics Studio</h1>
  <p>Transform raw files into clean, interactive business intelligence dashboards.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## ◈ NITESH STUDIO")
    st.caption("DATA WORKSPACE")
    st.markdown("---")
    st.markdown("### Workspace")
    st.write("Upload → Clean → Explore")
    st.markdown("---")
    st.caption("Supported: Excel · CSV · JSON · TXT · PDF · JPG · PNG")
    st.caption("Large files may need more memory and processing time.")

uploaded = st.file_uploader(
    "Upload your data file",
    type=["xlsx", "xls", "csv", "json", "txt", "pdf", "jpg", "jpeg", "png", "tiff", "bmp"],
    help="Excel, CSV, JSON, text, PDF tables and images containing readable text are supported.",
)

if uploaded is None:
    st.markdown("### One workspace for your data")
    a, b, c = st.columns(3)
    a.markdown('<div class="kpi"><div class="kpi-label">01 · IMPORT</div><div class="kpi-value">Any supported file</div><p class="muted">Bring spreadsheets, structured data or documents.</p></div>', unsafe_allow_html=True)
    b.markdown('<div class="kpi"><div class="kpi-label">02 · PREPARE</div><div class="kpi-value">Auto cleaning</div><p class="muted">Standardize and inspect data before analysis.</p></div>', unsafe_allow_html=True)
    c.markdown('<div class="kpi"><div class="kpi-label">03 · ANALYZE</div><div class="kpi-value">Live dashboard</div><p class="muted">Explore KPIs, trends and category breakdowns.</p></div>', unsafe_allow_html=True)
    st.info("Upload a file to generate your dashboard.")
    st.stop()

try:
    raw_df, source_type = read_upload(uploaded)
    if raw_df.empty:
        st.warning("The uploaded file did not contain usable rows.")
        st.stop()
    clean_df, report = clean_data(raw_df)
except Exception as exc:
    st.error(f"Could not process this file: {exc}")
    st.stop()

st.markdown("### Data preparation")
left, right = st.columns([1.4, 1])
with left:
    st.success(f"File processed: {uploaded.name} · {source_type}")
    st.caption("Automatic cleaning is rule-based in this version. Review the cleaned preview before relying on business results.")
    for action in report["actions"]:
        st.write("✓ " + action)
with right:
    st.metric("Rows cleaned", f'{report["rows_before"]:,} → {report["rows_after"]:,}')
    st.metric("Missing cells remaining", f'{report["missing_cells"]:,}')

with st.expander("Preview cleaned data", expanded=False):
    st.dataframe(clean_df.head(500), use_container_width=True, hide_index=True)
    st.download_button(
        "Download cleaned Excel",
        data=(lambda buf: (clean_df.to_excel(buf, index=False), buf.getvalue())[1])(io.BytesIO()),
        file_name="nitesh_cleaned_data.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    st.download_button(
        "Download cleaned CSV", data=clean_df.to_csv(index=False).encode("utf-8-sig"),
        file_name="nitesh_cleaned_data.csv", mime="text/csv",
    )

df = clean_df.copy()
numeric_cols = df.select_dtypes(include="number").columns.tolist()
date_cols = []
for col in df.columns:
    if col not in numeric_cols and df[col].notna().any():
        converted = pd.to_datetime(df[col], errors="coerce")
        if converted.notna().mean() >= 0.75:
            df[col] = converted
            date_cols.append(col)
categorical_cols = [c for c in df.columns if c not in numeric_cols and c not in date_cols]

st.markdown('<div class="section-title">Business overview</div>', unsafe_allow_html=True)
kpis = st.columns(5)
kpi_values = [
    ("TOTAL RECORDS", f"{len(df):,}"),
    ("TOTAL FIELDS", f"{len(df.columns):,}"),
    ("NUMERIC FIELDS", f"{len(numeric_cols):,}"),
    ("CATEGORIES", f"{len(categorical_cols):,}"),
    ("DATA QUALITY", f"{max(0, 100 - (report['missing_cells'] / max(1, df.size) * 100)):.1f}%"),
]
for col, (label, value) in zip(kpis, kpi_values):
    col.markdown(f'<div class="kpi"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div></div>', unsafe_allow_html=True)

# Global filters apply to every chart and table.
with st.sidebar:
    st.markdown("---")
    st.markdown("### Interactive filters")
    filtered = df.copy()
    for col in categorical_cols[:5]:
        vals = filtered[col].dropna().unique().tolist()
        if 1 < len(vals) <= 100:
            chosen = st.multiselect(f"{col}", options=vals, default=vals, key=f"filter_{col}")
            filtered = filtered[filtered[col].isin(chosen)]
    if date_cols:
        date_col = st.selectbox("Date range field", date_cols)
        valid_dates = filtered[date_col].dropna()
        if not valid_dates.empty:
            start, end = st.date_input("Date range", value=(valid_dates.min().date(), valid_dates.max().date()))
            filtered = filtered[filtered[date_col].dt.date.between(start, end)]

st.markdown('<div class="section-title">Interactive analytics</div>', unsafe_allow_html=True)
if filtered.empty:
    st.warning("No records match the selected filters. Adjust the filters in the sidebar.")
else:
    if numeric_cols:
        metric_col = st.selectbox("Primary metric", numeric_cols, key="metric_select")
        total = filtered[metric_col].sum()
        avg = filtered[metric_col].mean()
        m1, m2, m3 = st.columns(3)
        m1.metric(f"Total {metric_col}", fmt_num(total))
        m2.metric(f"Average {metric_col}", fmt_num(avg))
        m3.metric("Filtered records", f"{len(filtered):,}")

        if categorical_cols:
            category = st.selectbox("Break down by", categorical_cols, key="category_select")
            grouped = (filtered.groupby(category, dropna=False)[metric_col].sum()
                       .reset_index().sort_values(metric_col, ascending=False).head(25))
            chart1, chart2, chart3 = st.columns(3)
            with chart1:
                st.plotly_chart(px.bar(grouped, x=category, y=metric_col, title=f"{metric_col} by {category}",
                                       template="plotly_dark"), use_container_width=True)
            with chart2:
                st.plotly_chart(px.pie(grouped, names=category, values=metric_col,
                                       title=f"{metric_col} share", template="plotly_dark"), use_container_width=True)
            with chart3:
                st.plotly_chart(px.treemap(grouped, path=[category], values=metric_col,
                                           title="Category contribution", template="plotly_dark"),
                                use_container_width=True)

        if date_cols:
            trend_date = st.selectbox("Trend date", date_cols, key="trend_date")
            trend = filtered.dropna(subset=[trend_date]).groupby(
                filtered[trend_date].dt.to_period("M").astype(str)
            )[metric_col].sum().reset_index()
            trend.columns = ["Period", metric_col]
            st.plotly_chart(px.line(trend, x="Period", y=metric_col, markers=True,
                                    title=f"{metric_col} over time", template="plotly_dark"),
                            use_container_width=True)
        else:
            st.plotly_chart(px.histogram(filtered, x=metric_col, title=f"Distribution of {metric_col}",
                                         template="plotly_dark"), use_container_width=True)
    else:
        st.info("No numeric columns were detected. The extracted data is shown below; add or extract numeric values to build KPI and measure charts.")

    if len(categorical_cols) >= 2:
        st.markdown("### Data relationship")
        x = st.selectbox("X-axis category", categorical_cols, key="rel_x")
        y_options = [c for c in categorical_cols if c != x]
        y = st.selectbox("Color / segment", y_options, key="rel_y")
        counts = filtered.groupby([x, y]).size().reset_index(name="Records")
        st.plotly_chart(px.bar(counts, x=x, y="Records", color=y, barmode="stack",
                               title=f"Records by {x} and {y}", template="plotly_dark"),
                        use_container_width=True)

    st.markdown("### Detailed data")
    st.caption(f"Showing {min(len(filtered), 1000):,} of {len(filtered):,} filtered records.")
    st.dataframe(filtered.head(1000), use_container_width=True, hide_index=True)

st.markdown("---")
st.caption(f"Nitesh Analytics Studio · Generated {datetime.now().strftime('%d %b %Y, %I:%M %p')}")
