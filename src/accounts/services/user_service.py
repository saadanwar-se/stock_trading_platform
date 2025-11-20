from __future__ import annotations

from django.contrib.auth import get_user_model

User = get_user_model()


class UserService:
    def create_user(
        self, *, email: str, password: str, first_name: str = "", last_name: str = ""
    ) -> User:
        return User.objects.create_user(
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
        )

    def get_by_id(self, user_id):
        return User.objects.get(pk=user_id)

    def get_profile(self, user: User) -> User:
        return user
