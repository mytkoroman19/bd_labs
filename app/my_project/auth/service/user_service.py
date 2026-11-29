from werkzeug.security import generate_password_hash
from ..dao import UserDAO, BookingDAO, PassengerDAO
from .general_service import GeneralService


class UserService(GeneralService):
    dao = UserDAO()
    children = {"passengers": (PassengerDAO(), "user_id"), "bookings": (BookingDAO(), "user_id")}

    def prepare(self, data):
        if isinstance(data, dict) and "password" in data:
            data = dict(data)
            password = data.pop("password")
            if not isinstance(password, str) or len(password) < 6:
                raise ValueError("Field 'password' must be at least 6 characters")
            data["password_hash"] = generate_password_hash(password)
        return data
