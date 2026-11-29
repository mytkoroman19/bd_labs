from ..service import CityService
from .crud import make_crud_blueprint, add_children_routes

service = CityService()
city_bp = make_crud_blueprint("city", "/cities", service)
add_children_routes(city_bp, service, "airports")   # M:1
