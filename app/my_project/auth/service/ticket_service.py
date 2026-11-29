from ..dao import TicketDAO
from .general_service import GeneralService


class TicketService(GeneralService):
    dao = TicketDAO()
    children = {}
