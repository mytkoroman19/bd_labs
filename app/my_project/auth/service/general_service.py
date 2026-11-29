from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from sqlalchemy import Boolean, Date, DateTime, Enum, Integer, Numeric, SmallInteger, String


class GeneralService:
    """Базова бізнес-логіка: валідація, CRUD, вибірки зі сторони зв'язку 1:M (M:1)."""
    dao = None
    children = {}  # назва -> (DAO дочірньої таблиці, ім'я зовнішнього ключа)
    readonly = {"created_at"}

    # ---------- валідація ----------
    def _writable(self):
        return {c.name: c for c in self.dao.model.__table__.columns
                if not c.primary_key and c.name not in self.readonly}

    def _convert(self, key, col, value):
        if isinstance(col.type, Enum):
            if value not in col.type.enums:
                raise ValueError(f"Field '{key}' must be one of: {', '.join(col.type.enums)}")
        elif isinstance(col.type, (Date, DateTime)):
            try:
                parse = date.fromisoformat if isinstance(col.type, Date) else datetime.fromisoformat
                return parse(value)
            except (TypeError, ValueError):
                raise ValueError(f"Field '{key}' must be an ISO date string")
        elif isinstance(col.type, Boolean):
            if not isinstance(value, bool):
                raise ValueError(f"Field '{key}' must be true or false")
        elif isinstance(col.type, (Integer, SmallInteger)):
            if isinstance(value, bool) or not isinstance(value, int):
                raise ValueError(f"Field '{key}' must be an integer")
        elif isinstance(col.type, Numeric):
            try:
                return Decimal(str(value))
            except (InvalidOperation, ValueError):
                raise ValueError(f"Field '{key}' must be a number")
        elif isinstance(col.type, String):
            if not isinstance(value, str):
                raise ValueError(f"Field '{key}' must be a string")
            if col.type.length and len(value) > col.type.length:
                raise ValueError(f"Field '{key}' must be at most {col.type.length} characters")
        return value

    def _clean(self, data, partial):
        if not isinstance(data, dict):
            raise ValueError("JSON object expected")
        cols = self._writable()
        unknown = sorted(set(data) - set(cols))
        if unknown:
            raise ValueError("Unknown fields: " + ", ".join(unknown))
        if not partial:
            missing = [n for n, c in cols.items()
                       if not c.nullable and c.default is None and c.server_default is None and n not in data]
            if missing:
                raise ValueError("Required fields: " + ", ".join(missing))
        clean = {}
        for key, value in data.items():
            col = cols[key]
            if value is None:
                if not col.nullable:
                    raise ValueError(f"Field '{key}' cannot be null")
                clean[key] = None
            else:
                clean[key] = self._convert(key, col, value)
        return clean

    def validate(self, values):
        """Додаткові бізнес-правила (перевизначається в нащадках)."""

    def prepare(self, data):
        """Перетворення вхідних даних до валідації (перевизначається в нащадках)."""
        return data

    # ---------- CRUD ----------
    def get_all(self):
        return [o.to_dto() for o in self.dao.find_all()]

    def get_one(self, obj_id):
        obj = self.dao.find_by_id(obj_id)
        return obj.to_dto() if obj else None

    def create(self, data):
        clean = self._clean(self.prepare(data), partial=False)
        self.validate(clean)
        return self.dao.create(**clean).to_dto()

    def update(self, obj_id, data):
        obj = self.dao.find_by_id(obj_id)
        if not obj:
            return None
        clean = self._clean(self.prepare(data), partial=True)
        current = {c.name: getattr(obj, c.name) for c in obj.__table__.columns}
        self.validate({**current, **clean})
        return self.dao.update(obj, **clean).to_dto()

    def delete(self, obj_id):
        obj = self.dao.find_by_id(obj_id)
        if not obj:
            return False
        self.dao.delete(obj)
        return True

    # ---------- M:1 (для батьківського запису - всі дочірні) ----------
    def get_with(self, obj_id, key):
        parent = self.dao.find_by_id(obj_id)
        if not parent:
            return None
        child_dao, fk = self.children[key]
        dto = parent.to_dto()
        dto[key] = [c.to_dto() for c in child_dao.find_by(**{fk: obj_id})]
        return dto

    def get_all_with(self, key):
        pk = list(self.dao.model.__table__.primary_key.columns)[0].name
        return [self.get_with(getattr(p, pk), key) for p in self.dao.find_all()]
