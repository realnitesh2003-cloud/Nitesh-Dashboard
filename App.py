import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Nitesh Dashboard", page_icon="📊", layout="wide")
st.title("📊 Excel to Dashboard")
st.write("अपनी Excel फ़ाइल अपलोड करो और डैशबोर्ड अपने आप बन जाएगा।")

uploaded_file = st.file_uploader("Excel या CSV फ़ाइल चुनो", type=["xlsx", "xls", "csv"])

if uploaded_file is not None:
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        sheets = pd.ExcelFile(uploaded_file).sheet_names
        sheet = st.sidebar.selectbox("Sheet चुनो", sheets)
        df = pd.read_excel(uploaded_file, sheet_name=sheet)

    num_cols = df.select_dtypes(include="number").columns.tolist()
    cat_cols = df.select_dtypes(exclude="number").columns.tolist()

    st.sidebar.header("Filters")
    for col in cat_cols[:3]:
        options = df[col].dropna().unique().tolist()
        if 1 < len(options) <= 50:
            chosen = st.sidebar.multiselect(col, options, default=options)
            df = df[df[col].isin(chosen)]

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Rows", f"{len(df):,}")
    c2.metric("Columns", len(df.columns))
    if num_cols:
        c3.metric(f"Total {num_cols[0]}", f"{df[num_cols[0]].sum():,.0f}")

    st.subheader("Data Preview")
    st.dataframe(df, use_container_width=True)

    if num_cols:
        st.subheader("Charts")
        left, right = st.columns(2)

        if cat_cols:
            x_col = left.selectbox("Category", cat_cols, key="x")
            y_col = left.selectbox("Value", num_cols, key="y")
            grouped = df.groupby(x_col)[y_col].sum().reset_index()
            left.plotly_chart(px.bar(grouped, x=x_col, y=y_col, title=f"{y_col} by {x_col}"), use_container_width=True)
            right.plotly_chart(px.pie(grouped, names=x_col, values=y_col, title=f"{y_col} share"), use_container_width=True)

        st.subheader("Trend")
        line_col = st.selectbox("Line chart के लिए column", num_cols, key="line")
        st.plotly_chart(px.line(df, y=line_col, title=f"{line_col} trend"), use_container_width=True)

        st.subheader("Summary Statistics")
        st.dataframe(df[num_cols].describe(), use_container_width=True)
else:
    st.info("ऊपर से फ़ाइल अपलोड करो।")
