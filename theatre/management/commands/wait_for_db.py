import time

from django.core.management.base import BaseCommand
from django.db import connections
from django.db.utils import OperationalError


class Command(BaseCommand):
    help = "Wait until PostgreSQL is available"

    def handle(self, *args, **options):
        deadline = time.monotonic() + 60

        while time.monotonic() < deadline:
            try:
                connections["default"].cursor()
            except OperationalError:
                time.sleep(1)
            else:
                self.stdout.write(self.style.SUCCESS("Database is available."))
                return

        raise OperationalError("Database was not available within 60 seconds.")
