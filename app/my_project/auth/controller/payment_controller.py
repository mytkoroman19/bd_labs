from ..service import PaymentService
from .crud import make_crud_blueprint

service = PaymentService()
payment_bp = make_crud_blueprint("payment", "/payments", service)
