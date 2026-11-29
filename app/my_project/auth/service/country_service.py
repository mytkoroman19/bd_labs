from ..dao import CountryDAO, AirlineDAO, CityDAO
from .general_service import GeneralService


class CountryService(GeneralService):
    dao = CountryDAO()
    children = {"cities": (CityDAO(), "country_id"), "airlines": (AirlineDAO(), "country_id")}
