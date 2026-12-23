# SheetFlow

Откройте **demo.html** без установки. В поставке № 184 из 14 артикулов пять требуют проверки. По однозначно сопоставленным позициям разница составляет −8 400 ₽. Доступны фильтры, поиск и полный отчёт Excel. Для сверки собственных файлов запустите приложение ниже.

Open **demo.html** offline to filter the sample shipment and export the complete reconciliation workbook. The live app also builds this view at /demo from demo_a.csv and demo_b.csv.

Сверка поставок и счетов в браузере. Python 3.12. Выполните в каталоге проекта / Run inside the project directory:

```sh
python -m pip install -r requirements.txt
python -m unittest
python app.py
```

**Демо**. Выберите A.csv и B.csv, оставьте порядок полей, нажмите «Сверить». В семи строках отчёта ключ 001 совпадает, у 002 разница +1 и +90, обе записи 003 требуют проверки. Скачайте Excel. Остановка сервера через Ctrl+C.

app.py запускает локальный сервер на 127.0.0.1. sheetflow.py читает CSV (UTF-8 или Windows-1251) и первый лист XLSX, группирует строки в памяти, считает B − A по уникальному ключу и возвращает XLSX. До 10 МБ на файл. Используйте текстовые артикулы для сохранения нулей и пересчитанные книги для формул. Номера записей учитывают заголовок и пропускают пустые строки. Повторы выводятся рядом для проверки, без вычисления разницы.

## English

Compare delivery and invoice exports locally. Select A.csv and B.csv, keep the default key, quantity and amount columns, then click Сверить. Expect seven rows, including a +90 difference on 002 and duplicate warnings on 003. Download the workbook with Скачать Excel. The loopback server processes data in memory using pandas and openpyxl. First worksheet only, cached formula values, 10 MB per input. Store IDs as text. Stop with Ctrl+C.
