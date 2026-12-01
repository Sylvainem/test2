"""房價預測頁面：提供單筆房屋特徵試算與批次 CSV 推論。"""

# pyright: reportImplicitRelativeImport=false
from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from ml_pipeline import TARGET_COLUMN, TrainingResult, predict_batch, predict_single

df: pd.DataFrame = st.session_state["dataset_df"]
result: TrainingResult = st.session_state["training_result"]

st.title("房價預測")
st.caption(f"使用目前模型「{result.algorithm}」（R² = {result.r2:.3f}）進行即時房價推論。")

with st.container(border=True):
    st.subheader("單筆房價試算")
    with st.form("single_prediction_form"):
        input_values: dict[str, float] = {}
        cols = st.columns(3)
        for idx, feature in enumerate(result.features):
            col = cols[idx % 3]
            series = df[feature]
            arr = series.to_numpy(dtype=float)
            min_v = float(np.nanmin(arr))
            max_v = float(np.nanmax(arr))
            median_v = float(np.nanmedian(arr))

            with col:
                if set(series.dropna().unique()).issubset({0, 1}):
                    choice = st.selectbox(
                        feature,
                        options=[0, 1],
                        index=0 if int(round(median_v)) == 0 else 1,
                        format_func=lambda v: "是 (1)" if v == 1 else "否 (0)",
                        key=f"pred_input_{feature}",
                    )
                    input_values[feature] = float(choice)
                else:
                    step_val = 1.0 if pd.api.types.is_integer_dtype(series) else 0.1
                    input_values[feature] = float(
                        st.number_input(
                            feature,
                            min_value=float(round(min_v * 0.5, 3)),
                            max_value=float(round(max_v * 1.5, 3)),
                            value=float(round(median_v, 3)),
                            step=step_val,
                            key=f"pred_input_{feature}",
                        )
                    )

        submitted = st.form_submit_button(
            "預測房價",
            type="primary",
            icon=":material/calculate:",
            width="content",
        )

    if submitted:
        predicted_price = predict_single(result.model, result.features, input_values)
        avg_price = float(np.nanmean(df[TARGET_COLUMN].to_numpy(dtype=float)))
        diff_pct = ((predicted_price - avg_price) / avg_price) * 100 if avg_price else 0.0

        res_col1, res_col2 = st.columns(2)
        with res_col1:
            st.metric(
                "預估房價",
                f"{predicted_price:.2f}",
                delta=f"{predicted_price - avg_price:+.2f}",
                delta_description=f"較資料集平均 ({avg_price:.2f}) {diff_pct:+.1f}%",
                border=True,
            )
        with res_col2:
            st.info(
                f"模型依據 {len(result.features)} 項特徵進行推論，訓練測試集 RMSE 為 {result.rmse:.2f}。",
                title="推論摘要",
            )

with st.container(border=True):
    st.subheader("批次 CSV 預測")
    st.caption(f"請上傳包含以下特徵欄位的 CSV：{', '.join(result.features)}")
    batch_file = st.file_uploader(
        "上傳待預測 CSV",
        type=["csv"],
        key="batch_predict_uploader",
    )
    if batch_file is not None:
        try:
            batch_df = pd.read_csv(batch_file)
            pred_out_df = predict_batch(result.model, result.features, batch_df)
            st.success(f"已完成 {len(pred_out_df)} 筆資料預測。", title="批次推論完成")
            st.dataframe(pred_out_df, width="stretch", height=260, alt="批次房價預測結果表")
            st.download_button(
                label="下載預測結果 (.csv)",
                data=pred_out_df.to_csv(index=False).encode("utf-8-sig"),
                file_name="house_price_predictions.csv",
                mime="text/csv",
                icon=":material/download:",
                key="btn_download_batch_csv",
            )
        except Exception as exc:
            st.error(f"批次預測失敗：{exc}", title="欄位或格式錯誤")
