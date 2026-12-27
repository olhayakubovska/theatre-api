from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from theatre.models import Performance, Play, Reservation, TheatreHall, Ticket


class ReservationExpirationTests(TestCase):
    def test_expire_overdue_deletes_tickets_and_updates_status(self):
        user = get_user_model().objects.create_user(
            username="test-user", password="password"
        )
        play = Play.objects.create(title="Test play", description="Test")
        hall = TheatreHall.objects.create(name="Test hall", rows=5, seats_in_row=10)
        performance = Performance.objects.create(
            play=play,
            theatre_hall=hall,
            show_time=timezone.now() + timedelta(days=1),
        )
        reservation = Reservation.objects.create(
            user=user,
            status=Reservation.Status.PENDING,
            expires_at=timezone.now() - timedelta(minutes=1),
        )
        Ticket.objects.create(
            row=1,
            seat=1,
            performance=performance,
            reservation=reservation,
        )

        expired_count = Reservation.expire_overdue()

        reservation.refresh_from_db()
        self.assertEqual(expired_count, 1)
        self.assertEqual(reservation.status, Reservation.Status.EXPIRED)
        self.assertFalse(Ticket.objects.filter(reservation=reservation).exists())


class ReservationAPITests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="authorized-user",
            password="password",
        )
        self.other_user = get_user_model().objects.create_user(
            username="other-user",
            password="password",
        )
        self.own_reservation = Reservation.objects.create(
            user=self.user,
            status=Reservation.Status.PENDING,
            expires_at=timezone.now() + timedelta(minutes=15),
        )
        Reservation.objects.create(
            user=self.other_user,
            status=Reservation.Status.PENDING,
            expires_at=timezone.now() + timedelta(minutes=15),
        )

    def test_reservation_list_requires_authentication(self):
        response = self.client.get("/api/v1/reservations/")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_ticket_list_requires_authentication(self):
        response = self.client.get("/api/v1/tickets/")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_authenticated_user_sees_only_own_reservations(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get("/api/v1/reservations/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["user"], self.user.id)

    def test_authenticated_user_can_create_reservation(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post("/api/v1/reservations/", {}, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        reservation = Reservation.objects.get(pk=response.data["id"])
        self.assertEqual(reservation.user, self.user)

    def test_jwt_authorized_user_can_access_reservations(self):
        token_response = self.client.post(
            "/api/v1/token/",
            {"username": "authorized-user", "password": "password"},
            format="json",
        )
        self.assertEqual(token_response.status_code, status.HTTP_200_OK)

        access_token = token_response.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")
        response = self.client.get("/api/v1/reservations/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
