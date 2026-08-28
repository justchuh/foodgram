from django.contrib.auth import get_user_model

from rest_framework.test import APITestCase

User = get_user_model()


class UserCreateTests(APITestCase):
    """Регистрация по email и вход по токену."""

    REGISTRATION_URL = "/api/users/"
    LOGIN_URL = "/api/auth/token/login/"
    ME_URL = "/api/users/me/"

    def test_user_registration(self):
        data = {
            "email": "ivan@mail.ru",
            "username": "ivan",
            "first_name": "Иван",
            "last_name": "Петров",
            "password": "SuperSecret12!",
        }
        response = self.client.post(
            self.REGISTRATION_URL, data, format="json"
        )

        self.assertEqual(response.status_code, 201, response.data)
        user = User.objects.get(email="ivan@mail.ru")
        self.assertEqual(user.username, "ivan")
        # пароль должен храниться в хешированном виде
        self.assertNotEqual(user.password, "SuperSecret12!")
        self.assertTrue(user.check_password("SuperSecret12!"))

    def test_user_can_login_with_email(self):
        User.objects.create_user(
            email="ivan@mail.ru",
            username="ivan",
            first_name="Иван",
            last_name="Петров",
            password="SuperSecret12!",
        )
        response = self.client.post(
            self.LOGIN_URL,
            {"email": "ivan@mail.ru", "password": "SuperSecret12!"},
            format="json",
        )

        self.assertEqual(response.status_code, 200, response.data)
        self.assertIn("auth_token", response.data)

    def test_registration_with_weak_password(self):
        response = self.client.post(
            self.REGISTRATION_URL,
            {
                "email": "weak@mail.ru",
                "username": "weak",
                "first_name": "Иван",
                "last_name": "Петров",
                "password": "123",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 400, response.data)
        self.assertIn("password", response.data)

    def test_me_returns_profile(self):
        user = User.objects.create_user(
            email="ivan@mail.ru",
            username="ivan",
            first_name="Иван",
            last_name="Петров",
            password="SuperSecret12!",
        )
        token = (
            self.client.post(
                self.LOGIN_URL,
                {"email": "ivan@mail.ru", "password": "SuperSecret12!"},
                format="json",
            )
            .data["auth_token"]
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token}")

        response = self.client.get(self.ME_URL)

        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data["email"], user.email)
        self.assertIn("avatar", response.data)
