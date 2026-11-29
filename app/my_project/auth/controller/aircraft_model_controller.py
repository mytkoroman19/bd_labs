from ..service import AircraftModelService
from .crud import make_crud_blueprint, add_children_routes

service = AircraftModelService()
aircraft_model_bp = make_crud_blueprint("aircraft_model", "/aircraft-models", service)
add_children_routes(aircraft_model_bp, service, "flights")   # M:1
