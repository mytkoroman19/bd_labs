from datetime import date

from ..dao import ProcedureDAO

STATS = ("MAX", "MIN", "SUM", "AVG")


def _obj(data):
    if not isinstance(data, dict):
        raise ValueError("JSON object expected")
    return data


def _text(data, key):
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Field '{key}' is required")
    return value.strip()


class ProcedureService:
    """Виклик збережених процедур з валідацією вхідних параметрів."""
    dao = ProcedureDAO()

    # 2.a  CALL sp_insert_aircraft_model(manufacturer, model_name, seat_capacity)
    def insert_aircraft_model(self, data):
        data = _obj(data)
        manufacturer, model_name = _text(data, "manufacturer"), _text(data, "model_name")
        capacity = data.get("seat_capacity")
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity <= 0:
            raise ValueError("Field 'seat_capacity' must be a positive integer")
        rows = self.dao.call("sp_insert_aircraft_model", (manufacturer, model_name, capacity))
        return rows[0] if rows else None

    # 2.b  CALL sp_add_airline_base_airport(airline_name, airport_name, is_hub, since_date)
    def add_airline_airport(self, data):
        data = _obj(data)
        airline, airport = _text(data, "airline_name"), _text(data, "airport_name")
        is_hub = data.get("is_hub", False)
        if not isinstance(is_hub, bool):
            raise ValueError("Field 'is_hub' must be true or false")
        since = data.get("since_date")
        if since is not None:
            try:
                since = date.fromisoformat(since)
            except (TypeError, ValueError):
                raise ValueError("Field 'since_date' must be an ISO date string")
        rows = self.dao.call("sp_add_airline_base_airport", (airline, airport, is_hub, since))
        return rows[0] if rows else None

    # 2.c  CALL sp_insert_noname_batch()
    def insert_noname_batch(self):
        return self.dao.call("sp_insert_noname_batch")

    # 2.d  CALL sp_flight_price_stat(stat) -> SELECT fn_flight_price_stat(stat)
    def price_stat(self, stat):
        stat = (stat or "").upper()
        if stat not in STATS:
            raise ValueError("Parameter 'stat' must be one of: " + ", ".join(STATS))
        rows = self.dao.call("sp_flight_price_stat", (stat,))
        return rows[0] if rows else None

    # 2.e (i)  CALL sp_split_airlines_random()  (курсор)
    def split_airlines_randomly(self):
        rows = self.dao.call("sp_split_airlines_random")
        return rows[0] if rows else None
