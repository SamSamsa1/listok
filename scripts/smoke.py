"""Проверка всех HTTP-запросов коллекции без Postman."""
import json
import re
import secrets
import sys
import urllib.error
import urllib.request
from pathlib import Path

path = Path(__file__).parents[1] / "postman" / "notes.postman_collection.json"
collection = json.loads(path.read_text(encoding="utf-8"))
values = {"baseUrl": sys.argv[1].rstrip("/") if len(sys.argv)>1 else "http://127.0.0.1:5000",
          "key": secrets.token_hex(16)}


def expand(s):
    return re.sub(r"\{\{(\w+)\}\}", lambda m: values[m[1]], s)


for item in collection["item"]:
    req = item["request"]
    headers = {h["key"]:expand(h["value"]) for h in req["header"]}
    body = expand(req["body"]["raw"]).encode() if "body" in req else None
    request = urllib.request.Request(expand(req["url"]), body, headers, method=req["method"])
    try:
        response = urllib.request.urlopen(request, timeout=15)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        code = response.status
        data = response.read()
        result = json.loads(data) if data else None
    expected = int(re.search(r"status\((\d+)\)",item["event"][-1]["script"]["exec"][0])[1])
    print(code, item["name"])
    if code != expected:
        raise RuntimeError(result)
    if code == 201:
        values["categoryId" if req["url"].endswith("categories") else "noteId"] = str(result["id"])
    if "?" in req["url"] and result["total"] != 1:
        raise RuntimeError("Неверное количество записей")
