from flask import jsonify
from ..service import AirportService, AirlineAirportService
from .crud import make_crud_blueprint, add_children_routes, json_body, not_found

service = AirportService()
links = AirlineAirportService()
airport_bp = make_crud_blueprint("airport", "/airports", service)
add_children_routes(airport_bp, service, "departures")   # M:1
add_children_routes(airport_bp, service, "arrivals")   # M:1


# M:N: для кожного аеропорту - авіакомпанії, що базуються в ньому
@airport_bp.get("/airlines")
def all_with_airlines():
    return jsonify(links.all_airports_with_airlines())


@airport_bp.get("/<int:airport_id>/airlines")
def airlines_of_airport(airport_id):
    r = links.airlines_of_airport(airport_id)
    return jsonify(r) if r else not_found("Airport")
