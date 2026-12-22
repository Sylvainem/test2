# 子任務：集成學習核心與教學文件

## 需求
- 經典資料集：Iris、Wine、Breast Cancer（內建，免連網）；合成 Moons、Circles
- 模型：單一決策樹、Bagging、隨機森林、AdaBoost、Gradient Boosting、Voting、Stacking
- 概念示範：多數決二項分佈正確率；手寫 Bagging（Bootstrap + 多數決）
- 評估：訓練／測試準確率、交叉驗證平均與標準差；準確率 vs 基學習器數量
- 教學文件 `ensemble_guide.md`：概念、偏差變異、三大家族、Bagging 與 Boosting 的 Mermaid 流程圖、各概念對應的介面分頁、資料集、使用方式、課堂練習
- 程式與介面分離，函式附中文說明

## 驗收
- `pytest` 全數通過；`python ensemble_demo.py` 可執行
