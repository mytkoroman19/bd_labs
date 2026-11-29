from ... import db
from .general_dao import GeneralDAO
from ..domain import AirlineBaseAirport, Airline, Airport


class AirlineBaseAirportDAO(GeneralDAO):
    model = AirlineBaseAirport

    def find_link(self, airline_id, airport_id):
        return db.session.get(AirlineBaseAirport, (airline_id, airport_id))

    def airports_of_airline(self, airline_id):
        return (db.session.query(Airport, AirlineBaseAirport.is_hub, AirlineBaseAirport.since_date)
                .join(AirlineBaseAirport, AirlineBaseAirport.airport_id == Airport.airport_id)
                .filter(AirlineBaseAirport.airline_id == airline_id)
                .order_by(Airport.airport_id).all())

    def airlines_of_airport(self, airport_id):
        return (db.session.query(Airline, AirlineBaseAirport.is_hub, AirlineBaseAirport.since_date)
                .join(AirlineBaseAirport, AirlineBaseAirport.airline_id == Airline.airline_id)
                .filter(AirlineBaseAirport.airport_id == airport_id)
                .order_by(Airline.airline_id).all())
