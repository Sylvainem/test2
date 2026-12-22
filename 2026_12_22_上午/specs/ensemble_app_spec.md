# 子任務：Streamlit 互動介面

## 需求
- 側邊欄：資料集、測試集比例、隨機種子
- 七個分頁：為什麼有效／資料／Bagging／Boosting／Voting-Stacking／總比較／決策邊界
- 每個分頁有互動控制項（滑桿、pills）與即時圖表／指標
- 中文字型可正常顯示；無伺服器警告或錯誤
- 效能最佳化：分頁使用 `st.tabs(..., on_change="rerun")` 搭配 `.open` 延遲執行，只計算目前開啟的分頁
- 快取策略：`compare_models`、`accuracy_vs_estimators`、`bagging_by_hand` 及 Voting/Stacking 訓練透過 `app.py` 包裝函式加上 `@st.cache_data`（傳入可雜湊參數），任何單一操作目標 2 秒內完成
- 「總比較」分頁的 `cmp_n` 預設值為 30、上限為 100
- 介面自動化測試：新增 `tests/test_app.py`，使用 `st.testing.v1.AppTest` 測試切換每個資料集不報錯

## 驗收
- `streamlit run app.py` 載入狀態 ready，無例外與警告
- `python -m pytest -q tests` 全數通過
