"""Тесты scripts/update_downloads.py. Запуск: python3 -m unittest discover -s scripts -p "test_*.py" """
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import update_downloads as ud  # noqa: E402


class SumDownloads(unittest.TestCase):
    def test_nightly_release_not_counted(self):
        """Ночную сборку перезаливают каждую ночь: её скачивания обнуляются и не должны дёргать общий счётчик."""
        def fake_pages(url, token=None):
            return [{"tag_name": "v8.1.0", "prerelease": False, "assets": [{"download_count": 10}]},
                    {"tag_name": "nightly", "prerelease": True, "assets": [{"download_count": 999}]}]
        old = ud.get_all_pages
        ud.get_all_pages = fake_pages
        try:
            total, errors = ud.sum_downloads(repo_list=["Ryzhenka"])
        finally:
            ud.get_all_pages = old
        self.assertEqual((total, errors), (10, []))


if __name__ == "__main__":
    unittest.main()
