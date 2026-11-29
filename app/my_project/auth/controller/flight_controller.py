from flask import jsonify
from ..service import FlightService, BookingFlightService, FlightConnectionService
from .crud import make_crud_blueprint, add_children_routes, json_body, not_found

service = FlightService()
links = BookingFlightService()
flight_bp = make_crud_blueprint("flight", "/flights", service)
add_children_routes(flight_bp, service, "baggage")   # M:1
add_children_routes(flight_bp, service, "tickets")   # M:1


connections = FlightConnectionService()


# M:N: для кожного рейсу - бронювання, в які він входить
@flight_bp.get("/bookings")
def all_with_bookings():
    return jsonify(links.all_flights_with_bookings())


@flight_bp.get("/<int:flight_id>/bookings")
def bookings_of_flight(flight_id):
    r = links.bookings_of_flight(flight_id)
    return jsonify(r) if r else not_found("Flight")


# M:N flights <-> flights: connected flights (пересадки)
@flight_bp.get("/<int:flight_id>/connections")
def connections_of_flight(flight_id):
    r = connections.connections_of_flight(flight_id)
    return jsonify(r) if r else not_found("Flight")


@flight_bp.post("/<int:flight_id>/connections")
def add_connection(flight_id):
    r = connections.add(flight_id, json_body())
    return (jsonify(r), 201) if r else not_found("Flight")


@flight_bp.delete("/<int:flight_id>/connections/<int:outbound_id>")
def remove_connection(flight_id, outbound_id):
    return ("", 204) if connections.remove(flight_id, outbound_id) else not_found("Connection")
