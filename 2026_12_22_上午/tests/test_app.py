"""Streamlit 介面自動化測試（使用 st.testing.v1.AppTest）。"""
from pathlib import Path
import sys

from streamlit.testing.v1 import AppTest

APP_DIR = Path(__file__).resolve().parent.parent
APP_PATH = str(APP_DIR / "app.py")

if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

import ensemble_core as ec  # noqa: E402


def test_app_loads_without_exception():
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()
    assert not at.exception, f"app.py 載入時發生例外：{at.exception}"
    assert len(at.title) >= 1


def test_switch_all_datasets_without_error():
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()
    assert not at.exception

    dataset_select = at.sidebar.selectbox[0]
    for ds_label in ec.CLASSIC_DATASETS:
        dataset_select.select(ds_label)
        at.run()
        assert not at.exception, f"切換至資料集「{ds_label}」時發生例外：{at.exception}"
