from datetime import datetime, timezone

from flask import Blueprint, g, request, url_for
from sqlalchemy import func, select
from werkzeug.exceptions import BadRequest, NotFound

from .models import Category, Note

api = Blueprint("api", __name__)


def payload(fields):
    data = request.get_json()
    if not isinstance(data, dict) or not data or data.keys() - fields:
        raise BadRequest("Нужен непустой JSON-объект с известными полями.")
    return data


def clean(value, limit, required=True):
    if not isinstance(value, str) or len(value) > limit or "\x00" in value:
        raise BadRequest(f"Ожидается строка длиной до {limit} символов.")
    if required and not value.strip():
        raise BadRequest("Обязательное поле пустое.")
    return value.strip() if required else value


def number(value, maximum=2147483647):
    if isinstance(value, str) and value.isascii() and value.isdigit() and len(value) <= 10:
        value = int(value)
    if type(value) is not int or not 1 <= value <= maximum:
        raise BadRequest(f"Укажите целое число от 1 до {maximum}.")
    return value


def owned(model, item_id):
    obj = g.db.scalar(select(model).where(model.id == number(item_id), model.owner == g.owner))
    if obj is None:
        raise NotFound("Запись не найдена.")
    return obj


@api.get("/categories")
def categories():
    query = select(Category).where(Category.owner == g.owner).order_by(Category.id)
    return {"items": [c.json() for c in g.db.scalars(query)]}


@api.post("/categories")
def add_category():
    name = clean(payload({"name"}).get("name"), 60)
    category = Category(name=name, normalized=name.casefold(), owner=g.owner)
    g.db.add(category)
    g.db.commit()
    return category.json(), 201


@api.delete("/categories/<int:item_id>")
def remove_category(item_id):
    g.db.delete(owned(Category, item_id))
    g.db.commit()
    return "", 204


@api.get("/notes")
def list_notes():
    args = request.args
    if args.keys() - {"q", "page", "per_page", "category_id", "pinned"}:
        raise BadRequest("Неизвестный параметр запроса.")
    page = number(args.get("page", 1), 1000000)
    size = number(args.get("per_page", 10), 50)
    filters = [Note.owner == g.owner]
    if "category_id" in args:
        filters.append(Note.category_id == number(args["category_id"]))
    if "pinned" in args:
        if args["pinned"] not in ("true", "false"):
            raise BadRequest("Допустимы true или false.")
        filters.append(Note.pinned == (args["pinned"] == "true"))
    q = clean(args.get("q", ""), 120, False).strip().casefold()
    if q:
        filters.append(Note.searchable.contains(q, autoescape=True))
    total = g.db.scalar(select(func.count()).select_from(Note).where(*filters))
    query = (select(Note).where(*filters)
             .order_by(Note.pinned.desc(), Note.updated_at.desc(), Note.id.desc())
             .offset((page - 1) * size).limit(size))
    return {"items": [n.json() for n in g.db.scalars(query)],
            "page": page, "per_page": size, "total": total,
            "pages": (total + size - 1) // size}


def save(note):
    data = payload({"title", "body", "pinned", "category_id"})
    if note.id is None or "title" in data:
        note.title = clean(data.get("title"), 120)
    if "body" in data:
        note.body = clean(data["body"], 10000, False)
    if "pinned" in data:
        if type(data["pinned"]) is not bool:
            raise BadRequest("Поле pinned должно быть логическим.")
        note.pinned = data["pinned"]
    if "category_id" in data:
        key = data["category_id"]
        if key is not None and type(key) is not int:
            raise BadRequest("category_id должен быть целым числом или null.")
        with g.db.no_autoflush:
            note.category = None if key is None else owned(Category, key)
    note.searchable = (note.title + "\n" + (note.body or "")).casefold()
    note.updated_at = datetime.now(timezone.utc).isoformat(timespec="microseconds")
    g.db.add(note)
    g.db.commit()
    return note.json()


@api.post("/notes")
def create_note():
    data = save(Note(owner=g.owner))
    return data, 201, {"Location": url_for("api.get_note", item_id=data["id"])}


@api.get("/notes/<int:item_id>")
def get_note(item_id):
    return owned(Note, item_id).json()


@api.patch("/notes/<int:item_id>")
def edit_note(item_id):
    return save(owned(Note, item_id))


@api.delete("/notes/<int:item_id>")
def delete_note(item_id):
    g.db.delete(owned(Note, item_id))
    g.db.commit()
    return "", 204
