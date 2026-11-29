from sqlalchemy import func

from ... import db
from .general_dao import GeneralDAO
from ..domain import BookingSegment, Booking, Flight


class BookingSegmentDAO(GeneralDAO):
    model = BookingSegment

    def find_link(self, booking_id, flight_id):
        return (db.session.query(BookingSegment)
                .filter_by(booking_id=booking_id, flight_id=flight_id).first())

    def flights_of_booking(self, booking_id):
        return (db.session.query(Flight, BookingSegment.segment_order)
                .join(BookingSegment, BookingSegment.flight_id == Flight.flight_id)
                .filter(BookingSegment.booking_id == booking_id)
                .order_by(BookingSegment.segment_order).all())

    def bookings_of_flight(self, flight_id):
        return (db.session.query(Booking, BookingSegment.segment_order)
                .join(BookingSegment, BookingSegment.booking_id == Booking.booking_id)
                .filter(BookingSegment.flight_id == flight_id)
                .order_by(Booking.booking_id).all())

    def next_order(self, booking_id):
        m = (db.session.query(func.max(BookingSegment.segment_order))
             .filter(BookingSegment.booking_id == booking_id).scalar())
        return (m or 0) + 1
