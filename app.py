import base64
import json
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from sheetflow import compare, export, read


def process(payload):
    frames = [read(item["name"], base64.b64decode(item["data"], validate=True))
              for item in payload["files"]]
    if len(frames) != 2:
        raise ValueError("Нужны два файла")
    if "columns" not in payload:
        return [list(frame.columns) for frame in frames]
    rows = compare(*(frame[cols] for frame, cols in zip(frames, payload["columns"])))
    return {"preview": rows[:100], "count": len(rows),
            "report": base64.b64encode(export(rows)).decode()}


def demo():
    root = Path(__file__).parent
    files = [{"name": name, "data": base64.b64encode((root / name).read_bytes()).decode()}
             for name in ("demo_a.csv", "demo_b.csv")]
    result = process({"files": files, "columns": process({"files": files})})
    template = (root / "report.html").read_text(encoding="utf-8")
    return template.replace("__RESULT__", json.dumps(result, default=str).replace("<", "\\u003c"))


class Handler(BaseHTTPRequestHandler):
    def reply(self, body, mime, status=200):
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/demo":
            return self.reply(demo().encode(), "text/html")
        if self.path != "/":
            return self.send_error(404)
        self.reply(Path(__file__).with_name("index.html").read_bytes(), "text/html")

    def do_POST(self):
        if self.headers.get("Origin") != f"http://127.0.0.1:{self.server.server_port}":
            return self.send_error(403)
        try:
            length = int(self.headers["Content-Length"])
            if not 0 < length < 28_000_000:
                raise ValueError("Проверьте размер файлов")
            result = process(json.loads(self.rfile.read(length)))
            self.reply(json.dumps(result, default=str).encode(), "application/json")
        except Exception as error:
            message = str(error) if isinstance(error, ValueError) else "Проверьте формат и заголовки таблиц"
            self.reply(json.dumps(message).encode(), "application/json", 400)


if __name__ == "__main__":
    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        url = f"http://127.0.0.1:{server.server_port}"
        print(url, flush=True)
        webbrowser.open(url)
        server.serve_forever()
