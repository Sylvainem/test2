# 專案依賴套件清單 (requirements.md)

本專案使用 `uv` 管理虛擬環境與依賴套件。

| 套件名稱 | 用途說明 | 安裝指令 |
| --- | --- | --- |
| `streamlit` | 建立互動式網頁應用程式與資料科學儀表板 | `uv add streamlit` |
| `scikit-learn` | 房價預測機器學習模型訓練（隨機森林、線性回歸、梯度提升、Ridge）、資料切分與評估指標計算 | `uv add scikit-learn` |
| `numpy` | 數值運算與模擬資料產生（2026_12_17_上午 模型參數實作） | `uv add numpy` |
| `pandas` | 表格資料處理與實驗結果整理 | `uv add pandas` |
| `matplotlib` | 資料視覺化（迴歸線、準確率比較圖） | `uv add matplotlib` |
| `jupyter` | 開啟與執行 Jupyter Notebook（`.ipynb`） | `uv add jupyter` |
| `nbconvert` | 以指令列執行並驗證 Notebook | `uv add nbconvert` |
