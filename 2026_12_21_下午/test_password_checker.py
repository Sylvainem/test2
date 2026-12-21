import unittest

from password_checker import check_password


class TestCheckPassword(unittest.TestCase):
    def test_exact_9_chars_valid(self) -> None:
        self.assertTrue(check_password("Abcdef123"))

    def test_more_than_9_chars_valid(self) -> None:
        self.assertTrue(check_password("Abcdef1234"))

    def test_shorter_than_9_chars(self) -> None:
        self.assertFalse(check_password("Abcdef12"))

    def test_empty_string(self) -> None:
        self.assertFalse(check_password(""))

    def test_missing_uppercase(self) -> None:
        self.assertFalse(check_password("abcdef123"))

    def test_missing_lowercase(self) -> None:
        self.assertFalse(check_password("ABCDEF123"))

    def test_missing_digit(self) -> None:
        self.assertFalse(check_password("Abcdefghi"))

    def test_other_char_counts_toward_length_valid(self) -> None:
        self.assertTrue(check_password("Abcdef12!"))

    def test_other_char_missing_uppercase(self) -> None:
        self.assertFalse(check_password("abcdef12!"))

    def test_other_char_missing_lowercase(self) -> None:
        self.assertFalse(check_password("ABCDEF12!"))

    def test_other_char_missing_digit(self) -> None:
        self.assertFalse(check_password("Abcdefgh!"))

    def test_fullwidth_uppercase_not_ascii(self) -> None:
        self.assertFalse(check_password("Ａbcdef123"))

    def test_fullwidth_lowercase_not_ascii(self) -> None:
        self.assertFalse(check_password("ABCDEFGHａ1"))

    def test_fullwidth_digit_not_ascii(self) -> None:
        self.assertFalse(check_password("Abcdefgh１"))


if __name__ == "__main__":
    unittest.main()
