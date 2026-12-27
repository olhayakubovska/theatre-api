from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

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
