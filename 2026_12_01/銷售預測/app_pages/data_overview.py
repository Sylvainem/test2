"""資料總覽頁面：顯示資料集摘要、原始資料表、敘述統計與特徵關聯圖。"""

# pyright: reportImplicitRelativeImport=false
from __future__ import annotations

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

from ml_pipeline import TARGET_COLUMN, get_feature_columns

df: pd.DataFrame = st.session_state["dataset_df"]
features = get_feature_columns(df)
missing_total = int(df.isna().sum().sum())

st.title("資料總覽")
st.caption("探索資料集結構、數值分佈與各特徵對房價的相關性。")

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("資料總筆數", f"{len(df):,}", border=True)
with col2:
    st.metric("數值特徵數", f"{len(features)}", border=True)
with col3:
    st.metric("目標欄位平均", f"{df[TARGET_COLUMN].mean():.2f}", border=True)
with col4:
    st.metric("缺失值數量", f"{missing_total}", border=True)

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    with st.container(border=True):
        st.subheader("房價分佈直方圖")
        st.caption(f"範圍：{df[TARGET_COLUMN].min():.1f} ～ {df[TARGET_COLUMN].max():.1f}")
        hist_chart = (
            alt.Chart(df)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X(f"{TARGET_COLUMN}:Q", bin=alt.Bin(maxbins=24), title="房價"),
                y=alt.Y("count()", title="筆數"),
                tooltip=[
                    alt.Tooltip(f"{TARGET_COLUMN}:Q", bin=alt.Bin(maxbins=24), title="房價區間"),
                    alt.Tooltip("count()", title="筆數"),
                ],
            )
            .properties(height=300)
        )
        st.altair_chart(hist_chart, width="stretch", alt="房價分佈直方圖")

with chart_col2:
    with st.container(border=True):
        st.subheader("特徵與房價散佈圖")
        selected_feature = st.selectbox(
            "選擇觀察特徵",
            options=features,
            index=features.index("房間數") if "房間數" in features else 0,
            key="overview_scatter_feature",
        )
        feat_series = pd.Series(df[selected_feature], dtype=float)
        target_series = pd.Series(df[TARGET_COLUMN], dtype=float)
        corr_value = float(np.corrcoef(feat_series.to_numpy(), target_series.to_numpy())[0, 1])
        st.caption(f"皮爾森相關係數 r = {corr_value:.3f}")
        scatter_chart = (
            alt.Chart(df)
            .mark_circle(size=55, opacity=0.7)
            .encode(
                x=alt.X(f"{selected_feature}:Q", title=selected_feature),
                y=alt.Y(f"{TARGET_COLUMN}:Q", title="房價"),
                tooltip=[
                    alt.Tooltip(f"{selected_feature}:Q", title=selected_feature, format=".2f"),
                    alt.Tooltip(f"{TARGET_COLUMN}:Q", title="房價", format=".2f"),
                ],
            )
            .properties(height=250)
        )
        st.altair_chart(scatter_chart, width="stretch", alt=f"{selected_feature}與房價散佈圖")

with st.container(border=True):
    st.subheader("原始資料預覽")
    st.dataframe(df, width="stretch", height=280, alt="房價資料集原始資料表")

with st.container(border=True):
    st.subheader("敘述統計摘要")
    stats_df = df.describe().T[["count", "mean", "std", "min", "50%", "max"]].round(3)
    stats_df.columns = ["筆數", "平均值", "標準差", "最小值", "中位數", "最大值"]
    st.dataframe(stats_df, width="stretch", alt="數值欄位敘述統計表")
