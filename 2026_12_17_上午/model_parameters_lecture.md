# 模型參數（Model Parameters）與超參數（Hyperparameters）入門講義

> 適合對象：剛開始學機器學習（Machine Learning）的初學者
> 搭配實作：`model_parameters_practice.ipynb`

---

## 0. 本章學習目標

讀完這份講義，你應該能夠：

1. 用自己的話說出「模型參數」和「超參數」的差別。
2. 指出線性迴歸（Linear Regression）裡哪些數字是模型自己學出來的。
3. 說出決策樹、隨機森林、KNN 常見的超參數是什麼、控制什麼。
4. 理解超參數設得太小或太大，分別可能造成欠擬合（Underfitting）或過擬合（Overfitting）。
5. 知道如何用 `GridSearchCV` 讓電腦自動幫你挑選超參數。

---

## 1. 核心概念：先用生活比喻理解

### 比喻一：準備考試 📝

想像你是一位準備考試的學生：

| 角色 | 在考試準備中 | 在機器學習中 |
| --- | --- | --- |
| 你讀書後**腦中記住的知識與解題技巧** | 透過練習題「自己學會」的 | **模型參數（Model Parameters）** |
| **讀書計畫**：每天讀幾小時、要寫幾回模擬考、要不要背公式 | 開始讀書**之前**由你（或老師）決定 | **超參數（Hyperparameters）** |
| 練習題 | 用來學習的材料 | 訓練資料（Training Data） |
| 正式考試 | 檢驗你是否真的學會 | 測試資料（Test Data） |

- 模擬考寫太少 → 準備不足，考試考不好（**欠擬合**）。
- 只把練習題的答案「死背」下來 → 練習題全對，但題目一換就不會（**過擬合**）。

### 比喻二：照食譜做菜 🍳

- **火候大小、烹調時間、鍋子大小**：開火之前就要決定 → **超參數**。
- **你在試吃後調整出來的「最佳調味比例」**：一邊做一邊根據味道學出來 → **模型參數**。

> 💡 一句話記住：
> **模型參數是「學出來的」，超參數是「事先設定的」。**

---

## 2. 模型參數（Model Parameters）

### 2.1 定義

**模型參數**是模型在訓練（`fit`）過程中，**從資料裡自動學出來**的數值。
我們不需要（也不應該）手動指定它們；演算法會找出讓預測誤差最小的那組數值。

### 2.2 範例：線性迴歸（Linear Regression）

線性迴歸假設輸入 $x$ 和輸出 $y$ 之間是一條直線：

$$
\hat{y} = w \cdot x + b
$$

| 符號 | 名稱 | 意義 | scikit-learn 屬性 |
| --- | --- | --- | --- |
| $w$ | 權重 / 斜率（Weight / Coefficient） | $x$ 每增加 1，$y$ 平均增加多少 | `model.coef_` |
| $b$ | 截距 / 偏差（Bias / Intercept） | 當 $x = 0$ 時的預測值 | `model.intercept_` |

**生活例子**：用「坪數」預測「房價」。
如果模型學到 $w = 30$、$b = 200$（單位：萬元），代表：

- 每多 1 坪，房價大約多 30 萬元（這是 $w$）。
- 基本價格約 200 萬元（這是 $b$）。

這兩個數字**不是我們給的**，而是模型看了很多筆「坪數 → 房價」資料後自己算出來的。

```python
from sklearn.linear_model import LinearRegression

model = LinearRegression()   # 這裡沒有告訴模型 w 和 b
model.fit(X, y)              # 訓練：從資料中學習
print(model.coef_)           # 學到的權重 w
print(model.intercept_)      # 學到的截距 b
```

> 📌 小技巧：在 scikit-learn 中，**名稱以底線 `_` 結尾的屬性**（例如 `coef_`、`intercept_`、`feature_importances_`）通常都是「訓練後才產生」的東西，也就是模型學到的結果。

### 2.3 其他模型的參數（了解即可）

| 模型 | 模型參數（學出來的） |
| --- | --- |
| 線性迴歸 / 邏輯迴歸 | 每個特徵的權重 $w$、截距 $b$ |
| 決策樹（Decision Tree） | 每個節點「用哪個特徵切」、「切在哪個值」 |
| 神經網路（Neural Network） | 每一層的權重與偏差（可能有數百萬個） |

---

## 3. 超參數（Hyperparameters）

### 3.1 定義

**超參數**是在**訓練開始之前**，由人類（你）事先設定的數值。
它們不會從資料中學習，而是用來**控制學習的方式**或**模型的複雜度**。

在 scikit-learn 中，超參數通常就是**建立模型時傳進去的參數**：

```python
from sklearn.tree import DecisionTreeClassifier

model = DecisionTreeClassifier(max_depth=3)   # max_depth 是超參數，由你決定
model.fit(X_train, y_train)                   # 訓練時，樹的切分方式（模型參數）才被學出來
```

### 3.2 常見範例

#### (1) 決策樹（Decision Tree）的 `max_depth`

決策樹就像玩「是非題猜謎」：每問一個問題就往下分一層。

- `max_depth`：**最多可以問幾層問題**。
  - 太淺（如 `max_depth=1`）：只問一個問題就下結論 → 太簡單，容易**欠擬合**。
  - 太深（如 `max_depth=None`，不限制）：問到每筆資料都被完美分開 → 把雜訊也記住，容易**過擬合**。

#### (2) 隨機森林（Random Forest）的 `n_estimators`

隨機森林 = 很多棵決策樹一起投票（「三個臭皮匠，勝過一個諸葛亮」）。

- `n_estimators`：**森林裡要種幾棵樹**。
  - 樹越多，結果通常越穩定，但訓練時間也越長。
  - 超過一定數量後，準確率的提升會趨於平緩。

#### (3) K 最近鄰（K-Nearest Neighbors, KNN）的 `n_neighbors`

KNN 的想法是「看看你身邊最近的 K 個鄰居是誰，多數決」。

- `n_neighbors`（就是 K）：**要參考幾個鄰居**。
  - K 太小（如 1）：只看最近一個鄰居，容易被雜訊影響 → **過擬合**。
  - K 太大（如 100）：看太多人，細節都被平均掉 → **欠擬合**。

> ⚠️ 注意方向：對 `max_depth` 來說「越大越複雜」；對 KNN 的 `n_neighbors` 來說卻是「越小越複雜」。每個超參數都要理解它控制的是什麼！

### 3.3 其他常見超參數（了解即可）

| 超參數 | 出現在 | 控制什麼 |
| --- | --- | --- |
| `learning_rate`（學習率） | 梯度提升、神經網路 | 每次更新參數時「步伐」多大 |
| `C` / `alpha` | 邏輯迴歸、SVM、Ridge | 正則化（Regularization）強度，避免模型太複雜 |
| `min_samples_leaf` | 決策樹、隨機森林 | 每個葉節點最少要有幾筆資料 |
| `epochs` | 神經網路 | 整份訓練資料要看幾遍 |

---

## 4. 模型參數 vs. 超參數：比較總結表

| 比較維度 | 模型參數（Model Parameters） | 超參數（Hyperparameters） |
| --- | --- | --- |
| **誰決定？** | 演算法（模型自己） | 人類（資料科學家 / 你） |
| **何時決定？** | 訓練**過程中**（呼叫 `fit()` 時） | 訓練**開始前**（建立模型時） |
| **是否從資料學習？** | ✅ 是，從訓練資料中學出 | ❌ 否，需事先指定（但可用驗證資料「挑選」） |
| **作用** | 決定模型「怎麼做預測」 | 決定模型「怎麼學習」與「能有多複雜」 |
| **scikit-learn 中的樣子** | 訓練後的屬性，如 `coef_`、`intercept_` | 建構子的引數，如 `max_depth=3` |
| **常見範例** | 線性迴歸的 $w$、$b$；神經網路的權重 | `max_depth`、`n_estimators`、`n_neighbors`、`learning_rate` |
| **考試比喻** | 腦中學會的知識 | 讀書計畫 |

---

## 5. 超參數如何影響模型表現

### 5.1 欠擬合（Underfitting）與過擬合（Overfitting）

```
模型複雜度：   太簡單  ───────────  剛剛好  ───────────  太複雜
                  │                    │                    │
狀態：         欠擬合               恰當擬合              過擬合
訓練集表現：     差                    好                 非常好
測試集表現：     差                    好                   差
比喻：        書沒讀夠            真正理解觀念          只會背答案
```

| 狀態 | 特徵 | 可能原因 | 調整方向（以決策樹為例） |
| --- | --- | --- | --- |
| 欠擬合（Underfitting） | 訓練、測試分數**都低** | 模型太簡單 | 加大 `max_depth` |
| 過擬合（Overfitting） | 訓練分數**很高**，測試分數**明顯較低** | 模型太複雜、記住雜訊 | 減小 `max_depth`、增加 `min_samples_leaf` |

> 💡 判斷口訣：**看「訓練分數」與「測試分數」的差距**。
> 兩者都低 → 欠擬合；訓練高、測試低、差距大 → 過擬合。

### 5.2 調參（Hyperparameter Tuning）入門方法

#### 方法一：手動嘗試（Manual Search）

自己挑幾個值，一個一個訓練、比較分數：

```python
for depth in [1, 3, 10]:
    model = DecisionTreeClassifier(max_depth=depth, random_state=42)
    model.fit(X_train, y_train)
    print(depth, model.score(X_train, y_train), model.score(X_test, y_test))
```

- 優點：直覺、容易理解。
- 缺點：超參數一多就很難手動試完。

#### 方法二：網格搜尋（Grid Search / `GridSearchCV`）

把每個超參數想試的值列成「網格」，讓電腦**自動嘗試所有組合**，並用**交叉驗證（Cross-Validation, CV）**評估每一組的表現。

```python
from sklearn.model_selection import GridSearchCV
from sklearn.ensemble import RandomForestClassifier

param_grid = {
    "n_estimators": [10, 50, 100],
    "max_depth": [2, 4, None],
}
grid = GridSearchCV(RandomForestClassifier(random_state=42), param_grid, cv=5)
grid.fit(X_train, y_train)

print(grid.best_params_)   # 表現最好的超參數組合
print(grid.best_score_)    # 該組合的平均交叉驗證分數
```

上例共有 3 × 3 = 9 種組合，每種做 5 折交叉驗證，總共訓練 45 次模型。

**什麼是 5 折交叉驗證（5-fold CV）？**
把訓練資料切成 5 份，輪流拿其中 1 份當「小考」、其餘 4 份拿來練習，做 5 次後取平均。這樣比只考一次更公平、更穩定。

> ⚠️ 重要觀念：**測試集（Test Set）只能在最後使用一次**。
> 挑選超參數要用交叉驗證（或另外的驗證集），不要用測試集來挑，否則就像「先偷看考卷再讀書」，最後的分數會過於樂觀。

---

## 6. 本章重點整理

1. **模型參數**：模型從資料中**自己學出來**（例：線性迴歸的 $w$、$b$），在 scikit-learn 中常以底線結尾（`coef_`、`intercept_`）。
2. **超參數**：訓練前由**人類設定**（例：`max_depth`、`n_estimators`、`n_neighbors`），控制學習方式與模型複雜度。
3. 超參數設定不當會造成**欠擬合**（太簡單）或**過擬合**（太複雜）。
4. 可以用**手動嘗試**或 **`GridSearchCV`** 搭配交叉驗證來挑選超參數。

## 7. 課後小測驗

1. 線性迴歸的 `coef_` 是模型參數還是超參數？為什麼？
2. 如果一棵決策樹的訓練準確率是 100%，測試準確率只有 70%，最可能發生了什麼問題？應該把 `max_depth` 調大還是調小？
3. KNN 的 `n_neighbors=1` 比較容易欠擬合還是過擬合？
4. 為什麼不應該用測試集來挑選超參數？

<details>
<summary>參考答案（先自己想再點開！）</summary>

1. 模型參數。它是呼叫 `fit()` 後從資料中學出來的，不是我們事先指定的。
2. 過擬合。應該把 `max_depth` 調小，讓模型簡單一點。
3. 過擬合。只看最近一個鄰居，容易被雜訊點影響。
4. 因為測試集是用來模擬「從沒看過的新資料」；若用它挑超參數，等於偷看了考卷，最後的測試分數會高估模型的真實能力。

</details>

---

👉 接下來請打開 `model_parameters_practice.ipynb`，親手觀察模型參數與超參數的效果！
