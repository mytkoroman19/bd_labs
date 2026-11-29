from .general_dao import GeneralDAO
from ..domain import Airline


class AirlineDAO(GeneralDAO):
    model = Airline
