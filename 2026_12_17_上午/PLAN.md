# PLAN.md — 實作計畫

- [x] 1. 環境建置與依賴管理
  - [x] 確認 `2026_12_17_上午` 目錄下的 `uv` 虛擬環境設定
  - [x] 安裝所需套件（`scikit-learn`, `numpy`, `pandas`, `matplotlib`, `jupyter`）並更新 `requirements.md`
- [x] 2. 撰寫機器學習講義（`model_parameters_lecture.md`）
  - [x] 撰寫核心概念與生活化比喻
  - [x] 撰寫模型參數（Model Parameters）章節與線性迴歸範例說明
  - [x] 撰寫超參數（Hyperparameters）章節與決策樹 / 隨機森林範例說明
  - [x] 製作模型參數 vs. 超參數比較總結表
  - [x] 補充欠擬合 / 過擬合與調參入門（`GridSearchCV`）說明
- [x] 3. 製作互動式實作檔（`model_parameters_practice.ipynb`）
  - [x] 建立環境與資料準備儲存格（使用 `scikit-learn` 內建資料集）
  - [x] 實作實驗一：線性迴歸觀察 `coef_` 與 `intercept_` 並繪圖
  - [x] 實作實驗二：決策樹不同 `max_depth` 對訓練集與測試集準確率的影響並視覺化
  - [x] 實作實驗三：使用 `GridSearchCV` 尋找最佳超參數
  - [x] 加入初學者互動小練習（Exercise）
- [ ] 4. 驗證與驗收
  - [x] 使用 `uv run jupyter nbconvert --to notebook --execute` 驗證 `.ipynb` 可完整執行無報錯
  - [ ] Supervisor 依 `SPEC.md` 進行驗收評分（須達 90 分以上）
