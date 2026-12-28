from django.core.management.base import BaseCommand

from theatre.models import Reservation


class Command(BaseCommand):
    help = "Expire overdue reservations and release their tickets"

    def handle(self, *args, **options):
        count = Reservation.expire_overdue()
        self.stdout.write(self.style.SUCCESS(f"Expired {count} reservation(s)."))
