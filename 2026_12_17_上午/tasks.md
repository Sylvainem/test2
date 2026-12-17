# tasks.md — 實作任務清單

- [x] T1：於 `2026_12_17_上午` 初始化或確認 `uv` 環境，安裝 `scikit-learn`、`numpy`、`pandas`、`matplotlib`、`jupyter`、`nbconvert`（若尚未安裝），並同步更新 `requirements.md`。
- [x] T2：建立 `model_parameters_lecture.md`，包含：生活化比喻、模型參數定義與範例、超參數定義與範例、比較表格、欠擬合/過擬合直覺說明、`GridSearchCV` 簡介，語氣適合初學者且繁體中文附英文專有名詞。
- [x] T3：建立 `model_parameters_practice.ipynb`，包含：
  - [x] T3.1：匯入套件與載入 `scikit-learn` 內建資料集
  - [x] T3.2：實驗一（`LinearRegression` 印出 `coef_`、`intercept_` 並繪製迴歸線）
  - [x] T3.3：實驗二（`DecisionTreeClassifier` 比較不同 `max_depth` 的訓練/測試準確率並繪圖）
  - [x] T3.4：實驗三（`GridSearchCV` 尋找最佳超參數並印出 `best_params_`、`best_score_`）
  - [x] T3.5：設計 1–2 題初學者互動小練習
- [x] T4：執行 `model_parameters_practice.ipynb` 確保所有 Cell 從頭到尾執行無錯誤，並將已完成的任務勾選為 `[x]`。
