from ..dao import FlightUpdateLogDAO
from .general_service import GeneralService


class LogService(GeneralService):
    dao = FlightUpdateLogDAO()
