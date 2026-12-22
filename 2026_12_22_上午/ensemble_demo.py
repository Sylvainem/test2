"""命令列版示範：不開網頁，直接在終端機看集成學習的核心概念。

執行：python ensemble_demo.py
"""
from ensemble_core import (ALL_MODELS, bagging_by_hand, compare_models,
                           load_dataset, majority_vote_accuracy, split)

print("=== 1. 為什麼多數決有效？（每個分類器正確率 60%，彼此獨立）===")
for n in (1, 3, 11, 51, 101):
    print(f"  {n:>3} 個分類器 → 多數決正確率 {majority_vote_accuracy(n, 0.6):.3f}")

X, y = load_dataset("cancer")
X_tr, X_te, y_tr, y_te = split(X, y)

print("\n=== 2. 手寫 Bagging（Bootstrap + 多數決）===")
accs, ens, _ = bagging_by_hand(X_tr, y_tr, X_te, y_te, n_trees=25)
print(f"  單棵樹平均 {sum(accs)/len(accs):.3f}（最差 {min(accs):.3f}）→ 集成 {ens:.3f}")

print("\n=== 3. 各種集成方法比較（乳癌資料集）===")
print(compare_models(X_tr, X_te, y_tr, y_te, ALL_MODELS).round(3).to_string(index=False))
