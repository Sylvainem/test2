"""機器學習資料載入、訓練、評估與推論管線。"""

from __future__ import annotations

import pickle
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

TARGET_COLUMN = "房價"
DEFAULT_DATA_PATH = Path(__file__).resolve().parent / "housePrice.csv"

ALGORITHM_OPTIONS = [
    "隨機森林回歸",
    "線性回歸",
    "梯度提升回歸",
    "Ridge 回歸",
]


@dataclass
class TrainingResult:
    """封裝單次模型訓練的評估結果與視覺化資料。"""

    algorithm: str
    model: Any
    features: list[str]
    test_size: float
    random_state: int
    n_estimators: int | None
    alpha: float | None
    train_count: int
    test_count: int
    r2: float
    rmse: float
    mae: float
    baseline_r2: float
    baseline_rmse: float
    baseline_mae: float
    predictions_df: pd.DataFrame
    feature_importance_df: pd.DataFrame


def load_csv_file(file_or_path: Any) -> pd.DataFrame:
    """讀取 CSV 檔案並驗證目標欄位。"""
    df = pd.read_csv(file_or_path)
    if TARGET_COLUMN not in df.columns:
        raise ValueError(f"資料集缺少目標欄位「{TARGET_COLUMN}」。")
    return df


def get_feature_columns(df: pd.DataFrame) -> list[str]:
    """取得除目標欄位外的所有數值特徵欄位。"""
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    return [col for col in numeric_cols if col != TARGET_COLUMN]


def _build_estimator(
    algorithm: str,
    random_state: int,
    n_estimators: int,
    alpha: float,
) -> Any:
    if algorithm == "隨機森林回歸":
        return RandomForestRegressor(
            n_estimators=n_estimators,
            random_state=random_state,
            n_jobs=-1,
        )
    if algorithm == "梯度提升回歸":
        return GradientBoostingRegressor(
            n_estimators=n_estimators,
            random_state=random_state,
        )
    if algorithm == "Ridge 回歸":
        return Pipeline(
            [
                ("scaler", StandardScaler()),
                ("regressor", Ridge(alpha=alpha, random_state=random_state)),
            ]
        )
    if algorithm == "線性回歸":
        return Pipeline(
            [
                ("scaler", StandardScaler()),
                ("regressor", LinearRegression()),
            ]
        )
    raise ValueError(f"不支援的演算法：{algorithm}")


def _compute_feature_importance(model: Any, features: list[str]) -> pd.DataFrame:
    """計算並正規化特徵重要性（樹模型用 feature_importances_，線性模型用標準化係數絕對值）。"""
    if hasattr(model, "feature_importances_"):
        raw = np.asarray(model.feature_importances_, dtype=float)
    elif isinstance(model, Pipeline) and hasattr(model.named_steps["regressor"], "coef_"):
        raw = np.abs(np.asarray(model.named_steps["regressor"].coef_, dtype=float))
    else:
        raw = np.ones(len(features), dtype=float)

    total = float(raw.sum())
    normalized = raw / total if total > 0 else np.zeros_like(raw)

    importance_df = pd.DataFrame(
        {
            "特徵": features,
            "重要性": normalized,
        }
    ).sort_values("重要性", ascending=False, ignore_index=True)
    return importance_df


def train_and_evaluate(
    df: pd.DataFrame,
    features: list[str],
    algorithm: str = "隨機森林回歸",
    test_size: float = 0.2,
    random_state: int = 42,
    n_estimators: int = 200,
    alpha: float = 1.0,
) -> TrainingResult:
    """切分訓練與測試集，訓練選定模型與線性回歸基準並計算評估指標。"""
    if not features:
        raise ValueError("請至少選擇一個特徵欄位。")

    clean_df = df[features + [TARGET_COLUMN]].dropna()
    X = clean_df[features]
    y = clean_df[TARGET_COLUMN]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=random_state,
    )

    model = _build_estimator(
        algorithm=algorithm,
        random_state=random_state,
        n_estimators=n_estimators,
        alpha=alpha,
    )
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    r2 = float(r2_score(y_test, y_pred))
    rmse = float(root_mean_squared_error(y_test, y_pred))
    mae = float(mean_absolute_error(y_test, y_pred))

    # 以同一次切分資料計算線性回歸基準表現，供 KPI 卡片顯示對比差值
    if algorithm == "線性回歸":
        baseline_r2, baseline_rmse, baseline_mae = r2, rmse, mae
    else:
        baseline_model = _build_estimator(
            algorithm="線性回歸",
            random_state=random_state,
            n_estimators=n_estimators,
            alpha=alpha,
        )
        baseline_model.fit(X_train, y_train)
        baseline_pred = baseline_model.predict(X_test)
        baseline_r2 = float(r2_score(y_test, baseline_pred))
        baseline_rmse = float(root_mean_squared_error(y_test, baseline_pred))
        baseline_mae = float(mean_absolute_error(y_test, baseline_pred))

    predictions_df = pd.DataFrame(
        {
            "實際房價": np.asarray(y_test, dtype=float),
            "預測房價": np.asarray(y_pred, dtype=float),
        }
    )
    predictions_df["誤差"] = predictions_df["預測房價"] - predictions_df["實際房價"]

    importance_df = _compute_feature_importance(model, features)

    return TrainingResult(
        algorithm=algorithm,
        model=model,
        features=list(features),
        test_size=test_size,
        random_state=random_state,
        n_estimators=n_estimators if algorithm in {"隨機森林回歸", "梯度提升回歸"} else None,
        alpha=alpha if algorithm == "Ridge 回歸" else None,
        train_count=len(X_train),
        test_count=len(X_test),
        r2=r2,
        rmse=rmse,
        mae=mae,
        baseline_r2=baseline_r2,
        baseline_rmse=baseline_rmse,
        baseline_mae=baseline_mae,
        predictions_df=predictions_df,
        feature_importance_df=importance_df,
    )


def serialize_model(result: TrainingResult) -> bytes:
    """將訓練完成之模型與元資料序列化為 pickle 位元組。"""
    payload = {
        "algorithm": result.algorithm,
        "model": result.model,
        "features": result.features,
        "target": TARGET_COLUMN,
        "metrics": {
            "r2": result.r2,
            "rmse": result.rmse,
            "mae": result.mae,
        },
    }
    return pickle.dumps(payload)


def predict_single(
    model: Any,
    features: list[str],
    input_values: dict[str, float],
) -> float:
    """針對單筆特徵輸入進行房價預測。"""
    row_df = pd.DataFrame([[input_values[col] for col in features]], columns=features)
    prediction = model.predict(row_df)
    return float(prediction[0])


def predict_batch(
    model: Any,
    features: list[str],
    df: pd.DataFrame,
) -> pd.DataFrame:
    """針對批次 DataFrame 進行房價預測並附加預測結果欄位。"""
    missing = [col for col in features if col not in df.columns]
    if missing:
        raise ValueError(f"上傳資料缺少模型所需特徵欄位：{', '.join(missing)}")

    output_df = df.copy()
    output_df["預測房價"] = np.round(model.predict(df[features]), 2)
    return output_df
