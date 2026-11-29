from .general_dao import GeneralDAO
from ..domain import Ticket


class TicketDAO(GeneralDAO):
    model = Ticket
