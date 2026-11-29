from ..dao import BookingSegmentDAO, BookingDAO, FlightDAO


class BookingFlightService:
    """M:N: бронювання <-> рейси (стикувальна таблиця booking_segments)."""
    dao = BookingSegmentDAO()
    booking_dao = BookingDAO()
    flight_dao = FlightDAO()

    def flights_of_booking(self, booking_id):
        booking = self.booking_dao.find_by_id(booking_id)
        if not booking:
            return None
        dto = booking.to_dto()
        dto["flights"] = [{"segment_order": order, **f.to_dto()}
                          for f, order in self.dao.flights_of_booking(booking_id)]
        return dto

    def bookings_of_flight(self, flight_id):
        flight = self.flight_dao.find_by_id(flight_id)
        if not flight:
            return None
        dto = flight.to_dto()
        dto["bookings"] = [{**b.to_dto(), "segment_order": order}
                           for b, order in self.dao.bookings_of_flight(flight_id)]
        return dto

    def all_bookings_with_flights(self):
        return [self.flights_of_booking(b.booking_id) for b in self.booking_dao.find_all()]

    def all_flights_with_bookings(self):
        return [self.bookings_of_flight(f.flight_id) for f in self.flight_dao.find_all()]

    def add(self, booking_id, data):
        if not isinstance(data, dict) or "flight_id" not in data:
            raise ValueError("Field 'flight_id' is required")
        flight_id = data["flight_id"]
        if isinstance(flight_id, bool) or not isinstance(flight_id, int):
            raise ValueError("Field 'flight_id' must be an integer")
        if not self.booking_dao.find_by_id(booking_id) or not self.flight_dao.find_by_id(flight_id):
            return None
        if not self.dao.find_link(booking_id, flight_id):
            self.dao.create(booking_id=booking_id, flight_id=flight_id,
                            segment_order=self.dao.next_order(booking_id))
        return self.flights_of_booking(booking_id)

    def remove(self, booking_id, flight_id):
        link = self.dao.find_link(booking_id, flight_id)
        if not link:
            return False
        self.dao.delete(link)
        return True
