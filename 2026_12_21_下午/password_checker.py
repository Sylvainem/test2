def check_password(password: str) -> bool:
    """檢查密碼字串是否符合課堂練習規則。

    規則：
    1. 長度至少 9 個字元（剛好 9 個合格）。
    2. 至少包含 1 個 ASCII 大寫英文字母（A-Z）。
    3. 至少包含 1 個 ASCII 小寫英文字母（a-z）。
    4. 至少包含 1 個 ASCII 數字（0-9）。
    5. 其他字元允許出現並計入長度。
    """
    if len(password) < 9:
        return False

    has_upper = any("A" <= ch <= "Z" for ch in password)
    has_lower = any("a" <= ch <= "z" for ch in password)
    has_digit = any("0" <= ch <= "9" for ch in password)

    return has_upper and has_lower and has_digit
