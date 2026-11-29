from ..dao import BaggageAllowanceDAO
from .general_service import GeneralService


class BaggageAllowanceService(GeneralService):
    dao = BaggageAllowanceDAO()
    children = {}
