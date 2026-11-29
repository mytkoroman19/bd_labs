from .general_dao import GeneralDAO
from ..domain import Payment


class PaymentDAO(GeneralDAO):
    model = Payment
