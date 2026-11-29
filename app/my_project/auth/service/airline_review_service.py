from ..dao import AirlineReviewDAO
from .general_service import GeneralService


class AirlineReviewService(GeneralService):
    """Відгуки про авіакомпанії. Існування airline_id перевіряють тригери в БД."""
    dao = AirlineReviewDAO()
    children = {}

    def validate(self, values):
        rating = values.get("rating")
        if rating is not None and not 1 <= rating <= 5:
            raise ValueError("Field 'rating' must be between 1 and 5")
