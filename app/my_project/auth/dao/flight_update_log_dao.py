from ... import db
from .general_dao import GeneralDAO
from ..domain import FlightUpdateLog


class FlightUpdateLogDAO(GeneralDAO):
    model = FlightUpdateLog

    def find_all(self):
        return db.session.query(FlightUpdateLog).order_by(FlightUpdateLog.log_id.desc()).all()
