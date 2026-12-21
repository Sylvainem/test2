# 實作計畫（PLAN）

依據更新後的 [SPEC.md](file:///C:/Users/User/Desktop/暫存資料夾/test2/2026_12_21_下午/SPEC.md)（密碼長度下限改為 **9 個字元**）制定以下實作步驟：

- [x] 確認開發環境與測試框架（使用 `uv` 虛擬環境與 Python 標準庫 `unittest`）
- [x] 更新密碼規則檢查函式模組（`password_checker.py`）
  - [x] 維持函式介面，接受單一字串 `password: str` 並回傳 `bool`
  - [x] 將長度檢查條件從 `len(password) < 8` 更新為 `len(password) < 9`（剛好 9 個字元合格）
  - [x] 維持 ASCII 大寫英文字母（`A-Z`）、ASCII 小寫英文字母（`a-z`）、ASCII 數字（`0-9`）各至少 1 個的檢查
  - [x] 維持允許其他字元出現並計入長度的規則
  - [x] 更新函式 docstring 中的規則說明（8 → 9）
- [x] 更新單元測試檔案（`test_password_checker.py`）
  - [x] 依據更新後的 `SPEC.md` 14 條驗收案例更新測試資料與預期結果（含 8 個字元應回傳 `False`、剛好 9 個字元應回傳 `True`、全形大小寫英文字母與全形數字非 ASCII 測試）
- [x] 執行測試並確認全部通過（`uv run python -m unittest -v`，Ran 14 tests, OK）
- [ ] 進行驗收檢查並回報結果
