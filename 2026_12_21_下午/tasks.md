# 任務清單（tasks）

依據更新後的 [PLAN.md](file:///C:/Users/User/Desktop/暫存資料夾/test2/2026_12_21_下午/PLAN.md) 拆解之具體實作任務：

- [x] 任務 1：更新 `password_checker.py` 中的 `check_password(password: str) -> bool`
  - [x] 將長度檢查改為 `len(password) < 9`
  - [x] 更新 docstring 中的長度規則為「至少 9 個字元（剛好 9 個合格）」
  - [x] 確認 ASCII `A-Z`、`a-z`、`0-9` 檢查邏輯不變
  - [x] 確認其他字元可正常計入長度且不誤擋
- [x] 任務 2：更新 `test_password_checker.py`，對應 `SPEC.md` 全部 14 條驗收案例
  - [x] 案例 1：剛好 9 個字元且包含三種必需字元（`"Abcdef123"` → `True`）
  - [x] 案例 2：超過 9 個字元且包含三種必需字元（`"Abcdef1234"` → `True`）
  - [x] 案例 3：長度不足 9 個字元（`"Abcdef12"` → `False`）
  - [x] 案例 4：空字串（`""` → `False`）
  - [x] 案例 5：缺少大寫英文字母（`"abcdef123"` → `False`）
  - [x] 案例 6：缺少小寫英文字母（`"ABCDEF123"` → `False`）
  - [x] 案例 7：缺少數字（`"Abcdefghi"` → `False`）
  - [x] 案例 8：包含驚嘆號且計入總長度（`"Abcdef12!"` → `True`）
  - [x] 案例 9：包含其他字元但缺少大寫英文字母（`"abcdef12!"` → `False`）
  - [x] 案例 10：包含其他字元但缺少小寫英文字母（`"ABCDEF12!"` → `False`）
  - [x] 案例 11：包含其他字元但缺少數字（`"Abcdefgh!"` → `False`）
  - [x] 案例 12：包含全形大寫英文字母（`"Ａbcdef123"` → `False`）
  - [x] 案例 13：包含全形小寫英文字母（`"ABCDEFGHａ1"` → `False`）
  - [x] 案例 14：包含全形數字（`"Abcdefgh１"` → `False`）
- [x] 任務 3：使用 `uv run python -m unittest -v` 執行測試並確認全數通過
- [x] 任務 4：更新 `PLAN.md` 與 `tasks.md` 的完成狀態
