from ..dao import PaymentDAO
from .general_service import GeneralService


class PaymentService(GeneralService):
    dao = PaymentDAO()
    children = {}

    def validate(self, values):
        if values.get("amount") is not None and values["amount"] <= 0:
            raise ValueError("amount must be positive")
