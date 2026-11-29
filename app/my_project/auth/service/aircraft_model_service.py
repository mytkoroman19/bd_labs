from ..dao import AircraftModelDAO, FlightDAO
from .general_service import GeneralService


class AircraftModelService(GeneralService):
    dao = AircraftModelDAO()
    children = {"flights": (FlightDAO(), "aircraft_model_id")}

    def validate(self, values):
        if values.get("seat_capacity") is not None and values["seat_capacity"] <= 0:
            raise ValueError("seat_capacity must be positive")
