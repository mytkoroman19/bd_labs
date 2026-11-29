from flask import Blueprint, jsonify, request
from ..service import ProcedureService
from .crud import json_body

service = ProcedureService()
procedure_bp = Blueprint("procedure", __name__, url_prefix="/procedures")


@procedure_bp.post("/aircraft-models")      # 2.a  CALL sp_insert_aircraft_model(...)
def insert_aircraft_model():
    return jsonify(service.insert_aircraft_model(json_body())), 201


@procedure_bp.post("/airline-airports")     # 2.b  CALL sp_add_airline_base_airport(...)
def add_airline_airport():
    return jsonify(service.add_airline_airport(json_body())), 201


@procedure_bp.post("/noname-batch")         # 2.c  CALL sp_insert_noname_batch()
def noname_batch():
    return jsonify(service.insert_noname_batch()), 201


@procedure_bp.get("/price-stat")            # 2.d  CALL sp_flight_price_stat(?stat=MAX|MIN|SUM|AVG)
def price_stat():
    return jsonify(service.price_stat(request.args.get("stat")))


@procedure_bp.post("/split-airlines")       # 2.e  CALL sp_split_airlines_random()
def split_airlines():
    return jsonify(service.split_airlines_randomly()), 201
