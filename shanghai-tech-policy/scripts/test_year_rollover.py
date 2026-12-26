"""年度边界回归测试：python3 scripts/test_year_rollover.py（无需联网）。"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from update import candidate_years


class YearRolloverTest(unittest.TestCase):
    before = datetime(2026, 12, 31, 15, 59, 59, tzinfo=timezone.utc)
    after = datetime(2026, 12, 31, 16, 0, 0, tzinfo=timezone.utc)

    def test_shanghai_year_boundary(self):
        self.assertEqual(candidate_years(self.before), "2020,2021,2022,2023,2024,2025,2026")
        self.assertEqual(candidate_years(self.after), "2020,2021,2022,2023,2024,2025,2026,2027")

    def test_real_candidate_builder(self):
        # 使用真实候选集构建脚本，但仅操作临时目录中的虚构数据。
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            scripts = root / "scripts"
            raw = root / "data" / "raw"
            scripts.mkdir()
            raw.mkdir(parents=True)
            builder = scripts / "build_candidates.py"
            shutil.copy2(Path(__file__).with_name(builder.name), builder)
            raw_data = {
                "source": "测试",
                "items": [
                    {"title": "上海科技创新券申报通知",
                     "date": f"{year}-01-04",
                     "url": f"https://example.invalid/{year}"}
                    for year in (2019, 2020, 2026, 2027, 2028)
                ],
            }
            (raw / "list_test.json").write_text(
                json.dumps(raw_data, ensure_ascii=False), encoding="utf-8"
            )

            def retained(years):
                subprocess.run(
                    [sys.executable, str(builder), years],
                    check=True, capture_output=True, text=True,
                )
                return {r["year"] for r in json.loads(
                    (root / "data" / "candidates_tech.json").read_text(encoding="utf-8")
                )}

            self.assertEqual(retained(candidate_years(self.before)), {"2020", "2026"})
            self.assertEqual(retained(candidate_years(self.after)), {"2020", "2026", "2027"})


if __name__ == "__main__":
    unittest.main()
