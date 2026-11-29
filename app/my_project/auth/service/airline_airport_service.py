from datetime import date

from ..dao import AirlineBaseAirportDAO, AirlineDAO, AirportDAO


class AirlineAirportService:
    """M:N: авіакомпанії <-> аеропорти (стикувальна таблиця airline_base_airports)."""
    dao = AirlineBaseAirportDAO()
    airline_dao = AirlineDAO()
    airport_dao = AirportDAO()

    @staticmethod
    def _link_fields(is_hub, since):
        return {"is_hub": bool(is_hub), "since_date": since.isoformat() if since else None}

    def airports_of_airline(self, airline_id):
        airline = self.airline_dao.find_by_id(airline_id)
        if not airline:
            return None
        dto = airline.to_dto()
        dto["base_airports"] = [{**a.to_dto(), **self._link_fields(hub, since)}
                                for a, hub, since in self.dao.airports_of_airline(airline_id)]
        return dto

    def airlines_of_airport(self, airport_id):
        airport = self.airport_dao.find_by_id(airport_id)
        if not airport:
            return None
        dto = airport.to_dto()
        dto["airlines"] = [{**a.to_dto(), **self._link_fields(hub, since)}
                           for a, hub, since in self.dao.airlines_of_airport(airport_id)]
        return dto

    def all_airlines_with_airports(self):
        return [self.airports_of_airline(a.airline_id) for a in self.airline_dao.find_all()]

    def all_airports_with_airlines(self):
        return [self.airlines_of_airport(a.airport_id) for a in self.airport_dao.find_all()]

    def add(self, airline_id, data):
        if not isinstance(data, dict) or "airport_id" not in data:
            raise ValueError("Field 'airport_id' is required")
        airport_id = data["airport_id"]
        if isinstance(airport_id, bool) or not isinstance(airport_id, int):
            raise ValueError("Field 'airport_id' must be an integer")
        is_hub = data.get("is_hub", False)
        if not isinstance(is_hub, bool):
            raise ValueError("Field 'is_hub' must be true or false")
        since = data.get("since_date")
        if since is not None:
            try:
                since = date.fromisoformat(since)
            except (TypeError, ValueError):
                raise ValueError("Field 'since_date' must be an ISO date string")
        if not self.airline_dao.find_by_id(airline_id) or not self.airport_dao.find_by_id(airport_id):
            return None
        link = self.dao.find_link(airline_id, airport_id)
        if link:
            self.dao.update(link, is_hub=is_hub, since_date=since)
        else:
            self.dao.create(airline_id=airline_id, airport_id=airport_id, is_hub=is_hub, since_date=since)
        return self.airports_of_airline(airline_id)

    def remove(self, airline_id, airport_id):
        link = self.dao.find_link(airline_id, airport_id)
        if not link:
            return False
        self.dao.delete(link)
        return True
