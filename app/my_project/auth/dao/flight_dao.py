from .general_dao import GeneralDAO
from ..domain import Flight


class FlightDAO(GeneralDAO):
    model = Flight
