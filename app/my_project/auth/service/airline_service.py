from ..dao import AirlineDAO, FlightDAO
from .general_service import GeneralService


class AirlineService(GeneralService):
    dao = AirlineDAO()
    children = {"flights": (FlightDAO(), "airline_id")}
