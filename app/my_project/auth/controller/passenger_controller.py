from ..service import PassengerService
from .crud import make_crud_blueprint, add_children_routes

service = PassengerService()
passenger_bp = make_crud_blueprint("passenger", "/passengers", service)
add_children_routes(passenger_bp, service, "tickets")   # M:1
