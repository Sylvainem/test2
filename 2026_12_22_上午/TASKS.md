# 任務清單
## 核心與文件（[spec](specs/ensemble_core_spec.md)）
- [x] 資料集載入與切分
- [x] 七種模型建構與比較評估
- [x] 多數決機率與手寫 Bagging
- [x] 教學文件與命令列示範
- [x] 單元測試（14 項通過）
- [x] `ensemble_guide.md` 補上 Bagging 與 Boosting Mermaid 流程圖及概念對應分頁
## 介面（[spec](specs/ensemble_app_spec.md)）
- [x] 側邊欄與七個分頁
- [x] 中文字型修正
- [x] 以 agent API 驗證載入正常
- [x] `app.py` 加上 `st.cache_data` 包裝函式與 `st.tabs(..., on_change="rerun")` `.open` 延遲執行
- [x] 調低「總比較」`cmp_n`（預設 30、上限 100）
- [x] 新增 `tests/test_app.py`（`AppTest` 切換所有資料集不報錯）
