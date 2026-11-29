from ..service import AirlineReviewService
from .crud import make_crud_blueprint

service = AirlineReviewService()
review_bp = make_crud_blueprint("review", "/reviews", service)
