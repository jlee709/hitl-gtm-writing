"""Local baseline page: python3 hitl ui. Serves hitl/baseline.html and saves answers to rep-input/."""

import json
import re
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from hitl.cli import MIN_WORDS, baseline_files
from hitl.rules import RULES_PATH
from hitl.text import read_doc

PAGE = Path(__file__).with_name("baseline.html")
PROMPTS = RULES_PATH.with_name("prompts.md")


def prompts() -> list[dict]:
    found = re.findall(r"^## (\d)\. (.+?)\n\n(.+?)(?=\n\n|\Z)", PROMPTS.read_text(), re.M | re.S)
    return [{"n": int(n), "title": t.strip(), "text": " ".join(body.split())} for n, t, body in found]


def state(root: Path) -> dict:
    answers = {m: {} for m in MIN_WORDS}
    for mode in MIN_WORDS:
        for r in baseline_files(root, mode):
            if r["file"]:
                meta, body = read_doc(r["file"])
                answers[mode][r["prompt"]] = {"text": body, "tool": meta.get("tool", ""), "words": r["words"], "problems": r["problems"], "file": r["file"]}
    return {"prompts": prompts(), "min": MIN_WORDS, "answers": answers}


def save(root: Path, data: dict) -> dict:
    mode, n, text = data["mode"], int(data["prompt"]), data["text"].strip()
    if mode not in MIN_WORDS or not 1 <= n <= 5 or not text:
        raise ValueError("bad answer")
    tool = re.sub(r"[^\w .-]", "", str(data.get("tool", "")))[:40] or "none"
    path = root / "rep-input" / mode / f"0{n}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    for old in path.parent.glob(f"0{n}*.md"):
        old.unlink()
    path.write_text(f"---\nprompt: {n}\nmode: {mode}\ntool: {tool}\n---\n{text}\n", encoding="utf-8")
    return state(root)["answers"][mode][n]


def serve(root: Path, port: int = 8765, open_browser: bool = True) -> None:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def reply(self, body: bytes, kind: str = "application/json", code: int = 200) -> None:
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/api/state":
                return self.reply(json.dumps(state(root)).encode())
            self.reply(PAGE.read_bytes(), "text/html; charset=utf-8")

        def do_POST(self):
            if self.path == "/api/done":
                self.reply(b"{}")
                return threading.Thread(target=server.shutdown).start()
            try:
                data = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 200_000)) or b"{}")
                self.reply(json.dumps(save(root, data)).encode())
            except (KeyError, ValueError) as e:
                self.reply(json.dumps({"error": str(e)}).encode(), code=400)

    try:
        server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    except OSError:
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    url = f"http://127.0.0.1:{server.server_address[1]}"
    print(f"Baseline page: {url}\nKeep this running. It stops when you click Finish on the page.", flush=True)
    if open_browser:
        webbrowser.open(url)
    server.serve_forever()
