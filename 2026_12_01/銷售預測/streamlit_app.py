"""房價預測系統主入口：負責資料來源管理、頁面導覽與模型狀態初始化。"""

# pyright: reportImplicitRelativeImport=false
from __future__ import annotations

import pandas as pd
import streamlit as st

from ml_pipeline import (
    DEFAULT_DATA_PATH,
    TrainingResult,
    get_feature_columns,
    load_csv_file,
    train_and_evaluate,
)

st.set_page_config(
    page_title="房價預測系統",
    page_icon=":material/home:",
    layout="wide",
)


@st.cache_data
def load_default_dataset() -> tuple[pd.DataFrame, str]:
    """載入預設的 housePrice.csv 資料集。"""
    df = load_csv_file(DEFAULT_DATA_PATH)
    return df, DEFAULT_DATA_PATH.name


def _init_default_training() -> None:
    """首次載入時以預設參數訓練隨機森林模型與線性回歸基準。"""
    df = st.session_state["dataset_df"]
    features = get_feature_columns(df)
    result = train_and_evaluate(
        df=df,
        features=features,
        algorithm="隨機森林回歸",
        test_size=0.2,
        random_state=42,
        n_estimators=200,
    )
    st.session_state["training_result"] = result
    st.session_state["last_train_status"] = "訓練完成"
    st.session_state["model_history"] = [
        {
            "模型": result.algorithm,
            "R²": round(result.r2, 3),
            "RMSE": round(result.rmse, 2),
            "MAE": round(result.mae, 2),
        },
        {
            "模型": "線性回歸",
            "R²": round(result.baseline_r2, 3),
            "RMSE": round(result.baseline_rmse, 2),
            "MAE": round(result.baseline_mae, 2),
        },
    ]


if "dataset_df" not in st.session_state:
    default_df, default_name = load_default_dataset()
    st.session_state["dataset_df"] = default_df
    st.session_state["dataset_name"] = default_name

if "training_result" not in st.session_state:
    _init_default_training()

data_overview_page = st.Page(
    "app_pages/data_overview.py",
    title="資料總覽",
    icon=":material/table_chart:",
    help="檢視資料集筆數、欄位統計、缺失值與各特徵和房價的關聯性。",
)
model_training_page = st.Page(
    "app_pages/model_training.py",
    title="模型訓練與評估",
    icon=":material/bar_chart:",
    default=True,
    help="選擇演算法與超參數，訓練模型並比較評估指標與特徵重要性。",
)
prediction_page = st.Page(
    "app_pages/prediction.py",
    title="房價預測",
    icon=":material/schedule:",
    help="輸入房屋特徵進行單筆房價預測，或上傳 CSV 批次推論。",
)

with st.sidebar:
    st.markdown("### :material/home: 房價預測系統")
    st.caption("資料來源")
    with st.container(border=True):
        current_df = st.session_state["dataset_df"]
        current_name = st.session_state["dataset_name"]
        st.markdown(f"**{current_name}**")
        st.caption(f"{current_df.shape[0]} 列 × {current_df.shape[1]} 欄")

        uploaded_csv = st.file_uploader(
            "上傳 CSV 更換資料來源",
            type=["csv"],
            key="sidebar_csv_uploader",
            label_visibility="collapsed",
        )
        if uploaded_csv is not None:
            upload_token = f"{uploaded_csv.name}:{uploaded_csv.size}"
            if st.session_state.get("last_upload_token") != upload_token:
                try:
                    new_df = load_csv_file(uploaded_csv)
                    st.session_state["dataset_df"] = new_df
                    st.session_state["dataset_name"] = uploaded_csv.name
                    st.session_state["last_upload_token"] = upload_token
                    _init_default_training()
                    st.rerun()
                except Exception as exc:
                    st.error(f"讀取失敗：{exc}", title="資料格式錯誤")

        if current_name != DEFAULT_DATA_PATH.name:
            if st.button("恢復預設資料", width="stretch", key="reset_default_data"):
                default_df, default_name = load_default_dataset()
                st.session_state["dataset_df"] = default_df
                st.session_state["dataset_name"] = default_name
                st.session_state.pop("last_upload_token", None)
                _init_default_training()
                st.rerun()

page = st.navigation(
    {
        "頁面": [
            data_overview_page,
            model_training_page,
            prediction_page,
        ]
    },
    position="sidebar",
)

with st.sidebar:
    result: TrainingResult = st.session_state["training_result"]
    short_algo = result.algorithm.replace("回歸", "")
    st.divider()
    st.caption(
        f"目前模型：{short_algo}\n\n"
        f"訓練 {result.train_count} 筆 · 測試 {result.test_count} 筆"
    )

page.run()
