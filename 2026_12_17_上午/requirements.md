# 依賴套件清單 (requirements.md) — 2026_12_17_上午

本目錄使用 `uv` 管理虛擬環境與依賴套件，共用上層 `test2/` 專案的 `pyproject.toml`、`uv.lock` 與 `.venv`。
（在本目錄執行 `uv add` / `uv run` 時，`uv` 會自動往上找到 `test2/pyproject.toml`。）

## 安裝 / 同步環境

```bash
# 在 2026_12_17_上午 目錄下
uv sync                                   # 依 uv.lock 建立/同步虛擬環境
uv add scikit-learn numpy pandas matplotlib jupyter nbconvert   # 若缺少套件時安裝
```

## 套件一覽

| 套件名稱 | 版本（目前鎖定） | 用途說明 | 安裝指令 |
| --- | --- | --- | --- |
| `scikit-learn` | 1.9.1 | 內建資料集、`LinearRegression`、`DecisionTreeClassifier`、`RandomForestClassifier`、`GridSearchCV` | `uv add scikit-learn` |
| `numpy` | 2.5.5 | 數值運算、產生模擬資料 | `uv add numpy` |
| `pandas` | 3.1.2 | 以表格整理實驗結果（如 `GridSearchCV.cv_results_`） | `uv add pandas` |
| `matplotlib` | 3.11.2 | 繪製迴歸線、準確率比較圖 | `uv add matplotlib` |
| `jupyter` | 1.1.1 | 開啟與編輯 `model_parameters_practice.ipynb` | `uv add jupyter` |
| `nbconvert` | 7.17.2 | 以指令列從頭執行並驗證 Notebook | `uv add nbconvert` |

## 驗證 Notebook 指令

```bash
uv run jupyter nbconvert --to notebook --execute --inplace model_parameters_practice.ipynb
```
