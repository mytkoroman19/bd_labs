import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

import pytest
from sqlalchemy import event
from my_project import create_app, db


@pytest.fixture
def client():
    app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"})
    with app.app_context():
        @event.listens_for(db.engine, "connect")
        def _fk_on(dbapi_con, _):
            dbapi_con.execute("PRAGMA foreign_keys=ON")
        db.create_all()
        yield app.test_client()


def make(client, url, body, key):
    r = client.post(url, json=body)
    assert r.status_code == 201, r.get_json()
    return r.get_json()[key]


def seed(client):
    s = {}
    s["ua"] = make(client, "/countries", {"iso_code": "UA", "name": "Ukraine"}, "country_id")
    s["pl"] = make(client, "/countries", {"iso_code": "PL", "name": "Poland"}, "country_id")
    s["lviv"] = make(client, "/cities", {"country_id": s["ua"], "name": "Lviv", "timezone": "Europe/Kyiv"}, "city_id")
    s["waw_c"] = make(client, "/cities", {"country_id": s["pl"], "name": "Warsaw", "timezone": "Europe/Warsaw"}, "city_id")
    s["lwo"] = make(client, "/airports", {"iata_code": "LWO", "name": "Lviv Airport", "city_id": s["lviv"]}, "airport_id")
    s["waw"] = make(client, "/airports", {"iata_code": "WAW", "name": "Chopin", "city_id": s["waw_c"]}, "airport_id")
    s["lot"] = make(client, "/airlines", {"iata_code": "LO", "name": "LOT", "country_id": s["pl"]}, "airline_id")
    s["e195"] = make(client, "/aircraft-models", {"manufacturer": "Embraer", "model_name": "E195", "seat_capacity": 120}, "aircraft_model_id")
    s["f1"] = make(client, "/flights", {"airline_id": s["lot"], "flight_number": "LO752", "departure_airport_id": s["lwo"],
                                        "arrival_airport_id": s["waw"], "departure_time": "2026-12-01T07:00:00",
                                        "arrival_time": "2026-12-01T08:10:00", "aircraft_model_id": s["e195"],
                                        "base_price": 99.5}, "flight_id")
    s["f2"] = make(client, "/flights", {"airline_id": s["lot"], "flight_number": "LO751", "departure_airport_id": s["waw"],
                                        "arrival_airport_id": s["lwo"], "departure_time": "2026-12-01T10:00:00",
                                        "arrival_time": "2026-12-01T11:10:00", "aircraft_model_id": s["e195"],
                                        "base_price": 89}, "flight_id")
    s["user"] = make(client, "/users", {"email": "olena@example.com", "password": "secret123",
                                        "first_name": "Olena", "last_name": "Koval", "country_id": s["ua"]}, "user_id")
    s["booking"] = make(client, "/bookings", {"booking_reference": "ABC123", "user_id": s["user"]}, "booking_id")
    return s


def test_crud(client):
    cid = make(client, "/countries", {"iso_code": "DE", "name": "Germany"}, "country_id")
    assert client.get("/countries").get_json()[0]["name"] == "Germany"
    assert client.get(f"/countries/{cid}").status_code == 200
    assert client.put(f"/countries/{cid}", json={"name": "Deutschland"}).get_json()["name"] == "Deutschland"
    assert client.delete(f"/countries/{cid}").status_code == 204
    assert client.get(f"/countries/{cid}").status_code == 404
    assert client.delete(f"/countries/{cid}").status_code == 404


def test_defaults_decimal_and_hidden_password(client):
    s = seed(client)
    flight = client.get(f"/flights/{s['f1']}").get_json()
    assert flight["status"] == "SCHEDULED" and flight["base_price"] == 99.5
    assert flight["departure_time"] == "2026-12-01T07:00:00"
    user = client.get(f"/users/{s['user']}").get_json()
    assert "password_hash" not in user and user["first_name"] == "Olena"
    assert client.get(f"/bookings/{s['booking']}").get_json()["currency"] == "EUR"


def test_validation(client):
    s = seed(client)
    assert client.post("/countries", json={}).status_code == 400
    assert client.post("/countries", json={"iso_code": "FR", "name": "France", "foo": 1}).status_code == 400
    assert client.post("/countries", data="not json").status_code == 400
    assert client.post("/countries", json={"iso_code": "UA", "name": "Dup"}).status_code == 409
    assert client.post("/countries", json={"iso_code": "TOO_LONG", "name": "X"}).status_code == 400
    bad = {"airline_id": s["lot"], "flight_number": "LO1", "departure_airport_id": s["lwo"],
           "arrival_airport_id": s["lwo"], "departure_time": "2026-12-01T07:00:00",
           "arrival_time": "2026-12-01T08:00:00", "aircraft_model_id": s["e195"], "base_price": 10}
    assert client.post("/flights", json=bad).status_code == 400
    bad.update(arrival_airport_id=s["waw"], arrival_time="2026-12-01T06:00:00")
    assert client.post("/flights", json=bad).status_code == 400
    assert client.put(f"/flights/{s['f1']}", json={"status": "LOST"}).status_code == 400
    assert client.put(f"/flights/{s['f1']}", json={"departure_time": "yesterday"}).status_code == 400
    assert client.post("/users", json={"email": "x@x.io", "password": "123", "first_name": "A", "last_name": "B"}).status_code == 400
    assert client.post("/cities", json={"country_id": 999, "name": "Nowhere", "timezone": "UTC"}).status_code == 409


def test_many_to_one(client):
    s = seed(client)
    r = client.get(f"/countries/{s['pl']}/cities").get_json()
    assert [c["name"] for c in r["cities"]] == ["Warsaw"]
    assert client.get(f"/countries/{s['pl']}/airlines").get_json()["airlines"][0]["iata_code"] == "LO"
    assert len(client.get(f"/airlines/{s['lot']}/flights").get_json()["flights"]) == 2
    assert client.get(f"/airports/{s['lwo']}/departures").get_json()["departures"][0]["flight_number"] == "LO752"
    assert client.get(f"/users/{s['user']}/bookings").get_json()["bookings"][0]["booking_reference"] == "ABC123"
    assert len(client.get("/countries/cities").get_json()) == 2
    assert client.get("/countries/999/cities").status_code == 404


def test_many_to_many_airline_airports(client):
    s = seed(client)
    a = s["lot"]
    assert client.post(f"/airlines/{a}/airports", json={"airport_id": s["waw"], "is_hub": True, "since_date": "1929-01-01"}).status_code == 201
    r = client.post(f"/airlines/{a}/airports", json={"airport_id": s["lwo"]}).get_json()
    assert [(x["iata_code"], x["is_hub"]) for x in r["base_airports"]] == [("LWO", False), ("WAW", True)]
    assert client.get(f"/airports/{s['waw']}/airlines").get_json()["airlines"][0]["name"] == "LOT"
    assert len(client.get("/airlines/airports").get_json()[0]["base_airports"]) == 2
    assert len(client.get("/airports/airlines").get_json()) == 2
    assert client.post(f"/airlines/{a}/airports", json={"airport_id": 999}).status_code == 404
    assert client.post(f"/airlines/{a}/airports", json={"airport_id": s["waw"], "is_hub": "yes"}).status_code == 400
    assert client.delete(f"/airlines/{a}/airports/{s['lwo']}").status_code == 204
    assert client.delete(f"/airlines/{a}/airports/{s['lwo']}").status_code == 404


def test_many_to_many_booking_flights(client):
    s = seed(client)
    b = s["booking"]
    client.post(f"/bookings/{b}/flights", json={"flight_id": s["f1"]})
    r = client.post(f"/bookings/{b}/flights", json={"flight_id": s["f2"]}).get_json()
    assert [(f["flight_number"], f["segment_order"]) for f in r["flights"]] == [("LO752", 1), ("LO751", 2)]
    assert client.get(f"/flights/{s['f2']}/bookings").get_json()["bookings"][0]["booking_reference"] == "ABC123"
    assert client.delete(f"/bookings/{b}/flights/{s['f1']}").status_code == 204
    assert len(client.get(f"/bookings/{b}/flights").get_json()["flights"]) == 1


def test_flight_connections(client):
    s = seed(client)
    r = client.post(f"/flights/{s['f1']}/connections", json={"outbound_flight_id": s["f2"], "is_protected": True})
    assert r.status_code == 201 and r.get_json()["connections"][0]["flight_number"] == "LO751"
    assert client.post(f"/flights/{s['f2']}/connections", json={"outbound_flight_id": s["f1"]}).status_code == 400
    assert client.delete(f"/flights/{s['f1']}/connections/{s['f2']}").status_code == 204


def test_restrict_and_cascade(client):
    s = seed(client)
    assert client.delete(f"/countries/{s['pl']}").status_code == 409
    client.post(f"/bookings/{s['booking']}/flights", json={"flight_id": s["f1"]})
    assert client.delete(f"/flights/{s['f1']}").status_code == 409
    assert client.delete(f"/bookings/{s['booking']}").status_code == 204
    assert client.get(f"/bookings/{s['booking']}/flights").status_code == 404


def test_airline_reviews_one_to_many(client):
    s = seed(client)
    rid = make(client, "/reviews", {"airline_id": s["lot"], "author_name": "Olena", "rating": 5, "comment": "On time"}, "review_id")
    r = client.get(f"/airlines/{s['lot']}/reviews").get_json()
    assert r["reviews"][0]["review_id"] == rid
    assert client.get("/airlines/reviews").get_json()[0]["reviews"][0]["rating"] == 5
    assert client.put(f"/reviews/{rid}", json={"rating": 4}).get_json()["rating"] == 4
    assert client.put(f"/reviews/{rid}", json={"rating": 9}).status_code == 400
    assert client.delete(f"/reviews/{rid}").status_code == 204


def test_procedure_input_validation(client):
    assert client.post("/procedures/aircraft-models", json={}).status_code == 400
    assert client.post("/procedures/aircraft-models", json={"manufacturer": "A", "model_name": "B", "seat_capacity": 0}).status_code == 400
    assert client.post("/procedures/airline-airports", json={"airline_name": "LOT"}).status_code == 400
    assert client.post("/procedures/airline-airports", json={"airline_name": "LOT", "airport_name": "X", "since_date": "bad"}).status_code == 400
    assert client.get("/procedures/price-stat?stat=MEDIAN").status_code == 400


def test_flights_update_log_endpoint(client):
    assert client.get("/logs/flights-updates").get_json() == []
