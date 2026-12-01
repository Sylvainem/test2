"""模型訓練與評估頁面：對齊草圖設計，提供訓練設定、指標對比、圖表與模型匯出。"""

# pyright: reportImplicitRelativeImport=false
from __future__ import annotations

from typing import Any

import altair as alt
import pandas as pd
import streamlit as st

from ml_pipeline import (
    ALGORITHM_OPTIONS,
    TrainingResult,
    get_feature_columns,
    serialize_model,
    train_and_evaluate,
)

df: pd.DataFrame = st.session_state["dataset_df"]
all_features = get_feature_columns(df)

st.title("模型訓練與評估")
st.caption("選擇演算法與參數，訓練後在測試集上評估表現。")

with st.container(border=True):
    st.subheader("訓練設定")

    row1_col1, row1_col2, row1_col3 = st.columns(3)
    with row1_col1:
        algorithm = st.selectbox(
            "演算法",
            options=ALGORITHM_OPTIONS,
            index=0,
            key="train_algorithm",
        )
    with row1_col2:
        test_ratio_pct = st.slider(
            "測試集比例 (%)",
            min_value=10,
            max_value=40,
            value=20,
            step=5,
            format="%d%%",
            key="train_test_ratio",
        )
    with row1_col3:
        if algorithm in {"隨機森林回歸", "梯度提升回歸"}:
            n_estimators = st.slider(
                "樹的數量",
                min_value=50,
                max_value=500,
                value=200,
                step=50,
                key="train_n_estimators",
            )
            alpha = 1.0
        elif algorithm == "Ridge 回歸":
            alpha = st.slider(
                "正則化強度 (alpha)",
                min_value=0.1,
                max_value=20.0,
                value=1.0,
                step=0.5,
                key="train_alpha",
            )
            n_estimators = 200
        else:
            st.caption("此演算法無額外樹數量參數")
            n_estimators = 200
            alpha = 1.0

    seed_col, _ = st.columns([1, 2])
    with seed_col:
        random_state = int(
            st.number_input(
                "隨機種子",
                min_value=0,
                max_value=9999,
                value=42,
                step=1,
                key="train_random_state",
            )
        )

    selected_features = st.multiselect(
        f"使用特徵 ({len(st.session_state.get('train_features', all_features))} / {len(all_features)})",
        options=all_features,
        default=all_features,
        key="train_features",
    )

    btn_col, status_col = st.columns([1, 4], vertical_alignment="center")
    with btn_col:
        train_clicked = st.button("開始訓練", type="primary", width="stretch", key="btn_start_train")

    if train_clicked:
        if not selected_features:
            st.error("請至少選擇一個特徵欄位後再開始訓練。", title="未選擇特徵")
        else:
            with st.spinner("正在訓練模型並評估測試集..."):
                new_result = train_and_evaluate(
                    df=df,
                    features=selected_features,
                    algorithm=algorithm,
                    test_size=test_ratio_pct / 100.0,
                    random_state=random_state,
                    n_estimators=n_estimators,
                    alpha=alpha,
                )
            st.session_state["training_result"] = new_result
            st.session_state["last_train_status"] = "訓練完成"

            history: list[dict[str, Any]] = st.session_state.get("model_history", [])
            updated_entry = {
                "模型": new_result.algorithm,
                "R²": round(new_result.r2, 3),
                "RMSE": round(new_result.rmse, 2),
                "MAE": round(new_result.mae, 2),
            }
            history = [row for row in history if row["模型"] != new_result.algorithm]
            history.insert(0, updated_entry)
            if new_result.algorithm != "線性回歸" and not any(r["模型"] == "線性回歸" for r in history):
                history.append(
                    {
                        "模型": "線性回歸",
                        "R²": round(new_result.baseline_r2, 3),
                        "RMSE": round(new_result.baseline_rmse, 2),
                        "MAE": round(new_result.baseline_mae, 2),
                    }
                )
            st.session_state["model_history"] = history
            st.rerun()

    with status_col:
        if st.session_state.get("last_train_status"):
            st.markdown(f":green[:material/check: {st.session_state['last_train_status']}]")

result: TrainingResult = st.session_state["training_result"]

r2_diff = result.r2 - result.baseline_r2
rmse_diff = result.rmse - result.baseline_rmse
mae_diff = result.mae - result.baseline_mae

kpi_col1, kpi_col2, kpi_col3 = st.columns(3)
with kpi_col1:
    r2_delta_text = (
        f"比線性回歸高 {r2_diff:.3f}" if r2_diff >= 0 else f"比線性回歸低 {abs(r2_diff):.3f}"
    )
    st.metric(
        "R² (決定係數)",
        f"{result.r2:.3f}",
        delta=None if result.algorithm == "線性回歸" else f"{r2_diff:+.3f}",
        delta_description="" if result.algorithm == "線性回歸" else r2_delta_text,
        border=True,
    )
with kpi_col2:
    rmse_delta_text = (
        f"比線性回歸低 {abs(rmse_diff):.2f}" if rmse_diff <= 0 else f"比線性回歸高 {rmse_diff:.2f}"
    )
    st.metric(
        "RMSE",
        f"{result.rmse:.2f}",
        delta=None if result.algorithm == "線性回歸" else f"{rmse_diff:+.2f}",
        delta_color="inverse",
        delta_description="" if result.algorithm == "線性回歸" else rmse_delta_text,
        border=True,
    )
with kpi_col3:
    mae_delta_text = (
        f"比線性回歸低 {abs(mae_diff):.2f}" if mae_diff <= 0 else f"比線性回歸高 {mae_diff:.2f}"
    )
    st.metric(
        "MAE",
        f"{result.mae:.2f}",
        delta=None if result.algorithm == "線性回歸" else f"{mae_diff:+.2f}",
        delta_color="inverse",
        delta_description="" if result.algorithm == "線性回歸" else mae_delta_text,
        border=True,
    )

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    with st.container(border=True):
        st.subheader("預測值 vs 實際值")
        st.caption(f"測試集 {result.test_count} 筆，越貼近虛線越準")

        pred_df = result.predictions_df
        actual_arr = pred_df["實際房價"].to_numpy(dtype=float)
        pred_arr = pred_df["預測房價"].to_numpy(dtype=float)
        min_val = float(min(actual_arr.min(), pred_arr.min()))
        max_val = float(max(actual_arr.max(), pred_arr.max()))
        line_df = pd.DataFrame({"x": [min_val, max_val], "y": [min_val, max_val]})

        points = (
            alt.Chart(pred_df)
            .mark_circle(size=65, opacity=0.72)
            .encode(
                x=alt.X("實際房價:Q", title="實際房價", scale=alt.Scale(domain=[min_val, max_val])),
                y=alt.Y("預測房價:Q", title="預測房價", scale=alt.Scale(domain=[min_val, max_val])),
                tooltip=[
                    alt.Tooltip("實際房價:Q", format=".2f"),
                    alt.Tooltip("預測房價:Q", format=".2f"),
                    alt.Tooltip("誤差:Q", format="+.2f"),
                ],
            )
        )
        ref_line = (
            alt.Chart(line_df)
            .mark_line(strokeDash=[5, 5], color="#94A3B8")
            .encode(x="x:Q", y="y:Q")
        )
        st.altair_chart(
            (ref_line + points).properties(height=320),
            width="stretch",
            alt="測試集預測值與實際房價散佈圖",
        )

with chart_col2:
    with st.container(border=True):
        st.subheader("特徵重要性")
        imp_df = result.feature_importance_df
        if len(imp_df) >= 2:
            top2_sum = float(imp_df.iloc[:2]["重要性"].sum()) * 100
            top2_names = "與".join(imp_df.iloc[:2]["特徵"].tolist())
            st.caption(f"{top2_names}合計約 {top2_sum:.0f}%")
        else:
            st.caption("各特徵對模型預測的貢獻比例")

        bars = (
            alt.Chart(imp_df)
            .mark_bar(cornerRadiusEnd=4)
            .encode(
                x=alt.X("重要性:Q", title="重要性比例", axis=alt.Axis(format=".0%")),
                y=alt.Y("特徵:N", sort="-x", title=None),
                tooltip=[
                    alt.Tooltip("特徵:N"),
                    alt.Tooltip("重要性:Q", format=".3f"),
                ],
            )
        )
        labels = (
            alt.Chart(imp_df)
            .mark_text(align="left", dx=5, color="#475569")
            .encode(
                x="重要性:Q",
                y=alt.Y("特徵:N", sort="-x"),
                text=alt.Text("重要性:Q", format=".3f"),
            )
        )
        st.altair_chart(
            (bars + labels).properties(height=320),
            width="stretch",
            alt="模型特徵重要性水平長條圖",
        )

st.subheader("模型比較")
history_df = pd.DataFrame(st.session_state["model_history"])
st.dataframe(
    history_df,
    width="stretch",
    hide_index=True,
    column_config={
        "R²": st.column_config.NumberColumn("R²", format="%.3f"),
        "RMSE": st.column_config.NumberColumn("RMSE", format="%.2f"),
        "MAE": st.column_config.NumberColumn("MAE", format="%.2f"),
    },
    alt="已訓練模型評估指標比較表",
)

action_left, action_spacer, action_right = st.columns([2, 5, 2])
with action_left:
    model_bytes = serialize_model(result)
    st.download_button(
        label="下載模型 (.pkl)",
        data=model_bytes,
        file_name=f"house_price_{result.algorithm}.pkl",
        mime="application/octet-stream",
        icon=":material/download:",
        width="stretch",
        key="btn_download_model",
    )
with action_right:
    if st.button(
        "下一步：預測房價 →",
        type="primary",
        width="stretch",
        key="btn_go_prediction",
    ):
        st.switch_page("app_pages/prediction.py")
