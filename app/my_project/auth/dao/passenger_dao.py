from .general_dao import GeneralDAO
from ..domain import Passenger


class PassengerDAO(GeneralDAO):
    model = Passenger
