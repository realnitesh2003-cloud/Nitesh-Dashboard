import io
import json
import re
import os
import textwrap
from datetime import datetime

import pandas as pd
import plotly.express as px
import streamlit as st

# =====================================================
# 01. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="MN Studio",
    page_icon="👑",
    layout="wide"
)

# =====================================================
# 02. PREMIUM BLACK & GOLD DESIGN
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

.stApp {
    background: #08090D;
    color: #F4F1E8;
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stSidebar"] {
    background: #111217;
    border-right: 1px solid #806326;
}

[data-testid="stHeader"] {
    background: rgba(8,9,13,.95);
}

.block-container {
    max-width: 1800px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

.brand {
    background: linear-gradient(135deg,#171717,#302617,#111111);
    border: 1px solid #C69A35;
    border-radius: 20px;
    padding: 25px;
    margin-bottom: 22px;
    box-shadow: 0 10px 35px #0008;
}

.brand h1 {
    color: #F8D77B;
    font-size: 38px;
    font-weight: 800;
    letter-spacing: 2px;
}

.brand p {
    color: #C5B895;
    font-size: 14px;
}

.section {
    color: #F4D27D;
    font-size: 21px;
    font-weight: 800;
    margin: 25px 0 12px;
}

.kpi {
    background: linear-gradient(145deg,#282318,#141414);
    border: 1px solid #806326;
    border-radius: 15px;
    padding: 18px;
    min-height: 105px;
}

.kpi-label {
    color: #D0B46E;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1px;
}

.kpi-value {
    color: #FFF8E8;
    font-size: 25px;
    font-weight: 800;
    margin-top: 10px;
}

.filter-subtitle {
    color: #B6AA91;
    font-size: 12px;
}

[data-testid="stMetric"] {
    background: #171717;
    border: 1px solid #705523;
    border-radius: 13px;
    padding: 14px;
}

[data-testid="stMetricLabel"] {
    color: #D0B46E;
}

[data-testid="stMetricValue"] {
    color: white;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    border: 1px solid #705523 !important;
    border-radius: 15px !important;
}

[data-testid="stMultiSelect"] label,
[data-testid="stSelectbox"] label,
[data-testid="stDateInput"] label {
    color: #E8D9B8 !important;
    font-weight: 600 !important;
}

[data-baseweb="tag"] {
    background: #795B20 !important;
    border: 1px solid #D6AA48 !important;
    border-radius: 6px !important;
}

[data-baseweb="tag"] span {
    color: white !important;
}

[data-baseweb="select"] {
    background: #171717 !important;
    border-radius: 9px !important;
}

.stButton button,
.stDownloadButton button {
    border-radius: 9px;
    font-weight: 700;
    border-color: #A77B22;
}

.stButton button[kind="primary"] {
    background: #B58A2B;
    color: #08090D;
}

hr {
    border-color: #55431E;
}


/* MN STUDIO — refined premium interface */
.stApp {
    background:
      radial-gradient(circle at 78% 4%, rgba(181,138,43,.13), transparent 28%),
      radial-gradient(circle at 10% 35%, rgba(94,72,34,.10), transparent 30%),
      #090A0E;
}
.block-container {
    max-width: 1640px;
    padding: 2rem 2.5rem 3.5rem;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #15161B 0%, #0D0E12 100%);
    border-right: 1px solid rgba(214,170,72,.28);
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] li {
    color: #BEB7A8;
}
[data-testid="stHeader"] { background: rgba(9,10,14,.82); }
[data-testid="stFileUploader"] {
    background: linear-gradient(145deg, rgba(33,30,24,.92), rgba(18,19,23,.96));
    border: 1px dashed rgba(214,170,72,.68);
    border-radius: 18px;
    padding: 18px;
}
[data-testid="stFileUploader"] section {
    background: transparent;
    border: 0;
}
[data-testid="stFileUploader"] small { color: #BDB5A5 !important; }
.stButton button, .stDownloadButton button {
    min-height: 42px;
    border-radius: 11px;
    border: 1px solid rgba(214,170,72,.58);
    background: linear-gradient(135deg, #D9B65F, #A77B22);
    color: #111111;
    font-weight: 800;
    transition: all .18s ease;
}
.stButton button:hover, .stDownloadButton button:hover {
    border-color: #F4D88F;
    color: #08090D;
    box-shadow: 0 7px 22px rgba(181,138,43,.18);
    transform: translateY(-1px);
}
[data-testid="stMetric"], [data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(145deg, rgba(37,32,23,.82), rgba(19,20,24,.96));
    border: 1px solid rgba(190,147,55,.36) !important;
    border-radius: 16px !important;
    box-shadow: 0 12px 30px rgba(0,0,0,.16);
}
[data-testid="stMetric"] { padding: 17px 18px; }
[data-testid="stMetricLabel"] { color: #D8BD7D !important; }
[data-testid="stMetricValue"] { color: #FFF9EB !important; }
[data-testid="stDataFrame"], [data-testid="stDataEditor"] {
    border: 1px solid rgba(190,147,55,.28);
    border-radius: 14px;
    overflow: hidden;
}
[data-baseweb="input"], [data-baseweb="select"] > div,
[data-testid="stDateInput"] input {
    background: #17181D !important;
    border-color: rgba(190,147,55,.34) !important;
    border-radius: 10px !important;
}
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3,
[data-testid="stMarkdownContainer"] h4 { color: #F4D88F; }
hr { border-color: rgba(190,147,55,.28) !important; }
.brand-hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(118deg, #211D15 0%, #17171A 52%, #101115 100%);
    border: 1px solid rgba(218,177,83,.72);
    border-radius: 24px;
    padding: 30px 34px;
    margin: 4px 0 28px;
    box-shadow: 0 18px 55px rgba(0,0,0,.34), inset 0 1px 0 rgba(255,255,255,.04);
}
.brand-hero:after {
    content: "MN";
    position: absolute;
    right: 28px;
    top: -28px;
    font-size: 150px;
    line-height: 1;
    font-weight: 900;
    letter-spacing: -12px;
    color: rgba(225,188,103,.055);
    pointer-events: none;
}
.brand-eyebrow {
    color: #E5BD64;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 4px;
    margin-bottom: 12px;
}
.brand-title {
    color: #FFF7E6;
    font-size: clamp(32px, 4vw, 48px);
    line-height: 1.08;
    font-weight: 850;
    letter-spacing: 1px;
    margin: 0;
}
.brand-subtitle {
    color: #C7BDA8;
    font-size: 14px;
    letter-spacing: 1.2px;
    margin-top: 12px;
}
.brand-chip {
    display: inline-block;
    margin-top: 20px;
    padding: 7px 12px;
    border: 1px solid rgba(218,177,83,.42);
    border-radius: 999px;
    color: #E8CC8C;
    background: rgba(218,177,83,.08);
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.5px;
}
.module-label {
    color: #D9B96F;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.6px;
    margin: 18px 0 7px;
}
.sidebar-brand {
    padding: 14px 12px 20px;
    border-bottom: 1px solid rgba(218,177,83,.25);
    margin-bottom: 18px;
}
.sidebar-brand-name {
    color: #F5D88F;
    font-size: 21px;
    font-weight: 850;
    letter-spacing: 1.2px;
}
.sidebar-brand-sub {
    color: #938A79;
    font-size: 9px;
    letter-spacing: 2px;
    margin-top: 5px;
}
.welcome-panel {
    background: linear-gradient(110deg, rgba(30,35,47,.92), rgba(19,24,34,.92));
    border: 1px solid rgba(123,153,207,.25);
    border-radius: 14px;
    padding: 15px 18px;
    color: #D9E4F8;
    margin: 8px 0 18px;
}
.kpi {
    min-height: 118px;
    padding: 20px;
    background: linear-gradient(145deg, rgba(42,35,23,.94), rgba(19,20,24,.98));
    border: 1px solid rgba(205,163,75,.46);
    border-radius: 17px;
    box-shadow: 0 12px 28px rgba(0,0,0,.20);
}
.kpi-value { font-size: 27px; }
.section {
    margin-top: 32px;
    padding-bottom: 9px;
    border-bottom: 1px solid rgba(190,147,55,.22);
}
@media (max-width: 900px) {
    .block-container { padding: 1rem 1rem 2.5rem; }
    .brand-hero { padding: 24px 22px; }
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 03. FILE READER
# =====================================================

def read_file(file):

    name = file.name.lower()
    raw = file.getvalue()

    if name.endswith((".xlsx", ".xls")):
        return pd.read_excel(io.BytesIO(raw))

    if name.endswith(".csv"):

        try:
            return pd.read_csv(io.BytesIO(raw))

        except UnicodeDecodeError:
            return pd.read_csv(
                io.BytesIO(raw),
                encoding="latin-1"
            )

    if name.endswith(".json"):

        data = json.loads(
            raw.decode("utf-8-sig")
        )

        if isinstance(data, list):
            return pd.json_normalize(data)

        if isinstance(data, dict):

            for value in data.values():

                if isinstance(value, list):
                    return pd.json_normalize(value)

            return pd.json_normalize(data)

    if name.endswith(".txt"):

        text = raw.decode(
            "utf-8",
            errors="replace"
        )

        try:

            return pd.read_csv(
                io.StringIO(text),
                sep=None,
                engine="python"
            )

        except Exception:

            return pd.DataFrame({
                "Extracted Text": [
                    x for x in text.splitlines()
                    if x.strip()
                ]
            })

    if name.endswith(".pdf"):

        import pdfplumber

        with pdfplumber.open(
            io.BytesIO(raw)
        ) as pdf:

            tables = []

            for page in pdf.pages:
                tables.extend(
                    page.extract_tables() or []
                )

            if tables:

                table = max(tables, key=len)

                if len(table) > 1:

                    return pd.DataFrame(
                        table[1:],
                        columns=table[0]
                    )

            text = "\n".join(
                page.extract_text() or ""
                for page in pdf.pages
            )

        return pd.DataFrame({
            "Extracted Text": [
                x for x in text.splitlines()
                if x.strip()
            ]
        })

    if name.endswith((
        ".png", ".jpg", ".jpeg", ".tiff", ".bmp"
    )):

        from PIL import Image
        import pytesseract

        image = Image.open(io.BytesIO(raw))

        text = pytesseract.image_to_string(image)

        return pd.DataFrame({
            "Extracted Text": [
                x for x in text.splitlines()
                if x.strip()
            ]
        })

    raise ValueError("Unsupported file format")


# =====================================================
# 04. DATA CLEANING
# =====================================================

def clean_data(data):

    df = data.copy()

    df.columns = [
        re.sub(
            r"\s+",
            "_",
            str(c).strip()
        ).strip("_") or f"Column_{i+1}"

        for i, c in enumerate(df.columns)
    ]

    df = df.dropna(how="all")
    df = df.drop_duplicates()

    for col in df.select_dtypes(include="object").columns:

        df[col] = df[col].map(
            lambda x: x.strip()
            if isinstance(x, str)
            else x
        )

        df[col] = df[col].replace("", pd.NA)

    for col in df.columns:

        if df[col].dtype == "object":

            values = df[col].dropna()

            if len(values):

                normalized = df[col].astype("string").str.replace(
                    ",", "", regex=False
                )

                converted = pd.to_numeric(
                    normalized,
                    errors="coerce"
                )

                if converted.notna().mean() >= 0.85:
                    df[col] = converted

    return df


# =====================================================
# 05. EXCEL EXPORT
# =====================================================

def excel_export(df):

    buffer = io.BytesIO()

    with pd.ExcelWriter(
        buffer,
        engine="openpyxl"
    ) as writer:

        df.to_excel(
            writer,
            index=False,
            sheet_name="MN Studio"
        )

    return buffer.getvalue()


# =====================================================
# 06. MN STUDIO PREMIUM BRAND HEADER
# =====================================================

logo_path = "mn_logo.png"
logo_html = ""
if os.path.exists(logo_path):
    st.image(logo_path, width=76)

st.markdown(
    textwrap.dedent("""
    <div class="brand-hero">
        <div class="brand-eyebrow">PREMIUM DATA INTELLIGENCE</div>
        <div class="brand-title">👑 MN STUDIO</div>
        <div class="brand-subtitle">DATA ANALYTICS  /  BUSINESS INTELLIGENCE</div>
        <div class="brand-chip">PREMIUM WORKSPACE&nbsp;&nbsp; • &nbsp;&nbsp;INSIGHT. ANALYZE. GROW.</div>
    </div>
    """),
    unsafe_allow_html=True
)


# =====================================================
# 07. SIDEBAR NAVIGATION
# =====================================================

with st.sidebar:
    st.markdown(
        textwrap.dedent("""
        <div class="sidebar-brand">
            <div class="sidebar-brand-name">👑 MN STUDIO</div>
            <div class="sidebar-brand-sub">PREMIUM DATA WORKSPACE</div>
        </div>
        <div class="module-label">WORKSPACE MODULES</div>
        """),
        unsafe_allow_html=True
    )
    st.markdown("🟡 **01** &nbsp; Data Upload", unsafe_allow_html=True)
    st.markdown("▰ **02** &nbsp; Edit Data", unsafe_allow_html=True)
    st.markdown("▰ **03** &nbsp; Dynamic Filters", unsafe_allow_html=True)
    st.markdown("▰ **04** &nbsp; Analytics & Trends", unsafe_allow_html=True)
    st.markdown("▰ **05** &nbsp; Export Reports", unsafe_allow_html=True)
    st.divider()
    st.caption("MN STUDIO  ·  PREMIUM EDITION")


# =====================================================
# 08. DATA UPLOAD
# =====================================================

uploaded = st.file_uploader(
    "📂  IMPORT YOUR DATA",

    type=[
        "xlsx", "xls", "csv", "json", "txt",
        "pdf", "jpg", "jpeg", "png", "tiff", "bmp"
    ]
)

if uploaded is None:

    st.markdown(
        '<div class="welcome-panel">✦ &nbsp; Welcome to MN Studio. Upload a file to unlock your data workspace, live filters and business insights.</div>',
        unsafe_allow_html=True
    )

    a, b, c = st.columns(3)

    for col, label, value in [

        (a, "01 · IMPORT", "Multiple File Formats"),

        (b, "02 · EDIT", "Editable Data Table"),

        (c, "03 · ANALYZE", "Dynamic Analytics")

    ]:

        col.markdown(f"""
        <div class="kpi">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
        </div>
        """, unsafe_allow_html=True)

    st.stop()


# =====================================================
# 09. PROCESS FILE
# =====================================================

try:

    original_df = read_file(uploaded)

    df = clean_data(original_df)

    if df.empty:

        st.error("No usable data found.")

        st.stop()

except Exception as error:

    st.error(f"File processing error: {error}")

    st.stop()


# =====================================================
# 10. EDITABLE DATA
# =====================================================

st.markdown(
    '<div class="section">01 / EDIT YOUR DATA</div>',
    unsafe_allow_html=True
)

st.caption(
    "Edit cells directly. Changes update the dashboard and exports."
)

edited_df = st.data_editor(
    df,
    num_rows="dynamic",
    use_container_width=True,
    hide_index=True,
    key="mn_editable_data"
)

df = edited_df.copy()


# =====================================================
# 11. DETECT DATA TYPES
# =====================================================

numeric_cols = df.select_dtypes(
    include="number"
).columns.tolist()

date_cols = []

for col in df.columns:

    if col not in numeric_cols and df[col].notna().any():

        parsed = pd.to_datetime(
            df[col],
            errors="coerce"
        )

        if parsed.notna().mean() >= 0.75:

            df[col] = parsed

            date_cols.append(col)

categorical_cols = [
    c for c in df.columns
    if c not in numeric_cols and c not in date_cols
]


# =====================================================
# 12. PREMIUM DYNAMIC FILTER SYSTEM
# =====================================================

st.markdown(
    '<div class="section">02 / DYNAMIC FILTER SYSTEM</div>',
    unsafe_allow_html=True
)

st.markdown("""
<div class="filter-subtitle">
    SMART SEARCH · MULTI SELECT · LIVE FILTERING ·
    INTERACTIVE ANALYTICS
</div>
""", unsafe_allow_html=True)

filter_cols = [
    c for c in categorical_cols
    if 1 < df[c].nunique(dropna=True) <= 500
]

filter_keys = [
    f"mn_filter_{c}" for c in filter_cols
]

filter_keys += [
    "mn_date_field"
]

# Clear all filters

left, right = st.columns([4, 1])

with left:
    st.caption("CUSTOMIZE YOUR DATA VIEW")

with right:

    if st.button(
        "↺ CLEAR ALL",
        use_container_width=True
    ):

        for key in list(st.session_state.keys()):

            if key.startswith("mn_filter_") or key.startswith("mn_date_range_"):
                st.session_state.pop(key, None)

        st.session_state.pop("mn_date_field", None)

        st.rerun()


filtered = df.copy()

with st.container(border=True):

    st.markdown("#### ◈ SMART FILTER CONTROLS")

    st.caption(
        "Search values, select multiple options and explore your data."
    )

    # Cascading categorical filters

    for start in range(0, len(filter_cols), 3):

        group = filter_cols[start:start+3]

        columns = st.columns(3)

        for index, column in enumerate(group):

            options = sorted(
                filtered[column]
                .dropna()
                .astype(str)
                .unique()
                .tolist(),
                key=str.casefold
            )

            key = f"mn_filter_{column}"

            previous = st.session_state.get(key, [])

            valid = [
                value for value in previous
                if value in options
            ]

            if previous != valid:
                st.session_state[key] = valid

            with columns[index]:

                selected = st.multiselect(
                    column.replace("_", " ").title(),
                    options=options,
                    key=key,
                    placeholder="Search and select..."
                )

            if selected:

                filtered = filtered[
                    filtered[column].astype(str).isin(selected)
                ]

    # DATE FILTER

    if date_cols:

        st.divider()

        st.markdown("#### ◷ DATE RANGE FILTER")

        date_left, date_right = st.columns([1, 2])

        with date_left:

            date_field = st.selectbox(
                "Select Date Column",
                date_cols,
                key="mn_date_field"
            )

        with date_right:

            dates = filtered[date_field].dropna()

            if not dates.empty:

                min_date = dates.min().date()
                max_date = dates.max().date()

                date_key = f"mn_date_range_{date_field}"

                old_range = st.session_state.get(date_key)

                if (
                    not isinstance(old_range, (tuple, list))
                    or len(old_range) != 2
                    or old_range[0] < min_date
                    or old_range[1] > max_date
                    or old_range[0] > old_range[1]
                ):

                    st.session_state[date_key] = (
                        min_date,
                        max_date
                    )

                date_range = st.date_input(
                    "Select Date Range",
                    key=date_key
                )

                if (
                    isinstance(date_range, (tuple, list))
                    and len(date_range) == 2
                ):

                    start_date, end_date = date_range

                    filtered = filtered[
                        filtered[date_field].dt.date.between(
                            start_date,
                            end_date
                        )
                    ]


# =====================================================
# 13. ACTIVE FILTER STATUS
# =====================================================

active_count = sum(
    bool(st.session_state.get(f"mn_filter_{c}", []))
    for c in filter_cols
)

if date_cols:

    current_field = st.session_state.get("mn_date_field")

    if current_field:

        date_key = f"mn_date_range_{current_field}"

        current_range = st.session_state.get(date_key)

        if current_range:

            all_dates = df[current_field].dropna()

            if not all_dates.empty:

                if (
                    current_range[0] != all_dates.min().date()
                    or current_range[1] != all_dates.max().date()
                ):

                    active_count += 1

status1, status2 = st.columns(2)

status1.markdown(
    f"**⚡ {active_count} ACTIVE FILTERS**"
)

status2.markdown(
    f"**SHOWING {len(filtered):,} / {len(df):,} RECORDS**"
)


# =====================================================
# 14. KPI DASHBOARD
# =====================================================

st.markdown(
    '<div class="section">03 / LIVE BUSINESS OVERVIEW</div>',
    unsafe_allow_html=True
)

quality = 100 * (
    1 - df.isna().sum().sum() / max(1, df.size)
)

kpi_values = [

    ("FILTERED RECORDS", f"{len(filtered):,}"),

    ("TOTAL FIELDS", f"{len(df.columns):,}"),

    ("NUMERIC FIELDS", f"{len(numeric_cols):,}"),

    ("CATEGORIES", f"{len(categorical_cols):,}"),

    ("DATA QUALITY", f"{quality:.1f}%")

]

cols = st.columns(5)

for col, (label, value) in zip(cols, kpi_values):

    col.markdown(f"""
    <div class="kpi">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)


# =====================================================
# 15. INTERACTIVE ANALYTICS
# =====================================================

st.markdown(
    '<div class="section">04 / INTERACTIVE ANALYTICS</div>',
    unsafe_allow_html=True
)

if filtered.empty:

    st.warning(
        "No data matches your selected filters. Change your selection."
    )

else:

    if numeric_cols:

        metric = st.selectbox(
            "Select Primary Metric",
            numeric_cols
        )

        total = filtered[metric].sum()

        average = filtered[metric].mean()

        m1, m2, m3 = st.columns(3)

        m1.metric(
            "TOTAL " + metric,
            f"{total:,.2f}"
        )

        m2.metric(
            "AVERAGE " + metric,
            f"{average:,.2f}"
        )

        m3.metric(
            "FILTERED RECORDS",
            f"{len(filtered):,}"
        )

        if categorical_cols:

            category = st.selectbox(
                "Select Chart Category",
                categorical_cols
            )

            grouped = (
                filtered.groupby(
                    category,
                    dropna=False
                )[metric]
                .sum()
                .reset_index()
                .sort_values(
                    metric,
                    ascending=False
                )
                .head(30)
            )

            c1, c2 = st.columns(2)

            with c1:

                fig = px.bar(
                    grouped,
                    x=category,
                    y=metric,
                    title=f"{metric} by {category}",
                    template="plotly_dark",
                    color_discrete_sequence=["#D5A83E"]
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            with c2:

                fig = px.pie(
                    grouped,
                    names=category,
                    values=metric,
                    title=f"{metric} Share",
                    hole=0.48,
                    template="plotly_dark",
                    color_discrete_sequence=[
                        "#D5A83E",
                        "#E8C66A",
                        "#A77B22",
                        "#8A8F98",
                        "#B9A16A"
                    ]
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

        # MONTHLY TREND

        if date_cols:

            st.markdown("### 📈 Dynamic Data Trend")

            trend_date = st.selectbox(
                "Select Trend Date",
                date_cols,
                key="mn_trend_date"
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
                    template="plotly_dark",
                    color_discrete_sequence=["#E6B94F"]
                )

                fig.update_traces(
                    line_width=3,
                    marker_size=8
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

    else:

        st.info(
            "No numeric columns found for metric charts."
        )

    # CATEGORY RELATIONSHIP

    if len(categorical_cols) >= 2:

        st.markdown("### Category Relationship")

        x = st.selectbox(
            "Select X Axis",
            categorical_cols,
            key="mn_rel_x"
        )

        y_options = [
            c for c in categorical_cols
            if c != x
        ]

        y = st.selectbox(
            "Select Segment",
            y_options,
            key="mn_rel_y"
        )

        counts = (
            filtered.groupby(
                [x, y],
                dropna=False
            )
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

        st.plotly_chart(
            fig,
            use_container_width=True
        )


# =====================================================
# 16. DOWNLOAD REPORTS
# =====================================================

st.markdown(
    '<div class="section">05 / DOWNLOAD YOUR REPORT</div>',
    unsafe_allow_html=True
)

st.caption(
    "Download your edited and currently filtered data."
)

d1, d2 = st.columns(2)

with d1:

    st.download_button(
        "⬇ DOWNLOAD FILTERED CSV",

        data=filtered.to_csv(
            index=False
        ).encode("utf-8-sig"),

        file_name="MN_Studio_Filtered_Data.csv",

        mime="text/csv",

        use_container_width=True,

        disabled=filtered.empty
    )

with d2:

    st.download_button(
        "⬇ DOWNLOAD FILTERED EXCEL",

        data=excel_export(filtered),

        file_name="MN_Studio_Filtered_Data.xlsx",

        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",

        use_container_width=True,

        disabled=filtered.empty
    )


# =====================================================
# 17. FINAL DATA TABLE
# =====================================================

st.markdown(
    '<div class="section">06 / FINAL DATA TABLE</div>',
    unsafe_allow_html=True
)

st.dataframe(
    filtered,
    use_container_width=True,
    hide_index=True
)

# =====================================================
# 18. FOOTER
# =====================================================

st.divider()

st.markdown("""
<div style="
    text-align:center;
    color:#C6A75B;
    padding:15px;
    font-size:12px;
    letter-spacing:1px;
">
    👑 MN STUDIO · PREMIUM BUSINESS INTELLIGENCE
</div>
""", unsafe_allow_html=True)

st.caption(
    "MN Studio · " +
    datetime.now().strftime("%d %b %Y · %I:%M %p")
)