import csv
import io
from decimal import Decimal, InvalidOperation
from pathlib import Path
from zipfile import ZipFile

import openpyxl
import pandas as pd


def read(name, data):
    if len(data) > 10_000_000:
        raise ValueError("Лимит файла 10 МБ")
    ext = Path(name).suffix.lower()
    if ext == ".xlsx":
        with ZipFile(io.BytesIO(data)) as archive:
            if sum(item.file_size for item in archive.infolist()) > 60_000_000:
                raise ValueError("Слишком большая книга")
        book = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
        try:
            rows = list(book.worksheets[0].values)
        finally:
            book.close()
    elif ext == ".csv":
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = data.decode("cp1251")
        header = text.splitlines()[0] if text else ""
        delimiter = csv.Sniffer().sniff(header, delimiters=";,\t").delimiter
        rows = list(csv.reader(io.StringIO(text), delimiter=delimiter, strict=True))
    else:
        raise ValueError("Нужен CSV или XLSX")
    if len(rows) < 2:
        raise ValueError("Нет строк данных")
    columns = [str(x or "").strip() for x in rows[0]]
    if "" in columns or len(set(columns)) != len(columns):
        raise ValueError("Заголовки должны быть заполнены и уникальны")
    records = [r for r in rows[1:] if any(str(x).strip() for x in r if x is not None)]
    if not records or any(len(r) != len(columns) for r in records):
        raise ValueError("Проверьте количество полей и строки данных")
    return pd.DataFrame(records, columns=columns, dtype=object)


def number(value):
    try:
        n = Decimal("".join(str(value).split()).replace(",", "."))
        if n.is_finite() and (not n or -12 <= n.adjusted() <= 14) and len(n.as_tuple().digits) <= 15:
            return n
    except InvalidOperation:
        pass
    return None


def compare(left, right):
    groups = {}
    for side, frame in enumerate((left, right)):
        if len(set(frame.columns)) != 3 or len(frame.columns) != 3:
            raise ValueError("Выберите три разных поля")
        for line, (key, qty, cost) in enumerate(frame.itertuples(index=False, name=None), 2):
            key = "" if key is None else str(key).strip()
            group = groups.setdefault(key or (side, line), [[], []])
            group[side].append((line, qty, cost))
    result = []
    for key, (a, b) in groups.items():
        errors = []
        if not isinstance(key, str):
            errors.append("Пустой ключ")
            key = ""
        elif not a or not b:
            errors.append("Только A" if a else "Только B")
        if len(a) > 1 or len(b) > 1:
            errors.append("Дубликат")
        if any(number(v) is None for row in a + b for v in row[1:]):
            errors.append("Проверьте числа")
        delta = [None, None]
        if not errors:
            delta = [number(b[0][i]) - number(a[0][i]) for i in (1, 2)]
            if any(delta):
                errors.append("Расхождение")
        for i in range(max(len(a), len(b))):
            fields = [v for group in (a, b) for v in (group[i] if i < len(group) else (None,)*3)]
            result.append([key, ", ".join(errors) or "Совпадает", *fields, *delta])
    return result


def export(rows):
    book = openpyxl.Workbook()
    sheet = book.active
    sheet.title = "Сверка"
    sheet.append(["Ключ", "Статус", "Запись A", "Кол-во A", "Стоимость A",
                  "Запись B", "Кол-во B", "Стоимость B", "Δ кол-ва B−A", "Δ стоимости B−A"])
    for index, row in enumerate(rows, 2):
        sheet.append(row)
        for column_index in range(1, 11):
            cell = sheet.cell(index, column_index)
            if isinstance(cell.value, str):
                cell.data_type = "s"
    sheet.auto_filter.ref = sheet.dimensions
    sheet.freeze_panes = "C2"
    for column in sheet.columns:
        sheet.column_dimensions[column[0].column_letter].width = 38 if column[0].column == 2 else 19
    output = io.BytesIO()
    book.save(output)
    return output.getvalue()
