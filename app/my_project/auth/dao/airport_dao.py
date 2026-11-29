from .general_dao import GeneralDAO
from ..domain import Airport


class AirportDAO(GeneralDAO):
    model = Airport
