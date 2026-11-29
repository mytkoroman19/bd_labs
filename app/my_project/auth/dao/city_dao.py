from .general_dao import GeneralDAO
from ..domain import City


class CityDAO(GeneralDAO):
    model = City
