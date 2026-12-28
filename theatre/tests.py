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
            email="test@example.com", password="password"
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

    def test_confirmed_reservation_does_not_expire(self):
        user = get_user_model().objects.create_user(
            email="confirmed@example.com", password="password"
        )
        play = Play.objects.create(title="Confirmed play", description="Test")
        hall = TheatreHall.objects.create(
            name="Confirmed hall", rows=5, seats_in_row=10
        )
        performance = Performance.objects.create(
            play=play,
            theatre_hall=hall,
            show_time=timezone.now() + timedelta(days=1),
        )
        reservation = Reservation.objects.create(
            user=user,
            status=Reservation.Status.CONFIRMED,
            expires_at=timezone.now() - timedelta(minutes=1),
        )
        ticket = Ticket.objects.create(
            row=1,
            seat=1,
            performance=performance,
            reservation=reservation,
        )

        expired_count = Reservation.expire_overdue()

        reservation.refresh_from_db()
        self.assertEqual(expired_count, 0)
        self.assertEqual(reservation.status, Reservation.Status.CONFIRMED)
        self.assertTrue(Ticket.objects.filter(pk=ticket.pk).exists())


class ReservationAPITests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            email="authorized@example.com",
            password="password",
        )
        self.other_user = get_user_model().objects.create_user(
            email="other@example.com",
            password="password",
        )
        play = Play.objects.create(title="Test play", description="Test")
        hall = TheatreHall.objects.create(name="Test hall", rows=5, seats_in_row=10)
        self.performance = Performance.objects.create(
            play=play,
            theatre_hall=hall,
            show_time=timezone.now() + timedelta(days=1),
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

    def test_reservation_detail_includes_its_tickets(self):
        Ticket.objects.create(
            row=2,
            seat=4,
            performance=self.performance,
            reservation=self.own_reservation,
        )
        self.client.force_authenticate(user=self.user)

        response = self.client.get(f"/api/v1/reservations/{self.own_reservation.pk}/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["tickets"]), 1)
        self.assertEqual(response.data["tickets"][0]["seat"], 4)
        self.assertEqual(
            response.data["tickets"][0]["reservation"], self.own_reservation.pk
        )

    def test_authenticated_user_can_create_reservation(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post("/api/v1/reservations/", {}, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        reservation = Reservation.objects.get(pk=response.data["id"])
        self.assertEqual(reservation.user, self.user)

    def test_reservation_can_be_confirmed_after_adding_ticket(self):
        Ticket.objects.create(
            row=1,
            seat=1,
            performance=self.performance,
            reservation=self.own_reservation,
        )
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            f"/api/v1/reservations/{self.own_reservation.pk}/confirm/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.own_reservation.refresh_from_db()
        self.assertEqual(self.own_reservation.status, Reservation.Status.CONFIRMED)

    def test_reservation_cannot_be_confirmed_without_tickets(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            f"/api/v1/reservations/{self.own_reservation.pk}/confirm/"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.own_reservation.refresh_from_db()
        self.assertEqual(self.own_reservation.status, Reservation.Status.PENDING)

    def test_cancelling_reservation_releases_its_tickets(self):
        Ticket.objects.create(
            row=1,
            seat=1,
            performance=self.performance,
            reservation=self.own_reservation,
        )
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            f"/api/v1/reservations/{self.own_reservation.pk}/cancel/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.own_reservation.refresh_from_db()
        self.assertEqual(self.own_reservation.status, Reservation.Status.CANCELLED)
        self.assertFalse(
            Ticket.objects.filter(reservation=self.own_reservation).exists()
        )

    def test_user_cannot_confirm_another_users_reservation(self):
        other_reservation = Reservation.objects.get(user=self.other_user)
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            f"/api/v1/reservations/{other_reservation.pk}/confirm/"
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_cannot_add_ticket_to_confirmed_reservation(self):
        self.own_reservation.status = Reservation.Status.CONFIRMED
        self.own_reservation.save(update_fields=["status"])
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            "/api/v1/tickets/",
            {
                "row": 1,
                "seat": 1,
                "performance": self.performance.pk,
                "reservation": self.own_reservation.pk,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(
            Ticket.objects.filter(reservation=self.own_reservation).exists()
        )

    def test_jwt_authorized_user_can_access_reservations(self):
        token_response = self.client.post(
            "/api/user/token/",
            {"email": "authorized@example.com", "password": "password"},
            format="json",
        )
        self.assertEqual(token_response.status_code, status.HTTP_200_OK)

        access_token = token_response.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")
        response = self.client.get("/api/v1/reservations/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)


class UserAndFilteringAPITests(APITestCase):
    def test_user_registration(self):
        response = self.client.post(
            "/api/user/register/",
            {"email": "new-user@example.com", "password": "Strong-password-123"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            get_user_model().objects.filter(email="new-user@example.com").exists()
        )

    def test_swagger_schema_is_available(self):
        response = self.client.get("/api/schema/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_play_search_filter_is_available(self):
        Play.objects.create(title="Hamlet", description="A tragedy")
        Play.objects.create(title="Comedy", description="A comedy")

        response = self.client.get("/api/v1/plays/?search=Hamlet")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["title"], "Hamlet")


class ManageUserAPITests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            email="profile@example.com",
            password="old-password",
        )
        self.client.force_authenticate(user=self.user)

    def test_manage_user_returns_current_user(self):
        response = self.client.get("/api/user/me/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], self.user.id)

    def test_manage_user_updates_password(self):
        response = self.client.patch(
            "/api/user/me/",
            {"password": "new-password"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("new-password"))
