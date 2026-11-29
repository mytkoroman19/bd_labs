from ..dao import AirlineDAO, AirlineReviewDAO, FlightDAO
from .general_service import GeneralService


class AirlineService(GeneralService):
    dao = AirlineDAO()
    children = {"flights": (FlightDAO(), "airline_id"),
                "reviews": (AirlineReviewDAO(), "airline_id")}
