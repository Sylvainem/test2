"""集成學習教學：核心邏輯（與 Streamlit 介面分離，方便測試與閱讀）。

每個函式都附上「為什麼這樣做」的說明，學生可直接閱讀本檔學習。
"""
from __future__ import annotations

from math import comb

import numpy as np
import pandas as pd
from sklearn.datasets import (load_breast_cancer, load_iris, load_wine,
                              make_circles, make_moons)
from sklearn.ensemble import (AdaBoostClassifier, BaggingClassifier,
                              GradientBoostingClassifier,
                              RandomForestClassifier, StackingClassifier,
                              VotingClassifier)
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

# ---------------------------------------------------------------- 資料集
CLASSIC_DATASETS = {
    "鳶尾花 Iris（3 類、150 筆）": "iris",
    "葡萄酒 Wine（3 類、178 筆）": "wine",
    "乳癌 Breast Cancer Wisconsin（2 類、569 筆）": "cancer",
    "雙月形 Moons（合成、2 類，適合看決策邊界）": "moons",
    "同心圓 Circles（合成、2 類）": "circles",
}


def load_dataset(key: str, seed: int = 42) -> tuple[pd.DataFrame, pd.Series]:
    """回傳 (特徵 X, 標籤 y)。經典資料集皆內建於 scikit-learn，不需連網。"""
    if key in ("iris", "wine", "cancer"):
        loader = {"iris": load_iris, "wine": load_wine, "cancer": load_breast_cancer}[key]
        data = loader(as_frame=True)
        return data.data, data.target.rename("target")
    if key == "moons":
        X, y = make_moons(n_samples=400, noise=0.3, random_state=seed)
    elif key == "circles":
        X, y = make_circles(n_samples=400, noise=0.15, factor=0.5, random_state=seed)
    else:
        raise ValueError(f"未知資料集：{key}")
    return pd.DataFrame(X, columns=["x1", "x2"]), pd.Series(y, name="target")


def split(X, y, test_size=0.3, seed=42):
    """分層切分訓練 / 測試集，確保各類別比例一致。"""
    return train_test_split(X, y, test_size=test_size, random_state=seed, stratify=y)


# ---------------------------------------------------------------- 模型
def single_tree(max_depth=None, seed=42):
    """單一決策樹：高變異（variance）、容易過擬合，是集成學習最常見的「弱學習器」。"""
    return DecisionTreeClassifier(max_depth=max_depth, random_state=seed)


def build_model(name: str, n_estimators=50, seed=42):
    """依名稱建立模型。n_estimators = 集成中基學習器的數量。"""
    if name == "單一決策樹":
        return single_tree(seed=seed)
    if name == "Bagging（多棵樹投票）":
        return BaggingClassifier(DecisionTreeClassifier(), n_estimators=n_estimators,
                                 random_state=seed)
    if name == "隨機森林":
        return RandomForestClassifier(n_estimators=n_estimators, random_state=seed)
    if name == "AdaBoost":
        return AdaBoostClassifier(DecisionTreeClassifier(max_depth=1),
                                  n_estimators=n_estimators, random_state=seed)
    if name == "Gradient Boosting":
        return GradientBoostingClassifier(n_estimators=n_estimators, random_state=seed)
    if name == "Voting（投票）":
        return voting_model(seed=seed)
    if name == "Stacking（堆疊）":
        return stacking_model(seed=seed)
    raise ValueError(f"未知模型：{name}")


def _base_learners(seed=42):
    """三位「風格不同」的專家：多樣性是集成有效的關鍵。"""
    return [
        ("tree", DecisionTreeClassifier(max_depth=4, random_state=seed)),
        ("knn", make_pipeline(StandardScaler(), KNeighborsClassifier())),
        ("logreg", make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000))),
    ]


def voting_model(voting="hard", seed=42):
    return VotingClassifier(_base_learners(seed), voting=voting)


def stacking_model(seed=42):
    """Stacking：以基學習器的預測作為特徵，再訓練一個「元學習器」整合。"""
    return StackingClassifier(_base_learners(seed),
                              final_estimator=LogisticRegression(max_iter=2000), cv=5)


ALL_MODELS = ["單一決策樹", "Bagging（多棵樹投票）", "隨機森林", "AdaBoost",
              "Gradient Boosting", "Voting（投票）", "Stacking（堆疊）"]


# ---------------------------------------------------------------- 評估
def compare_models(X_train, X_test, y_train, y_test, names, n_estimators=50, seed=42, cv=5):
    """訓練多個模型，回傳測試集準確率與交叉驗證平均／標準差。"""
    rows = []
    for name in names:
        model = build_model(name, n_estimators, seed)
        model.fit(X_train, y_train)
        scores = cross_val_score(build_model(name, n_estimators, seed), X_train, y_train, cv=cv)
        rows.append({"模型": name,
                     "訓練準確率": model.score(X_train, y_train),
                     "測試準確率": model.score(X_test, y_test),
                     "交叉驗證平均": scores.mean(),
                     "交叉驗證標準差": scores.std()})
    return pd.DataFrame(rows)


def accuracy_vs_estimators(kind, X_train, X_test, y_train, y_test, max_n=100, seed=42):
    """逐步增加基學習器數量，觀察測試準確率變化（用 staged_predict 或逐一訓練）。"""
    ns = sorted({1, 2, 3, 5, 8, 12, 20, 30, 50, 75, 100} & set(range(1, max_n + 1)) | {max_n})
    accs = []
    for n in ns:
        m = build_model(kind, n_estimators=n, seed=seed).fit(X_train, y_train)
        accs.append(m.score(X_test, y_test))
    return pd.DataFrame({"基學習器數量": ns, "測試準確率": accs}).set_index("基學習器數量")


# ---------------------------------------------------------------- 概念示範
def majority_vote_accuracy(n_models: int, p: float) -> float:
    """n 個「彼此獨立」且各自正確率為 p 的二元分類器，多數決的正確率（二項分佈）。

    這是集成學習為何有效的數學直覺：只要 p > 0.5 且彼此獨立，
    模型越多，多數決越準。n 為偶數時平手以 0.5 計。
    """
    total = 0.0
    for k in range(n_models + 1):
        prob = comb(n_models, k) * p**k * (1 - p) ** (n_models - k)
        if 2 * k > n_models:
            total += prob
        elif 2 * k == n_models:
            total += prob * 0.5
    return total


def bagging_by_hand(X_train, y_train, X_test, y_test, n_trees=15, seed=42):
    """不用 BaggingClassifier，手寫一遍：Bootstrap 抽樣 → 各自訓練 → 多數決。

    回傳 (每棵樹的測試準確率 list, 集成準確率, 每棵樹的預測矩陣)。
    """
    rng = np.random.default_rng(seed)
    Xa, ya = np.asarray(X_train), np.asarray(y_train)
    preds, accs = [], []
    for i in range(n_trees):
        idx = rng.integers(0, len(Xa), len(Xa))          # 有放回抽樣
        tree = DecisionTreeClassifier(random_state=i).fit(Xa[idx], ya[idx])
        p = tree.predict(np.asarray(X_test))
        preds.append(p)
        accs.append(float((p == np.asarray(y_test)).mean()))
    preds = np.array(preds)                               # (n_trees, n_test)
    vote = np.array([np.bincount(col).argmax() for col in preds.T])  # 多數決
    return accs, float((vote == np.asarray(y_test)).mean()), preds


def boundary_grid(model, X2: np.ndarray, resolution=200):
    """為 2D 資料計算決策邊界的網格預測，回傳 (xx, yy, Z)。"""
    x_min, x_max = X2[:, 0].min() - 0.5, X2[:, 0].max() + 0.5
    y_min, y_max = X2[:, 1].min() - 0.5, X2[:, 1].max() + 0.5
    xx, yy = np.meshgrid(np.linspace(x_min, x_max, resolution),
                         np.linspace(y_min, y_max, resolution))
    Z = model.predict(np.c_[xx.ravel(), yy.ravel()]).reshape(xx.shape)
    return xx, yy, Z
