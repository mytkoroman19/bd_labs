from .general_dao import GeneralDAO
from ..domain import Country


class CountryDAO(GeneralDAO):
    model = Country
