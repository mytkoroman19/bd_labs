from .general_dao import GeneralDAO
from ..domain import Booking


class BookingDAO(GeneralDAO):
    model = Booking
