from .general_dao import GeneralDAO
from ..domain import AirlineReview


class AirlineReviewDAO(GeneralDAO):
    model = AirlineReview
