from flask import jsonify
from ..service import BookingService, BookingFlightService
from .crud import make_crud_blueprint, add_children_routes, json_body, not_found

service = BookingService()
links = BookingFlightService()
booking_bp = make_crud_blueprint("booking", "/bookings", service)
add_children_routes(booking_bp, service, "payments")   # M:1
add_children_routes(booking_bp, service, "tickets")   # M:1


# M:N: для кожного бронювання - його рейси (сегменти)
@booking_bp.get("/flights")
def all_with_flights():
    return jsonify(links.all_bookings_with_flights())


@booking_bp.get("/<int:booking_id>/flights")
def flights_of_booking(booking_id):
    r = links.flights_of_booking(booking_id)
    return jsonify(r) if r else not_found("Booking")


@booking_bp.post("/<int:booking_id>/flights")
def add_flight(booking_id):
    r = links.add(booking_id, json_body())
    return (jsonify(r), 201) if r else not_found("Booking or flight")


@booking_bp.delete("/<int:booking_id>/flights/<int:flight_id>")
def remove_flight(booking_id, flight_id):
    return ("", 204) if links.remove(booking_id, flight_id) else not_found("Link")
