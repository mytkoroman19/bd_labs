from ..dao import FlightUpdateLogDAO
from .general_service import GeneralService


class LogService(GeneralService):
    """Журнал змін рейсів (лише читання, заповнює тригер trg_flights_au_log)."""
    dao = FlightUpdateLogDAO()
