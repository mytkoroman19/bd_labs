from ..dao import CityDAO, AirportDAO
from .general_service import GeneralService


class CityService(GeneralService):
    dao = CityDAO()
    children = {"airports": (AirportDAO(), "city_id")}
