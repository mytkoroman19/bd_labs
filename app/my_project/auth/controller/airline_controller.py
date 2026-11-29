from flask import jsonify
from ..service import AirlineService, AirlineAirportService
from .crud import make_crud_blueprint, add_children_routes, json_body, not_found

service = AirlineService()
links = AirlineAirportService()
airline_bp = make_crud_blueprint("airline", "/airlines", service)
add_children_routes(airline_bp, service, "flights")   # M:1
add_children_routes(airline_bp, service, "reviews")   # M:1 (зв'язок без FK, цілісність - тригерами)


# M:N: для кожної авіакомпанії - її базові аеропорти
@airline_bp.get("/airports")
def all_with_airports():
    return jsonify(links.all_airlines_with_airports())


@airline_bp.get("/<int:airline_id>/airports")
def airports_of_airline(airline_id):
    r = links.airports_of_airline(airline_id)
    return jsonify(r) if r else not_found("Airline")


@airline_bp.post("/<int:airline_id>/airports")
def add_airport(airline_id):
    r = links.add(airline_id, json_body())
    return (jsonify(r), 201) if r else not_found("Airline or airport")


@airline_bp.delete("/<int:airline_id>/airports/<int:airport_id>")
def remove_airport(airline_id, airport_id):
    return ("", 204) if links.remove(airline_id, airport_id) else not_found("Link")
