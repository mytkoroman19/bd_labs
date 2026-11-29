from ..dao import FlightConnectionDAO, FlightDAO


class FlightConnectionService:
    """M:N flights <-> flights: з якого рейсу на які можна зробити пересадку."""
    dao = FlightConnectionDAO()
    flight_dao = FlightDAO()

    def connections_of_flight(self, flight_id):
        flight = self.flight_dao.find_by_id(flight_id)
        if not flight:
            return None
        dto = flight.to_dto()
        dto["connections"] = [{**f.to_dto(), "is_protected": bool(p)} for f, p in self.dao.outbound_of(flight_id)]
        return dto

    def add(self, flight_id, data):
        if not isinstance(data, dict) or "outbound_flight_id" not in data:
            raise ValueError("Field 'outbound_flight_id' is required")
        outbound_id = data["outbound_flight_id"]
        if isinstance(outbound_id, bool) or not isinstance(outbound_id, int):
            raise ValueError("Field 'outbound_flight_id' must be an integer")
        if outbound_id == flight_id:
            raise ValueError("A flight cannot connect to itself")
        is_protected = data.get("is_protected", False)
        if not isinstance(is_protected, bool):
            raise ValueError("Field 'is_protected' must be true or false")
        inbound = self.flight_dao.find_by_id(flight_id)
        outbound = self.flight_dao.find_by_id(outbound_id)
        if not inbound or not outbound:
            return None
        if inbound.arrival_airport_id != outbound.departure_airport_id:
            raise ValueError("Outbound flight must depart from the airport where the inbound flight arrives")
        if outbound.departure_time <= inbound.arrival_time:
            raise ValueError("Outbound flight must depart after the inbound flight arrives")
        link = self.dao.find_link(flight_id, outbound_id)
        if link:
            self.dao.update(link, is_protected=is_protected)
        else:
            self.dao.create(inbound_flight_id=flight_id, outbound_flight_id=outbound_id, is_protected=is_protected)
        return self.connections_of_flight(flight_id)

    def remove(self, flight_id, outbound_id):
        link = self.dao.find_link(flight_id, outbound_id)
        if not link:
            return False
        self.dao.delete(link)
        return True
