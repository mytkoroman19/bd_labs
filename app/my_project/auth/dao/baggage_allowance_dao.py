from .general_dao import GeneralDAO
from ..domain import BaggageAllowance


class BaggageAllowanceDAO(GeneralDAO):
    model = BaggageAllowance
