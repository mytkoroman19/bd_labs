from ..dao import PassengerDAO, TicketDAO
from .general_service import GeneralService


class PassengerService(GeneralService):
    dao = PassengerDAO()
    children = {"tickets": (TicketDAO(), "passenger_id")}
