from .general_dao import GeneralDAO
from ..domain import AircraftModel


class AircraftModelDAO(GeneralDAO):
    model = AircraftModel
