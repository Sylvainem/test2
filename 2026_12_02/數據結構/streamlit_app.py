from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

DATA_PATH = Path(__file__).parent / "房產資料集.csv"
LABEL_COL = "房屋總價_萬元"
NUMERIC_FEATURES = ["建築坪數", "屋齡_年", "捷運距離_公尺"]
CATEGORICAL_FEATURES = ["行政區域"]
ALL_FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES

FEATURE_LABELS: dict[str, str] = {
    "建築坪數": "建築坪數 (坪)",
    "屋齡_年": "屋齡 (年)",
    "捷運距離_公尺": "捷運距離 (公尺)",
    "行政區域": "行政區域",
    "房屋總價_萬元": "房屋總價 (萬元)",
}


@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    """載入房產學習資料集。"""
    return pd.read_csv(path)


def compute_pearson_r(df: pd.DataFrame, feature: str, label: str = LABEL_COL) -> float | None:
    """計算指定數值特徵與標籤之間的皮爾森相關係數。"""
    if len(df) < 2:
        return None
    s_feat: pd.Series = pd.Series(df[feature])
    s_label: pd.Series = pd.Series(df[label])
    if s_feat.nunique() <= 1 or s_label.nunique() <= 1:
        return None
    val = float(s_feat.corr(s_label))
    return val if pd.notna(val) else None


def build_numeric_feature_chart(
    df: pd.DataFrame,
    feature: str,
    show_regression: bool = True,
    height: int = 340,
) -> alt.Chart | alt.LayerChart | alt.FacetChart:
    """建立數值特徵與標籤（房屋總價）的散佈圖，可選擇疊加線性迴歸趨勢線。"""
    points = (
        alt.Chart(df)
        .mark_circle(size=120, opacity=0.88)
        .encode(
            x=alt.X(f"{feature}:Q", title=FEATURE_LABELS[feature], scale=alt.Scale(zero=False)),
            y=alt.Y(f"{LABEL_COL}:Q", title=FEATURE_LABELS[LABEL_COL], scale=alt.Scale(zero=False)),
            color=alt.Color("行政區域:N", title="行政區域"),
            tooltip=[
                alt.Tooltip("行政區域:N", title="行政區域"),
                alt.Tooltip("建築坪數:Q", title="建築坪數 (坪)", format=".1f"),
                alt.Tooltip("屋齡_年:Q", title="屋齡 (年)", format="d"),
                alt.Tooltip("捷運距離_公尺:Q", title="捷運距離 (公尺)", format=",d"),
                alt.Tooltip(f"{LABEL_COL}:Q", title="房屋總價 (萬元)", format=",d"),
            ],
        )
    )

    if show_regression and len(df) >= 2 and pd.Series(df[feature]).nunique() > 1:
        trend = (
            alt.Chart(df)
            .transform_regression(feature, LABEL_COL)
            .mark_line(strokeDash=[6, 4], strokeWidth=2, opacity=0.75)
            .encode(
                x=alt.X(f"{feature}:Q"),
                y=alt.Y(f"{LABEL_COL}:Q"),
            )
        )
        return (points + trend).properties(height=height)

    return points.properties(height=height)


def build_categorical_feature_chart(
    df: pd.DataFrame, feature: str, height: int = 340
) -> alt.LayerChart | alt.FacetChart:
    """建立類別特徵（行政區域）與標籤（房屋總價）的平均值長條圖與樣本分佈點圖。"""
    bars = (
        alt.Chart(df)
        .mark_bar(opacity=0.35, cornerRadiusTopLeft=6, cornerRadiusTopRight=6, size=48)
        .encode(
            x=alt.X(f"{feature}:N", title=FEATURE_LABELS[feature], sort="-y"),
            y=alt.Y(f"mean({LABEL_COL}):Q", title=f"平均{FEATURE_LABELS[LABEL_COL]}"),
            color=alt.Color(f"{feature}:N", title=FEATURE_LABELS[feature], legend=None),
            tooltip=[
                alt.Tooltip(f"{feature}:N", title="行政區域"),
                alt.Tooltip(f"mean({LABEL_COL}):Q", title="平均總價 (萬元)", format=",.1f"),
                alt.Tooltip(f"count({LABEL_COL}):Q", title="樣本數"),
            ],
        )
    )

    points = (
        alt.Chart(df)
        .mark_circle(size=120, opacity=0.95)
        .encode(
            x=alt.X(f"{feature}:N", sort="-y"),
            y=alt.Y(f"{LABEL_COL}:Q"),
            color=alt.Color(f"{feature}:N", legend=None),
            tooltip=[
                alt.Tooltip("行政區域:N", title="行政區域"),
                alt.Tooltip("建築坪數:Q", title="建築坪數 (坪)", format=".1f"),
                alt.Tooltip("屋齡_年:Q", title="屋齡 (年)", format="d"),
                alt.Tooltip("捷運距離_公尺:Q", title="捷運距離 (公尺)", format=",d"),
                alt.Tooltip(f"{LABEL_COL}:Q", title="房屋總價 (萬元)", format=",d"),
            ],
        )
    )

    return (bars + points).properties(height=height)


def build_correlation_chart(df: pd.DataFrame) -> alt.Chart:
    """建立各數值特徵與標籤的皮爾森相關係數長條圖。"""
    corr_values: list[dict[str, str | float]] = []
    for col in NUMERIC_FEATURES:
        r = compute_pearson_r(df, col)
        if r is not None:
            corr_values.append(
                {
                    "特徵": FEATURE_LABELS[col],
                    "相關係數": r,
                    "方向": "正相關" if r >= 0 else "負相關",
                }
            )
    corr_df = pd.DataFrame(corr_values)

    return (
        alt.Chart(corr_df)
        .mark_bar(cornerRadius=4, size=28)
        .encode(
            x=alt.X("相關係數:Q", title="皮爾森相關係數 (r)", scale=alt.Scale(domain=[-1, 1])),
            y=alt.Y("特徵:N", title=None, sort="-x"),
            color=alt.Color(
                "方向:N",
                title="相關方向",
                scale=alt.Scale(domain=["正相關", "負相關"], range=["#2e7d32", "#c62828"]),
            ),
            tooltip=[
                alt.Tooltip("特徵:N", title="特徵"),
                alt.Tooltip("相關係數:Q", title="相關係數 (r)", format=".3f"),
                alt.Tooltip("方向:N", title="方向"),
            ],
        )
        .properties(height=200)
    )


st.set_page_config(
    page_title="房產資料集：Label 與 Features 比較",
    page_icon=":material/analytics:",
    layout="wide",
)

df_raw = load_data(DATA_PATH)
all_districts = sorted(df_raw["行政區域"].unique().tolist())

st.title(":material/analytics: 房產資料集：Label 與 Features 比較")
st.caption(
    f"資料來源：`房產資料集.csv` ｜ 標籤 (Label, y)：`{LABEL_COL}` ｜ 特徵 (Features, X)：`{', '.join(ALL_FEATURES)}`"
)

with st.sidebar:
    st.header(":material/tune: 資料篩選與圖表設定")
    selected_districts = st.pills(
        "行政區域",
        options=all_districts,
        default=all_districts,
        selection_mode="multi",
        key="district_filter",
    )
    show_regression = st.toggle(
        "顯示線性迴歸趨勢線",
        value=True,
        key="show_regression",
        help="在數值特徵散佈圖上疊加線性迴歸趨勢線，方便觀察正/負相關方向。",
    )

    st.divider()
    st.markdown("**資料結構說明**")
    st.caption(
        "- **Features (X)**：用來預測的輸入欄位（建築坪數、屋齡、行政區域、捷運距離）。\n"
        "- **Label (y)**：模型要預測的目標欄位（房屋總價）。"
    )

if not selected_districts:
    st.warning("請至少選擇一個行政區域以顯示圖表。", title="尚未選擇行政區域")
    st.stop()

df_filtered = pd.DataFrame(df_raw[df_raw["行政區域"].isin(selected_districts)].copy())

with st.container(horizontal=True):
    st.metric("樣本數 (筆)", f"{len(df_filtered)}", border=True)
    st.metric("平均房屋總價", f"{df_filtered[LABEL_COL].mean():,.0f} 萬元", border=True)
    st.metric("最高 / 最低總價", f"{df_filtered[LABEL_COL].max():,} / {df_filtered[LABEL_COL].min():,} 萬元", border=True)
    st.metric("平均建築坪數", f"{df_filtered['建築坪數'].mean():.1f} 坪", border=True)

with st.container(border=True):
    st.subheader(":material/search: 單一 Feature 與 Label 深入比較")
    selected_feature = st.segmented_control(
        "選擇要比較的特徵 (Feature)",
        options=ALL_FEATURES,
        default="建築坪數",
        format_func=lambda col: FEATURE_LABELS[col],
        key="focus_feature",
    )
    focus_col = selected_feature or "建築坪數"

    if focus_col in NUMERIC_FEATURES:
        corr_val = compute_pearson_r(df_filtered, focus_col)
        corr_text = f"{corr_val:.3f}" if corr_val is not None else "無法計算"
        st.caption(f"目前比較：**{FEATURE_LABELS[focus_col]}** vs **{FEATURE_LABELS[LABEL_COL]}**（皮爾森相關係數 $r$ = `{corr_text}`）")
        chart = build_numeric_feature_chart(
            df_filtered,
            focus_col,
            show_regression=show_regression,
            height=380,
        )
        st.altair_chart(chart, alt=f"{focus_col}與{LABEL_COL}關係散佈圖")
    else:
        st.caption(f"目前比較：**{FEATURE_LABELS[focus_col]}** 各類別的 **{FEATURE_LABELS[LABEL_COL]}** 平均值與樣本分佈")
        chart = build_categorical_feature_chart(df_filtered, focus_col, height=380)
        st.altair_chart(chart, alt=f"{focus_col}與{LABEL_COL}長條與分佈圖")

with st.container(border=True):
    st.subheader(":material/grid_view: 全部數值 Features 與 Label 並排比較")
    cols = st.columns(len(NUMERIC_FEATURES))
    for col_container, feature in zip(cols, NUMERIC_FEATURES):
        with col_container:
            corr_val = compute_pearson_r(df_filtered, feature)
            corr_text = f"{corr_val:.2f}" if corr_val is not None else "N/A"
            st.markdown(f"**{FEATURE_LABELS[feature]}** (`r = {corr_text}`)")
            mini_chart = build_numeric_feature_chart(
                df_filtered,
                feature,
                show_regression=show_regression,
                height=260,
            )
            st.altair_chart(mini_chart, alt=f"{feature}與{LABEL_COL}並排比較圖")

col_corr, col_data = st.columns([2, 3])

with col_corr:
    with st.container(border=True, height="stretch"):
        st.subheader(":material/bar_chart: 數值特徵相關性強度")
        st.caption("相關係數越接近 +1 或 -1，代表該特徵與房屋總價的線性關係越強。")
        if len(df_filtered) >= 2:
            st.altair_chart(build_correlation_chart(df_filtered), alt="數值特徵與房屋總價的相關係數長條圖")
        else:
            st.info("至少需要 2 筆資料才能計算相關係數。")

with col_data:
    with st.container(border=True, height="stretch"):
        st.subheader(":material/table_view: 特徵矩陣 (X) 與標籤 (y) 資料表")
        st.caption(f"篩選後形狀：`X = ({len(df_filtered)}, {len(ALL_FEATURES)})`、`y = ({len(df_filtered)},)`")
        st.dataframe(
            df_filtered,
            hide_index=True,
            column_config={
                "建築坪數": st.column_config.NumberColumn("建築坪數 (坪)", format="%.1f"),
                "屋齡_年": st.column_config.NumberColumn("屋齡 (年)", format="%d"),
                "捷運距離_公尺": st.column_config.NumberColumn("捷運距離 (公尺)", format="%d m"),
                "房屋總價_萬元": st.column_config.NumberColumn("房屋總價 (萬元)", format="%d 萬元"),
            },
            alt="篩選後的房產特徵與標籤資料表",
        )
