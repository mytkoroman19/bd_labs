from ..dao import BookingDAO, PaymentDAO, TicketDAO
from .general_service import GeneralService


class BookingService(GeneralService):
    dao = BookingDAO()
    children = {"payments": (PaymentDAO(), "booking_id"), "tickets": (TicketDAO(), "booking_id")}
