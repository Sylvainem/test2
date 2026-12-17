# SPEC.md — 模型參數（Model Parameters & Hyperparameters）講義與實作規格書

## 1. 專案目標
在 `2026_12_17_上午` 目錄下建立一份針對**初學者入門**的機器學習教學講義（Markdown）與對應的互動式程式實作檔（Jupyter Notebook `.ipynb`），主題為**模型參數（Model Parameters）與超參數（Hyperparameters）**。

## 2. 目標受眾與風格
* **目標受眾**：機器學習初學者（著重直覺比喻、圖解概念與簡單範例）。
* **語言風格**：繁體中文為主，專有名詞附上英文（例如：模型參數 Model Parameters、超參數 Hyperparameters、過擬合 Overfitting、欠擬合 Underfitting）。
* **技術棧**：Python、`uv` 虛擬環境、`scikit-learn`、`matplotlib`（或 `seaborn`）、`numpy`、`pandas`、`jupyter`。

## 3. 交付檔案
1. `lecture.md`（或 `model_parameters_lecture.md`）：完整機器學習講義。
2. `practice.ipynb`（或 `model_parameters_practice.ipynb`）：可執行的 Jupyter Notebook 實作檔。
3. `pyproject.toml` / `requirements.md`：確保 `uv` 虛擬環境與套件紀錄完整。

## 4. 講義（Markdown）內容規格
1. **核心概念與直覺比喻**：
   * 用生活化比喻（例如：考前練習與考試規則、食譜與火候控制）解釋「模型參數」與「超參數」的差異。
2. **模型參數（Model Parameters）**：
   * 定義：模型從訓練資料中「自己學出來」的數值。
   * 範例：線性迴歸（Linear Regression）中的斜率（Weight / Coefficient, $w$）與截距（Bias / Intercept, $b$）。
3. **超參數（Hyperparameters）**：
   * 定義：在訓練開始前，由人類「事先設定」的參數，用來控制學習過程或模型複雜度。
   * 範例：決策樹（Decision Tree）的 `max_depth`、隨機森林（Random Forest）的 `n_estimators`、K-Nearest Neighbors 的 `n_neighbors`。
4. **兩者比較總結表**：
   * 比較維度：誰決定、何時決定、是否從資料學習、常見範例。
5. **超參數對模型表現的影響**：
   * 簡述欠擬合（Underfitting）與過擬合（Overfitting）的直覺概念。
   * 介紹常見調參入門方法：手動嘗試、網格搜尋（Grid Search / `GridSearchCV`）。

## 5. 實作檔（`.ipynb`）規格
1. **環境與資料準備**：
   * 使用 `scikit-learn` 內建資料集（如 `load_iris` 或 `make_classification` / `make_regression`），無需額外下載外部檔案。
2. **實驗一：觀察模型參數（Model Parameters）**：
   * 使用 `LinearRegression` 擬合簡單資料，印出學到的 `coef_`（權重）與 `intercept_`（截距），並繪製迴歸線圖表。
3. **實驗二：觀察超參數（Hyperparameters）的影響**：
   * 使用 `DecisionTreeClassifier`（或 `DecisionTreeRegressor`），比較不同 `max_depth`（例如 `1`, `3`, `10`）對訓練集與測試集準確率（Accuracy）的影響，並視覺化結果。
4. **實驗三：使用 `GridSearchCV` 自動尋找最佳超參數**：
   * 以 `RandomForestClassifier` 或 `DecisionTreeClassifier` 示範 `GridSearchCV`，印出 `best_params_` 與 `best_score_`。
5. **互動小練習（Exercise）**：
   * 設計 1–2 個留白練習題，讓初學者動手修改超參數並觀察結果。
6. **品質要求**：
   * Notebook 必須能透過 `uv run jupyter nbconvert --to notebook --execute --inplace ...`（或等效指令）從頭到尾無錯誤執行完畢。
