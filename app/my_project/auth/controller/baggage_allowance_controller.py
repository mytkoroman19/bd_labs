from ..service import BaggageAllowanceService
from .crud import make_crud_blueprint

service = BaggageAllowanceService()
baggage_allowance_bp = make_crud_blueprint("baggage_allowance", "/baggage-allowances", service)
