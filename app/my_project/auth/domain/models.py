from datetime import date, datetime
from decimal import Decimal

from ... import db

TRAVEL_CLASSES = ("ECONOMY", "PREMIUM_ECONOMY", "BUSINESS")


class BaseModel(db.Model):
    __abstract__ = True
    hidden = ()

    def to_dto(self):
        dto = {}
        for c in self.__table__.columns:
            if c.name in self.hidden:
                continue
            v = getattr(self, c.name)
            if isinstance(v, (date, datetime)):
                v = v.isoformat()
            elif isinstance(v, Decimal):
                v = float(v)
            dto[c.name] = v
        return dto


class Country(BaseModel):
    __tablename__ = "countries"
    country_id = db.Column(db.Integer, primary_key=True)
    iso_code = db.Column(db.String(2), nullable=False, unique=True)
    name = db.Column(db.String(100), nullable=False, unique=True)


class City(BaseModel):
    __tablename__ = "cities"
    __table_args__ = (db.UniqueConstraint("country_id", "name"),)
    city_id = db.Column(db.Integer, primary_key=True)
    country_id = db.Column(db.Integer, db.ForeignKey("countries.country_id", ondelete="RESTRICT"), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    timezone = db.Column(db.String(64), nullable=False)


class Airport(BaseModel):
    __tablename__ = "airports"
    airport_id = db.Column(db.Integer, primary_key=True)
    iata_code = db.Column(db.String(3), nullable=False, unique=True)
    name = db.Column(db.String(150), nullable=False)
    city_id = db.Column(db.Integer, db.ForeignKey("cities.city_id", ondelete="RESTRICT"), nullable=False)
    min_connection_minutes = db.Column(db.SmallInteger, nullable=False, default=45)


class Airline(BaseModel):
    __tablename__ = "airlines"
    airline_id = db.Column(db.Integer, primary_key=True)
    iata_code = db.Column(db.String(2), nullable=False, unique=True)
    name = db.Column(db.String(150), nullable=False)
    country_id = db.Column(db.Integer, db.ForeignKey("countries.country_id", ondelete="RESTRICT"), nullable=False)
    website = db.Column(db.String(255))


class AirlineBaseAirport(BaseModel):  # M:N airlines <-> airports
    __tablename__ = "airline_base_airports"
    airline_id = db.Column(db.Integer, db.ForeignKey("airlines.airline_id", ondelete="CASCADE"), primary_key=True)
    airport_id = db.Column(db.Integer, db.ForeignKey("airports.airport_id", ondelete="RESTRICT"), primary_key=True)
    is_hub = db.Column(db.Boolean, nullable=False, default=False)
    since_date = db.Column(db.Date)


class AircraftModel(BaseModel):
    __tablename__ = "aircraft_models"
    __table_args__ = (db.UniqueConstraint("manufacturer", "model_name"),
                      db.CheckConstraint("seat_capacity > 0"))
    aircraft_model_id = db.Column(db.Integer, primary_key=True)
    manufacturer = db.Column(db.String(100), nullable=False)
    model_name = db.Column(db.String(100), nullable=False)
    seat_capacity = db.Column(db.SmallInteger, nullable=False)


class Flight(BaseModel):
    __tablename__ = "flights"
    __table_args__ = (db.UniqueConstraint("flight_number", "departure_time"),
                      db.CheckConstraint("departure_airport_id <> arrival_airport_id"),
                      db.CheckConstraint("arrival_time > departure_time"),
                      db.CheckConstraint("base_price >= 0"))
    flight_id = db.Column(db.Integer, primary_key=True)
    airline_id = db.Column(db.Integer, db.ForeignKey("airlines.airline_id", ondelete="RESTRICT"), nullable=False)
    flight_number = db.Column(db.String(8), nullable=False)
    departure_airport_id = db.Column(db.Integer, db.ForeignKey("airports.airport_id", ondelete="RESTRICT"), nullable=False)
    arrival_airport_id = db.Column(db.Integer, db.ForeignKey("airports.airport_id", ondelete="RESTRICT"), nullable=False)
    departure_time = db.Column(db.DateTime, nullable=False)
    arrival_time = db.Column(db.DateTime, nullable=False)
    aircraft_model_id = db.Column(db.Integer, db.ForeignKey("aircraft_models.aircraft_model_id", ondelete="RESTRICT"), nullable=False)
    base_price = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(db.Enum("SCHEDULED", "DELAYED", "CANCELLED", "DEPARTED", "LANDED"),
                       nullable=False, default="SCHEDULED")


class FlightConnection(BaseModel):  # M:N flights <-> flights (пересадки)
    __tablename__ = "flight_connections"
    __table_args__ = (db.CheckConstraint("inbound_flight_id <> outbound_flight_id"),)
    inbound_flight_id = db.Column(db.Integer, db.ForeignKey("flights.flight_id", ondelete="RESTRICT"), primary_key=True)
    outbound_flight_id = db.Column(db.Integer, db.ForeignKey("flights.flight_id", ondelete="RESTRICT"), primary_key=True)
    is_protected = db.Column(db.Boolean, nullable=False, default=False)


class BaggageAllowance(BaseModel):
    __tablename__ = "baggage_allowances"
    __table_args__ = (db.UniqueConstraint("flight_id", "travel_class"),)
    baggage_allowance_id = db.Column(db.Integer, primary_key=True)
    flight_id = db.Column(db.Integer, db.ForeignKey("flights.flight_id", ondelete="CASCADE"), nullable=False)
    travel_class = db.Column(db.Enum(*TRAVEL_CLASSES), nullable=False)
    cabin_bag_kg = db.Column(db.SmallInteger, nullable=False)
    checked_bag_kg = db.Column(db.SmallInteger, nullable=False, default=0)
    checked_bag_pieces = db.Column(db.SmallInteger, nullable=False, default=0)
    extra_bag_fee = db.Column(db.Numeric(8, 2), nullable=False, default=0)


class User(BaseModel):
    __tablename__ = "users"
    hidden = ("password_hash",)
    user_id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    date_of_birth = db.Column(db.Date)
    country_id = db.Column(db.Integer, db.ForeignKey("countries.country_id", ondelete="SET NULL"))
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())


class Passenger(BaseModel):
    __tablename__ = "passengers"
    __table_args__ = (db.UniqueConstraint("nationality_country_id", "passport_number"),)
    passenger_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=False)
    passport_number = db.Column(db.String(20), nullable=False)
    nationality_country_id = db.Column(db.Integer, db.ForeignKey("countries.country_id", ondelete="RESTRICT"), nullable=False)


class Booking(BaseModel):
    __tablename__ = "bookings"
    booking_id = db.Column(db.Integer, primary_key=True)
    booking_reference = db.Column(db.String(6), nullable=False, unique=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id", ondelete="RESTRICT"), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())
    currency = db.Column(db.String(3), nullable=False, default="EUR")
    status = db.Column(db.Enum("PENDING", "CONFIRMED", "CANCELLED", "COMPLETED"), nullable=False, default="PENDING")


class BookingSegment(BaseModel):  # M:N bookings <-> flights
    __tablename__ = "booking_segments"
    __table_args__ = (db.UniqueConstraint("booking_id", "flight_id"),
                      db.CheckConstraint("segment_order >= 1"))
    booking_id = db.Column(db.Integer, db.ForeignKey("bookings.booking_id", ondelete="CASCADE"), primary_key=True)
    segment_order = db.Column(db.SmallInteger, primary_key=True, autoincrement=False)
    flight_id = db.Column(db.Integer, db.ForeignKey("flights.flight_id", ondelete="RESTRICT"), nullable=False)


class Ticket(BaseModel):
    __tablename__ = "tickets"
    __table_args__ = (
        db.UniqueConstraint("flight_id", "seat_number"),
        db.UniqueConstraint("booking_id", "flight_id", "passenger_id"),
        db.ForeignKeyConstraint(["booking_id", "flight_id"],
                                ["booking_segments.booking_id", "booking_segments.flight_id"], ondelete="CASCADE"),
        db.ForeignKeyConstraint(["flight_id", "travel_class"],
                                ["baggage_allowances.flight_id", "baggage_allowances.travel_class"], ondelete="RESTRICT"),
        db.CheckConstraint("price >= 0"),
    )
    ticket_id = db.Column(db.Integer, primary_key=True)
    ticket_number = db.Column(db.String(13), nullable=False, unique=True)
    booking_id = db.Column(db.Integer, nullable=False)
    flight_id = db.Column(db.Integer, nullable=False)
    passenger_id = db.Column(db.Integer, db.ForeignKey("passengers.passenger_id", ondelete="RESTRICT"), nullable=False)
    travel_class = db.Column(db.Enum(*TRAVEL_CLASSES), nullable=False, default="ECONOMY")
    seat_number = db.Column(db.String(4))
    price = db.Column(db.Numeric(10, 2), nullable=False)


class Payment(BaseModel):
    __tablename__ = "payments"
    __table_args__ = (db.CheckConstraint("amount > 0"),)
    payment_id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey("bookings.booking_id", ondelete="RESTRICT"), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    method = db.Column(db.Enum("CARD", "APPLE_PAY", "GOOGLE_PAY", "PAYPAL"), nullable=False)
    status = db.Column(db.Enum("PENDING", "SUCCEEDED", "FAILED", "REFUNDED"), nullable=False, default="PENDING")
    transaction_ref = db.Column(db.String(64), nullable=False, unique=True)
    paid_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())


class AirlineReview(BaseModel):  # 1:M airlines -> airline_reviews, БЕЗ фізичного FK (цілісність - тригерами)
    __tablename__ = "airline_reviews"
    __table_args__ = (db.CheckConstraint("rating BETWEEN 1 AND 5"),)
    review_id = db.Column(db.Integer, primary_key=True)
    airline_id = db.Column(db.Integer, nullable=False)
    author_name = db.Column(db.String(100), nullable=False)
    rating = db.Column(db.SmallInteger, nullable=False)
    comment = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())


class FlightUpdateLog(BaseModel):  # заповнюється тригером trg_flights_au_log
    __tablename__ = "flights_update_log"
    log_id = db.Column(db.Integer, primary_key=True)
    flight_id = db.Column(db.Integer, nullable=False)
    flight_number = db.Column(db.String(8), nullable=False)
    old_status = db.Column(db.String(20))
    new_status = db.Column(db.String(20))
    old_price = db.Column(db.Numeric(10, 2))
    new_price = db.Column(db.Numeric(10, 2))
    changed_by = db.Column(db.String(100), nullable=False)
    changed_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())
