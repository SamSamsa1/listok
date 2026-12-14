import pytest

NOTES = "/api/notes"
CATS = "/api/categories"


def test_home(client):
    assert "Листок" in client.get("/").get_data(as_text=True)
    assert client.get("/static/app.js").status_code == 200
    assert client.get("/static/style.css").status_code == 200
    assert client.get("/health").json == {"status": "ok"}


def test_crud(client):
    res = client.post(NOTES, json={"title": "  План  ", "body": "Встреча"})
    assert res.status_code == 201
    url = res.headers["Location"]
    assert client.get(url).json["title"] == "План"
    changed = client.patch(url, json={"pinned": True, "body": "В пятницу"}).json
    assert changed["pinned"] and changed["title"] == "План"
    assert client.get(url).json["body"] == "В пятницу"
    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404
    assert client.delete(url).status_code == 404


def test_category(client):
    cat = client.post(CATS, json={"name": "Учёба"}).json
    assert client.post(CATS, json={"name": " УЧЁБА "}).status_code == 409
    assert client.get(CATS).json["items"] == [cat]
    key = cat["id"]
    url = CATS + "/" + str(key)
    note = client.post(NOTES, json={"title": "Лекция", "category_id": key})
    assert note.json["category"] == "Учёба"
    client.post(NOTES, json={"title": "Другое"})
    assert client.get(f"{NOTES}?category_id={key}").json["items"] == [note.json]
    assert client.delete(url).status_code == 409
    assert client.patch(note.headers["Location"], json={"category_id": None}).json["category"] is None
    assert client.delete(url).status_code == 204
    assert client.post(NOTES, json={"title": "A", "category_id": key}).status_code == 404


def test_search(client):
    client.post(NOTES, json={"title": "Алгебра", "body": "Готово 50%"})
    client.post(NOTES, json={"title": "Анализ"})
    for word in ("АЛГЕБРА", "тово", "%"):
        assert client.get(NOTES, query_string={"q": word}).json["total"] == 1
    assert client.get(NOTES+"?q=_").json["total"] == 0


def test_pagination(client):
    for i in range(5):
        client.post(NOTES, json={"title": str(i), "pinned": i == 0})
    pages = [client.get(f"{NOTES}?per_page=2&page={i}").json for i in range(1, 5)]
    assert [len(p["items"]) for p in pages] == [2, 2, 1, 0]
    assert pages[0]["pages"] == 3 and pages[0]["total"] == 5
    assert pages[0]["items"][0]["title"] == "0"
    assert len({n["id"] for p in pages for n in p["items"]}) == 5
    assert client.get(NOTES+"?pinned=true").json["total"] == 1
    assert client.get(NOTES+"?pinned=false").json["total"] == 4


def test_privacy(client, app):
    other = app.test_client()
    assert other.get(NOTES).status_code == 401
    other.environ_base["HTTP_AUTHORIZATION"] = "Bearer " + "b" * 32
    note = client.post(NOTES, json={"title": "Личное"})
    url = note.headers["Location"]
    cat = client.post(CATS, json={"name": "Личное"}).json
    assert all(n["id"] != note.json["id"] for n in other.get(NOTES).json["items"])
    assert other.get(url).status_code == 404
    assert other.patch(url,json={"title":"X"}).status_code == 404
    assert other.delete(url).status_code == 404
    assert other.post(NOTES,json={"title":"X","category_id":cat["id"]}).status_code == 404


@pytest.mark.parametrize("data", [{}, [], {"body":"x"}, {"title":" "}, {"title":"X"*121},
    {"title":4}, {"title":"X","pinned":1}, {"title":"A","category_id":True},
    {"title":"A","body":"x"*10001}, {"title":"X","bad":2}, {"title":"a\\b\x00"}])
def test_bad_input(client, data):
    result = client.post(NOTES, json=data)
    assert result.status_code == 400
    assert result.json["error"] and client.get(NOTES).json["total"] == 0


@pytest.mark.parametrize("arg", ["page=0","page=1.5","page=-1","per_page=51",
                                 "category_id=x","pinned=1","wrong=1"])
def test_query_validation(client, arg):
    assert client.get(NOTES+"?"+arg).status_code == 400


def test_invalid_patch_is_atomic(client):
    url = client.post(NOTES,json={"title":"A"}).headers["Location"]
    assert client.patch(url,json={"title":"B","pinned":"no"}).status_code == 400
    assert client.get(url).json["title"] == "A"


def test_http_errors(client):
    assert client.post(NOTES, data="hello").status_code == 415
    assert client.post(NOTES, data="{", content_type="application/json").status_code == 400
    assert client.post(NOTES, json={"title":"a"*70000}).status_code == 413
    res = client.put(NOTES)
    assert res.status_code == 405 and res.is_json and "POST" in res.headers["Allow"]


def test_cors(app):
    http = app.test_client()
    origin = "https://frontend.example"
    result = http.options(NOTES, headers={"Origin": origin, "Access-Control-Request-Method":"POST"})
    assert result.headers["Access-Control-Allow-Origin"] == origin
    assert "Authorization" in result.headers["Access-Control-Allow-Headers"]
    res = http.options(NOTES, headers={"Origin":"https://other.example"})
    assert "Access-Control-Allow-Origin" not in res.headers
