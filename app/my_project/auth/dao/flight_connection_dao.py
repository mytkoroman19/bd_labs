from ... import db
from .general_dao import GeneralDAO
from ..domain import FlightConnection, Flight


class FlightConnectionDAO(GeneralDAO):
    model = FlightConnection

    def find_link(self, inbound_id, outbound_id):
        return db.session.get(FlightConnection, (inbound_id, outbound_id))

    def outbound_of(self, inbound_id):
        return (db.session.query(Flight, FlightConnection.is_protected)
                .join(FlightConnection, FlightConnection.outbound_flight_id == Flight.flight_id)
                .filter(FlightConnection.inbound_flight_id == inbound_id)
                .order_by(Flight.departure_time).all())
