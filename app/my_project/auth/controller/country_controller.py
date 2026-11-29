from ..service import CountryService
from .crud import make_crud_blueprint, add_children_routes

service = CountryService()
country_bp = make_crud_blueprint("country", "/countries", service)
add_children_routes(country_bp, service, "cities")   # M:1
add_children_routes(country_bp, service, "airlines")   # M:1
