from ..dao import FlightDAO, BaggageAllowanceDAO, TicketDAO
from .general_service import GeneralService


class FlightService(GeneralService):
    dao = FlightDAO()
    children = {"baggage": (BaggageAllowanceDAO(), "flight_id"), "tickets": (TicketDAO(), "flight_id")}

    def validate(self, values):
        if values.get("departure_airport_id") == values.get("arrival_airport_id"):
            raise ValueError("Departure and arrival airports must be different")
        dep, arr = values.get("departure_time"), values.get("arrival_time")
        if dep and arr and arr <= dep:
            raise ValueError("arrival_time must be later than departure_time")
        if values.get("base_price") is not None and values["base_price"] < 0:
            raise ValueError("base_price must not be negative")
