from datetime import timedelta

from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.conf import settings


def default_reservation_expiration():
    return timezone.now() + timedelta(minutes=15)


class Actor(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Genre(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Play(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    actors = models.ManyToManyField(Actor, related_name="plays", blank=True)
    genres = models.ManyToManyField(Genre, related_name="plays", blank=True)

    def __str__(self):
        return self.title


class TheatreHall(models.Model):
    name = models.CharField(max_length=150)
    rows = models.PositiveIntegerField()
    seats_in_row = models.PositiveIntegerField()

    def clean(self):
        super().clean()

        if self.rows < 1:
            raise ValidationError(
                {"rows": "The number of rows must be greater than zero."}
            )

        if self.seats_in_row < 1:
            raise ValidationError(
                {"seats_in_row": "The number of seats must be greater than zero."}
            )

    def __str__(self):
        return self.name


class Performance(models.Model):
    play = models.ForeignKey(
        Play, on_delete=models.PROTECT, related_name="performances"
    )
    theatre_hall = models.ForeignKey(
        TheatreHall,
        on_delete=models.PROTECT,
        related_name="performances",
    )
    show_time = models.DateTimeField()

    def __str__(self):
        return f"{self.play} at {self.show_time}"


class Reservation(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reservations",
    )
    expires_at = models.DateTimeField(
        default=default_reservation_expiration,
        help_text="The reservation is expired after this time.",
    )

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        CONFIRMED = "CONFIRMED", "Confirmed"
        CANCELLED = "CANCELLED", "Cancelled"
        EXPIRED = "EXPIRED", "Expired"

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )

    def __str__(self):
        return f"Reservation #{self.pk}"

    def is_expired(self):
        return timezone.now() > self.expires_at

    @classmethod
    def expire_overdue(cls):
        now = timezone.now()
        overdue = cls.objects.filter(
            expires_at__lte=now,
            status__in=[cls.Status.PENDING, cls.Status.CONFIRMED],
        )

        ids = list(overdue.values_list("id", flat=True))
        if not ids:
            return 0

        Ticket.objects.filter(reservation_id__in=ids).delete()
        return overdue.update(status=cls.Status.EXPIRED)


class Ticket(models.Model):
    row = models.PositiveIntegerField()
    seat = models.PositiveIntegerField()
    performance = models.ForeignKey(
        Performance,
        on_delete=models.CASCADE,
        related_name="tickets",
    )
    reservation = models.ForeignKey(
        Reservation,
        on_delete=models.CASCADE,
        related_name="tickets",
    )

    def __str__(self):
        return f"{self.performance}: row {self.row}, seat {self.seat}"

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["performance", "row", "seat"],
                name="unique_seat_per_performance",
            )
        ]
