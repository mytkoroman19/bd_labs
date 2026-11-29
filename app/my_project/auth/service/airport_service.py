from ..dao import AirportDAO, FlightDAO
from .general_service import GeneralService


class AirportService(GeneralService):
    dao = AirportDAO()
    children = {"departures": (FlightDAO(), "departure_airport_id"), "arrivals": (FlightDAO(), "arrival_airport_id")}
