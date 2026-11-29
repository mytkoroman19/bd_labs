from ..service import TicketService
from .crud import make_crud_blueprint

service = TicketService()
ticket_bp = make_crud_blueprint("ticket", "/tickets", service)
