import base64
import io
import unittest
from pathlib import Path
import openpyxl
from app import process
from sheetflow import read, export

class Flow(unittest.TestCase):
    def test_roundtrip(self):
        files = [{"name": name, "data": base64.b64encode(Path(name).read_bytes()).decode()}
                 for name in ("A.csv", "B.csv")]
        headers = process({"files": files})
        result = process({"files": files, "columns": headers})
        self.assertEqual([r[1] for r in result["preview"]],
                         ["Совпадает", "Расхождение", "Дубликат", "Дубликат",
                          "Только A", "Проверьте числа", "Только B"])
        data = base64.b64decode(result["report"])
        self.assertEqual(read("report.xlsx", data).iloc[1, 9], 90)
        self.assertEqual(result["preview"][0][0], "001")

    def test_invalid(self):
        for name, data in [("bad.csv", b"a;b;c\n1;2"), ("bad.csv", b"a;a;c\n1;2;3"), ("bad.xls", b"")]:
            with self.assertRaises(ValueError):
                read(name, data)

    def test_literal(self):
        book = openpyxl.load_workbook(io.BytesIO(export([["=1+1"]])))
        self.assertEqual(book.active["A2"].data_type, "s")
