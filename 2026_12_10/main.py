from pathlib import Path
from typing import cast

import altair as alt
import pandas as pd
import streamlit as st
from sklearn.model_selection import train_test_split

st.set_page_config(
    page_title="隨機抽樣 vs 分層抽樣 (Stratify)",
    page_icon=":material/analytics:",
    layout="wide",
)

DATA_PATH = Path(__file__).resolve().parent / "客戶違約資料集.csv"

if "random_state" not in st.session_state:
    st.session_state.random_state = 42


def randomize_seed() -> None:
    """Pick a new random seed for interactive comparison."""
    import random

    st.session_state.random_state = random.randint(0, 999)


@st.cache_data
def load_dataset(path: Path) -> pd.DataFrame:
    """Load the customer default dataset from CSV."""
    return pd.read_csv(path)


@st.cache_data
def run_trials(
    df: pd.DataFrame, test_size: float, n_trials: int
) -> pd.DataFrame:
    """Compare test-set default rates across multiple random seeds."""
    x_data = df[["年齡", "年收入_萬元", "信用評分"]]
    y_data = df["是否違約"]
    records: list[dict[str, object]] = []

    for seed in range(n_trials):
        _, _, _, y_test_rand = train_test_split(
            x_data, y_data, test_size=test_size, random_state=seed, stratify=None
        )
        _, _, _, y_test_strat = train_test_split(
            x_data, y_data, test_size=test_size, random_state=seed, stratify=y_data
        )
        y_rand_s = cast(pd.Series, y_test_rand)
        y_strat_s = cast(pd.Series, y_test_strat)
        rand_rate = float((y_rand_s == "違約").mean() * 100)
        strat_rate = float((y_strat_s == "違約").mean() * 100)
        records.append({"實驗次數": seed + 1, "抽樣方式": "隨機抽樣 (stratify=None)", "測試集違約比例(%)": rand_rate})
        records.append({"實驗次數": seed + 1, "抽樣方式": "分層抽樣 (stratify=y)", "測試集違約比例(%)": strat_rate})

    return pd.DataFrame(records)


def build_proportion_df(
    y_full: pd.Series, y_train: pd.Series, y_test: pd.Series
) -> pd.DataFrame:
    """Build a long-form DataFrame of class proportions for charting."""
    splits = {
        "原始資料": y_full,
        "訓練集 (Train)": y_train,
        "測試集 (Test)": y_test,
    }
    rows: list[dict[str, object]] = []
    for split_name, series in splits.items():
        counts = series.value_counts()
        total = len(series)
        for label in ["正常", "違約"]:
            raw_count = counts.get(label, 0)
            count = int(raw_count) if raw_count is not None else 0
            pct = (count / total * 100) if total > 0 else 0.0
            rows.append(
                {
                    "資料集": split_name,
                    "類別": label,
                    "筆數": count,
                    "比例(%)": round(pct, 1),
                }
            )
    return pd.DataFrame(rows)


def render_split_chart(prop_df: pd.DataFrame, alt_text: str) -> None:
    """Render a grouped/stacked bar chart of class proportions."""
    chart = (
        alt.Chart(prop_df)
        .mark_bar()
        .encode(
            x=alt.X("資料集:N", sort=["原始資料", "訓練集 (Train)", "測試集 (Test)"], title=None),
            y=alt.Y("比例(%):Q", scale=alt.Scale(domain=[0, 100]), title="比例 (%)"),
            color=alt.Color(
                "類別:N",
                scale=alt.Scale(domain=["正常", "違約"], range=["#3b82f6", "#ef4444"]),
            ),
            tooltip=["資料集:N", "類別:N", "筆數:Q", "比例(%):Q"],
        )
        .properties(height=280)
    )
    st.altair_chart(chart, alt=alt_text)


df = load_dataset(DATA_PATH)
X = cast(pd.DataFrame, df[["年齡", "年收入_萬元", "信用評分"]])
y = cast(pd.Series, df["是否違約"])

orig_total = len(df)
orig_default_count = int((y == "違約").to_numpy().sum())
orig_normal_count = int((y == "正常").to_numpy().sum())
orig_default_rate = orig_default_count / orig_total * 100
orig_normal_rate = orig_normal_count / orig_total * 100

with st.sidebar:
    st.header("參數設定", divider=True)
    test_size_pct = st.slider(
        "測試集比例 (test_size)",
        min_value=10,
        max_value=50,
        value=20,
        step=5,
        format="%d%%",
        key="test_size_pct",
    )
    test_size = test_size_pct / 100.0

    st.number_input(
        "隨機種子 (random_state)",
        min_value=0,
        max_value=999,
        step=1,
        key="random_state",
    )
    st.button(
        "換一個隨機種子",
        icon=":material/shuffle:",
        on_click=randomize_seed,
        width="stretch",
        key="shuffle_seed_btn",
    )

    st.divider()
    n_trials = st.slider(
        "重複抽樣模擬次數",
        min_value=10,
        max_value=200,
        value=50,
        step=10,
        key="n_trials",
    )

st.title("隨機抽樣 vs 分層抽樣 (Stratify)")
st.markdown(
    "透過 `客戶違約資料集.csv`，實際觀察 `train_test_split` 在使用 `stratify=None`（一般隨機抽樣）"
    "與 `stratify=y`（分層抽樣）時，訓練集與測試集的類別比例變化。"
)

# 1. 原始資料集摘要
st.subheader("1. 原始資料集摘要", anchor=False)
m1, m2, m3 = st.columns(3)
m1.metric("總資料筆數", f"{orig_total} 筆")
m2.metric("正常客戶", f"{orig_normal_count} 筆 ({orig_normal_rate:.1f}%)")
m3.metric("違約客戶", f"{orig_default_count} 筆 ({orig_default_rate:.1f}%)")

preview_exp = st.expander("檢視原始資料集（前 10 筆）", expanded=False)
with preview_exp:
    st.dataframe(
        df.head(10),
        alt="客戶違約資料集前 10 筆資料預覽",
        hide_index=True,
    )

# 2. 單次切分比較
st.subheader("2. 單次切分比較", anchor=False)
random_state = int(st.session_state.random_state)

X_train_r, X_test_r, y_train_r_raw, y_test_r_raw = train_test_split(
    X, y, test_size=test_size, random_state=random_state, stratify=None
)
X_train_s, X_test_s, y_train_s_raw, y_test_s_raw = train_test_split(
    X, y, test_size=test_size, random_state=random_state, stratify=y
)

y_train_r = cast(pd.Series, y_train_r_raw)
y_test_r = cast(pd.Series, y_test_r_raw)
y_train_s = cast(pd.Series, y_train_s_raw)
y_test_s = cast(pd.Series, y_test_s_raw)

test_r_rate = float((y_test_r == "違約").mean() * 100)
test_s_rate = float((y_test_s == "違約").mean() * 100)
test_r_default = int((y_test_r == "違約").to_numpy().sum())
test_s_default = int((y_test_s == "違約").to_numpy().sum())

col_left, col_right = st.columns(2)

with col_left:
    with st.container(border=True):
        st.markdown("#### 一般隨機抽樣 (`stratify=None`)")
        st.caption("完全隨機抽取樣本，不保證測試集維持與原始資料相同的類別比例。")
        c1, c2 = st.columns(2)
        c1.metric("訓練集 / 測試集", f"{len(y_train_r)} / {len(y_test_r)} 筆")
        c2.metric(
            "測試集違約比例",
            f"{test_r_rate:.1f}% ({test_r_default} 筆)",
            delta=f"{test_r_rate - orig_default_rate:+.1f}% vs 原始",
            delta_color="off",
        )
        prop_r = build_proportion_df(y, y_train_r, y_test_r)
        render_split_chart(
            prop_r,
            alt_text=f"隨機抽樣各資料集正常與違約比例長條圖，測試集違約比例為 {test_r_rate:.1f}%",
        )
        st.code(
            f"train_test_split(X, y, test_size={test_size:.2f}, random_state={random_state}, stratify=None)",
            language="python",
        )

with col_right:
    with st.container(border=True):
        st.markdown("#### 分層抽樣 (`stratify=y`)")
        st.caption("依照目標欄位 `y` 的比例進行分層抽樣，確保訓練集與測試集比例與原始資料一致。")
        c1, c2 = st.columns(2)
        c1.metric("訓練集 / 測試集", f"{len(y_train_s)} / {len(y_test_s)} 筆")
        c2.metric(
            "測試集違約比例",
            f"{test_s_rate:.1f}% ({test_s_default} 筆)",
            delta=f"{test_s_rate - orig_default_rate:+.1f}% vs 原始",
            delta_color="off",
        )
        prop_s = build_proportion_df(y, y_train_s, y_test_s)
        render_split_chart(
            prop_s,
            alt_text=f"分層抽樣各資料集正常與違約比例長條圖，測試集違約比例為 {test_s_rate:.1f}%",
        )
        st.code(
            f"train_test_split(X, y, test_size={test_size:.2f}, random_state={random_state}, stratify=y)",
            language="python",
        )

# 3. 多次實驗統計
st.subheader(f"3. 重複抽樣 {n_trials} 次的穩定度比較", anchor=False)
trials_df = run_trials(df, test_size=test_size, n_trials=n_trials)

rand_series = trials_df.loc[trials_df["抽樣方式"] == "隨機抽樣 (stratify=None)", "測試集違約比例(%)"]
strat_series = trials_df.loc[trials_df["抽樣方式"] == "分層抽樣 (stratify=y)", "測試集違約比例(%)"]

s1, s2, s3, s4 = st.columns(4)
s1.metric("隨機抽樣：最小 ~ 最大", f"{rand_series.min():.1f}% ~ {rand_series.max():.1f}%")
s2.metric("隨機抽樣：標準差", f"{rand_series.std():.2f}%")
s3.metric("分層抽樣：最小 ~ 最大", f"{strat_series.min():.1f}% ~ {strat_series.max():.1f}%")
s4.metric("分層抽樣：標準差", f"{strat_series.std():.2f}%")

line_chart = (
    alt.Chart(trials_df)
    .mark_line(point=True)
    .encode(
        x=alt.X("實驗次數:Q", title="實驗次數 (random_state)"),
        y=alt.Y("測試集違約比例(%):Q", title="測試集違約比例 (%)"),
        color=alt.Color(
            "抽樣方式:N",
            scale=alt.Scale(
                domain=["隨機抽樣 (stratify=None)", "分層抽樣 (stratify=y)"],
                range=["#f97316", "#10b981"],
            ),
        ),
        tooltip=["實驗次數:Q", "抽樣方式:N", "測試集違約比例(%):Q"],
    )
)

rule = (
    alt.Chart(pd.DataFrame({"原始違約比例": [orig_default_rate]}))
    .mark_rule(strokeDash=[6, 4], color="#6b7280")
    .encode(y="原始違約比例:Q")
)

st.altair_chart(
    (line_chart + rule).properties(height=320),
    alt="重複抽樣實驗下隨機抽樣與分層抽樣的測試集違約比例折線圖",
)

st.info(
    "當資料集存在類別不平衡（例如本資料集違約僅占 15%），或是資料總筆數較少時：\n"
    "- **一般隨機抽樣 (`stratify=None`)** 容易因為運氣（不同的 `random_state`），導致測試集裡的違約樣本過多或過少，甚至完全抽不到少數類別，使模型評估失真。\n"
    "- **分層抽樣 (`stratify=y`)** 會先依照 `y` 的各類別分層，再按 `test_size` 等比例抽取，讓每次切分的訓練集與測試集都能忠實反映原始資料分佈。",
    title="觀念重點整理",
    icon=":material/lightbulb:",
)
