from ..controller import (country_bp, city_bp, airport_bp, airline_bp, aircraft_model_bp, flight_bp,
                          baggage_allowance_bp, user_bp, passenger_bp, booking_bp, ticket_bp, payment_bp)

ALL_BLUEPRINTS = [country_bp, city_bp, airport_bp, airline_bp, aircraft_model_bp, flight_bp, baggage_allowance_bp, user_bp, passenger_bp, booking_bp, ticket_bp, payment_bp]


def register_routes(app):
    for bp in ALL_BLUEPRINTS:
        app.register_blueprint(bp)
