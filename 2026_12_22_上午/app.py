"""集成學習（Ensemble Learning）互動教學 — 執行：streamlit run app.py"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from matplotlib.colors import ListedColormap

import ensemble_core as ec

# 讓 matplotlib 能顯示中文（依序嘗試常見中文字型）
plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "PingFang TC", "Noto Sans CJK TC", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

st.set_page_config(page_title="集成學習互動教學", page_icon=":material/groups:", layout="wide")

# ------------------------------------------------------------ 側邊欄：資料設定
with st.sidebar:
    st.header("資料設定")
    ds_label = st.selectbox("經典資料集", list(ec.CLASSIC_DATASETS))
    test_size = st.slider("測試集比例", 0.1, 0.5, 0.3, 0.05)
    seed = st.number_input("隨機種子", 0, 9999, 42)
    st.caption("所有資料集皆內建於 scikit-learn，不需連網。")


@st.cache_data
def get_data(key: str, seed: int, test_size: float):
    X, y = ec.load_dataset(key, seed)
    return X, y, *ec.split(X, y, test_size, seed)


@st.cache_data
def cached_bagging_by_hand(key: str, seed: int, test_size: float, n_trees: int):
    _, _, X_tr, X_te, y_tr, y_te = get_data(key, seed, test_size)
    return ec.bagging_by_hand(X_tr, y_tr, X_te, y_te, n_trees, seed)


@st.cache_data
def cached_accuracy_vs_estimators(kind: str, key: str, seed: int, test_size: float, max_n: int = 100):
    _, _, X_tr, X_te, y_tr, y_te = get_data(key, seed, test_size)
    return ec.accuracy_vs_estimators(kind, X_tr, X_te, y_tr, y_te, max_n, seed)


@st.cache_data
def cached_voting_stacking(key: str, seed: int, test_size: float):
    _, _, X_tr, X_te, y_tr, y_te = get_data(key, seed, test_size)
    base = ec._base_learners(seed)
    rows = []
    label_map = {"tree": "決策樹", "knn": "KNN", "logreg": "邏輯斯迴歸"}
    for name, mdl in base:
        mdl.fit(X_tr, y_tr)
        rows.append({"模型": label_map[name], "測試準確率": mdl.score(X_te, y_te)})
    for label, mdl in [
        ("Hard Voting", ec.voting_model("hard", seed)),
        ("Soft Voting", ec.voting_model("soft", seed)),
        ("Stacking", ec.stacking_model(seed)),
    ]:
        rows.append({"模型": label, "測試準確率": mdl.fit(X_tr, y_tr).score(X_te, y_te)})
    return pd.DataFrame(rows)


@st.cache_data
def cached_compare_models(key: str, seed: int, test_size: float, chosen: tuple[str, ...], n_est: int):
    _, _, X_tr, X_te, y_tr, y_te = get_data(key, seed, test_size)
    return ec.compare_models(X_tr, X_te, y_tr, y_te, list(chosen), n_est, seed)


ds_key = ec.CLASSIC_DATASETS[ds_label]
X, y, X_tr, X_te, y_tr, y_te = get_data(ds_key, int(seed), float(test_size))

st.title("集成學習（Ensemble Learning）互動教學")
st.markdown("**核心想法：三個臭皮匠，勝過一個諸葛亮。** 把多個「不太強」的模型組合起來，往往比單一模型更準、更穩。")

tabs = st.tabs(
    [
        "1 為什麼有效",
        "2 資料",
        "3 Bagging",
        "4 Boosting",
        "5 Voting / Stacking",
        "6 總比較",
        "7 決策邊界",
    ],
    key="main_tabs",
    on_change="rerun",
)

# ------------------------------------------------------------ 1 為什麼有效
if tabs[0].open:
    with tabs[0]:
        st.subheader("多數決為什麼會變準？")
        st.markdown("假設每個分類器的正確率都是 *p*，且彼此**獨立**，用多數決決定答案，整體正確率如下：")
        c1, c2 = st.columns(2)
        p = c1.slider("單一分類器正確率 p", 0.40, 0.90, 0.60, 0.01)
        max_n = c2.slider("最多分類器數量", 5, 201, 101, 2)
        ns = list(range(1, max_n + 1, 2))  # 奇數，避免平手
        curve = pd.DataFrame({"分類器數量": ns,
                              "多數決正確率": [ec.majority_vote_accuracy(n, p) for n in ns]}).set_index("分類器數量")
        st.line_chart(curve, y_label="多數決正確率")
        m1, m2, m3 = st.columns(3)
        m1.metric("1 個分類器", f"{p:.1%}")
        m2.metric("11 個分類器", f"{ec.majority_vote_accuracy(11, p):.1%}")
        m3.metric(f"{ns[-1]} 個分類器", f"{ec.majority_vote_accuracy(ns[-1], p):.1%}")
        st.info("把 p 調到 0.5 以下試試：模型比亂猜還差時，越多越糟。"
                "另外要注意：現實中模型不可能完全獨立，所以我們要想辦法製造**多樣性**（Bagging、Boosting、不同演算法）。",
                title="動手試試")

# ------------------------------------------------------------ 2 資料
if tabs[1].open:
    with tabs[1]:
        st.subheader(f"資料集：{ds_label}")
        a, b, c = st.columns(3)
        a.metric("總筆數", len(X))
        b.metric("特徵數", X.shape[1])
        c.metric("類別數", y.nunique())
        st.dataframe(pd.concat([X, y], axis=1).head(20), alt="資料集前 20 筆")
        st.bar_chart(y.value_counts().sort_index(), x_label="類別", y_label="筆數")

# ------------------------------------------------------------ 3 Bagging
if tabs[2].open:
    with tabs[2]:
        st.subheader("Bagging：平行訓練、多數決（降低變異）")
        st.markdown("""
1. **Bootstrap**：從訓練集「有放回」抽出同樣大小的樣本，每棵樹看到的資料略有不同
2. 每棵樹各自訓練（可平行）
3. 分類用**多數決**、迴歸用**平均**

隨機森林 = Bagging + 每次分裂只隨機看部分特徵（多樣性更高）。""")
        n_trees = st.slider("樹的數量", 3, 100, 25, key="bag_n")
        accs, ens_acc, preds = cached_bagging_by_hand(ds_key, int(seed), float(test_size), n_trees)
        c1, c2, c3 = st.columns(3)
        c1.metric("單棵樹平均", f"{np.mean(accs):.1%}")
        c2.metric("單棵樹最差", f"{np.min(accs):.1%}")
        c3.metric("手寫 Bagging 集成", f"{ens_acc:.1%}", f"{ens_acc - np.mean(accs):+.1%}")
        st.bar_chart(pd.DataFrame({"第幾棵樹": range(1, n_trees + 1), "測試準確率": accs}),
                     x="第幾棵樹", y="測試準確率")
        st.caption("每棵樹準確率高低不一（高變異），但投票後的結果通常比大多數單棵樹都好。")
        with st.expander("逐筆看投票過程（前 10 筆測試資料）"):
            vote = np.array([np.bincount(col).argmax() for col in preds.T])
            show = pd.DataFrame(preds[:, :10].T, columns=[f"樹{i+1}" for i in range(n_trees)])
            show.insert(0, "多數決", vote[:10])
            show.insert(0, "真實答案", np.asarray(y_te)[:10])
            st.dataframe(show, alt="前 10 筆測試資料的各樹投票")
        st.markdown("**基學習器數量與準確率（sklearn BaggingClassifier）**")
        st.line_chart(cached_accuracy_vs_estimators("Bagging（多棵樹投票）", ds_key, int(seed), float(test_size), 100))

# ------------------------------------------------------------ 4 Boosting
if tabs[3].open:
    with tabs[3]:
        st.subheader("Boosting：依序訓練、專攻錯誤（降低偏差）")
        st.markdown("""
1. 先訓練一個很簡單的模型（例如深度 1 的樹，稱為 *stump*）
2. **提高被分錯樣本的權重**（AdaBoost），或擬合前一輪的殘差（Gradient Boosting）
3. 下一個模型專注修正前面的錯誤，最後**加權**組合所有模型""")
        kind = st.segmented_control("演算法", ["AdaBoost", "Gradient Boosting"], default="AdaBoost")
        st.line_chart(cached_accuracy_vs_estimators(kind, ds_key, int(seed), float(test_size), 100))
        st.warning("Boosting 對雜訊敏感，輪數過多可能過擬合；請搭配驗證集觀察曲線是否回落。", title="注意")

# ------------------------------------------------------------ 5 Voting / Stacking
if tabs[4].open:
    with tabs[4]:
        st.subheader("Voting 與 Stacking：結合「不同種類」的模型")
        st.markdown("""
- **Hard voting**：各模型投一票，多數決
- **Soft voting**：平均各模型的預測機率
- **Stacking**：基學習器的預測 → 當作特徵 → 由「元學習器」學習如何整合""")
        res = cached_voting_stacking(ds_key, int(seed), float(test_size))
        st.bar_chart(res, x="模型", y="測試準確率")
        st.dataframe(res.style.format({"測試準確率": "{:.1%}"}), alt="Voting 與 Stacking 結果")

# ------------------------------------------------------------ 6 總比較
if tabs[5].open:
    with tabs[5]:
        st.subheader("所有方法大比拼")
        chosen = st.pills("選擇模型", ec.ALL_MODELS, selection_mode="multi", default=ec.ALL_MODELS)
        n_est = st.slider("基學習器數量（樹型模型）", 5, 100, 30, key="cmp_n")
        if chosen:
            res = cached_compare_models(ds_key, int(seed), float(test_size), tuple(chosen), n_est)
            st.dataframe(res.style.format({c: "{:.3f}" for c in res.columns[1:]}), alt="模型比較表")
            st.bar_chart(res, x="模型", y=["測試準確率", "交叉驗證平均"], stack=False)
            st.markdown("**怎麼讀**：訓練準確率 100% 但測試較低 → 過擬合；"
                        "交叉驗證**標準差**越小代表模型越穩定，這正是集成的主要好處。")

# ------------------------------------------------------------ 7 決策邊界
if tabs[6].open:
    with tabs[6]:
        st.subheader("決策邊界：眼見為憑")
        bd_key = st.segmented_control("2D 資料", ["雙月形", "同心圓", "鳶尾花（花瓣長/寬）"], default="雙月形")
        if bd_key == "鳶尾花（花瓣長/寬）":
            Xi, yi = ec.load_dataset("iris")
            X2, y2 = Xi[["petal length (cm)", "petal width (cm)"]].to_numpy(), yi.to_numpy()
        else:
            Xm, ym = ec.load_dataset("moons" if bd_key == "雙月形" else "circles", int(seed))
            X2, y2 = Xm.to_numpy(), ym.to_numpy()
        sel = st.pills("比較的模型", ec.ALL_MODELS, selection_mode="multi",
                       default=["單一決策樹", "隨機森林", "AdaBoost"])
        n_bd = st.slider("基學習器數量", 5, 200, 50, key="bd_n")
        if sel:
            fig, axes = plt.subplots(1, len(sel), figsize=(4.2 * len(sel), 3.8), squeeze=False)
            cm_bg = ListedColormap(["#cfe3ff", "#ffe0c2", "#d6f0d0"])
            cm_pt = ListedColormap(["#1f5fbf", "#e07b00", "#2e9a2e"])
            for ax, name in zip(axes[0], sel):
                mdl = ec.build_model(name, n_bd, int(seed)).fit(X2, y2)
                xx, yy, Z = ec.boundary_grid(mdl, X2, 150)
                ax.contourf(xx, yy, Z, cmap=cm_bg, alpha=0.8)
                ax.scatter(X2[:, 0], X2[:, 1], c=y2, cmap=cm_pt, s=14, edgecolor="k", linewidth=0.3)
                ax.set_title(f"{name}\n(acc={mdl.score(X2, y2):.2f})", fontsize=9)
                ax.set_xticks([]); ax.set_yticks([])
            st.pyplot(fig, alt="各模型的決策邊界比較")
            st.caption("單一決策樹的邊界鋸齒、貼合雜訊；集成後的邊界更平滑，泛化更好。（此處以全部資料訓練，僅為視覺化。）")
