from django.db import transaction
from django.utils import timezone
from rest_framework import mixins
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from theatre.models import (
    Actor,
    Genre,
    Performance,
    Play,
    Reservation,
    TheatreHall,
    Ticket,
)
from theatre.serializers import (
    ActorSerializer,
    GenreSerializer,
    PerformanceSerializer,
    PlaySerializer,
    ReservationSerializer,
    TheatreHallSerializer,
    TicketSerializer,
)


class TheatreHallViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    GenericViewSet,
):
    queryset = TheatreHall.objects.all()
    serializer_class = TheatreHallSerializer


class PlayViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    GenericViewSet,
):
    queryset = Play.objects.all()
    serializer_class = PlaySerializer
    filterset_fields = ["genres", "actors"]
    search_fields = ["title", "description"]
    ordering_fields = ["title", "id"]


class ActorViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    GenericViewSet,
):
    queryset = Actor.objects.all()
    serializer_class = ActorSerializer


class GenreViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    GenericViewSet,
):
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer


class PerformanceViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    GenericViewSet,
):
    queryset = Performance.objects.all()
    serializer_class = PerformanceSerializer
    filterset_fields = ["play", "theatre_hall", "show_time"]
    search_fields = ["play__title", "theatre_hall__name"]
    ordering_fields = ["show_time", "id"]


class ReservationViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    permission_classes = [IsAuthenticated]
    serializer_class = ReservationSerializer

    def get_queryset(self):
        if (
            getattr(self, "swagger_fake_view", False)
            or not self.request.user.is_authenticated
        ):
            return Reservation.objects.none()
        Reservation.expire_overdue()
        return Reservation.objects.filter(user=self.request.user).prefetch_related(
            "tickets"
        )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=["post"])
    def confirm(self, request, pk=None):
        with transaction.atomic():
            reservation = self.get_object()
            reservation = Reservation.objects.select_for_update().get(
                pk=reservation.pk,
                user=request.user,
            )

            if reservation.status != Reservation.Status.PENDING:
                raise ValidationError("Only pending reservations can be confirmed.")
            if reservation.expires_at <= timezone.now():
                raise ValidationError("This reservation has expired.")
            if not reservation.tickets.exists():
                raise ValidationError("Add at least one ticket before confirming.")

            reservation.status = Reservation.Status.CONFIRMED
            reservation.save(update_fields=["status"])

        return Response(self.get_serializer(reservation).data)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        with transaction.atomic():
            reservation = self.get_object()
            reservation = Reservation.objects.select_for_update().get(
                pk=reservation.pk,
                user=request.user,
            )

            if reservation.status != Reservation.Status.PENDING:
                raise ValidationError("Only pending reservations can be cancelled.")

            reservation.tickets.all().delete()
            reservation.status = Reservation.Status.CANCELLED
            reservation.save(update_fields=["status"])

        return Response(self.get_serializer(reservation).data)


class TicketViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    permission_classes = [IsAuthenticated]
    serializer_class = TicketSerializer

    def get_queryset(self):
        if (
            getattr(self, "swagger_fake_view", False)
            or not self.request.user.is_authenticated
        ):
            return Ticket.objects.none()
        Reservation.expire_overdue()
        return Ticket.objects.filter(reservation__user=self.request.user)

    def perform_create(self, serializer):
        reservation = serializer.validated_data["reservation"]
        if reservation.user != self.request.user:
            raise PermissionDenied("You can add tickets only to your own reservations.")
        with transaction.atomic():
            reservation = Reservation.objects.select_for_update().get(
                pk=reservation.pk,
                user=self.request.user,
            )
            if reservation.status != Reservation.Status.PENDING:
                raise ValidationError(
                    "Tickets can only be added to pending reservations."
                )
            if reservation.expires_at <= timezone.now():
                reservation.status = Reservation.Status.EXPIRED
                reservation.save(update_fields=["status"])
                reservation.tickets.all().delete()
                reservation_expired = True
            else:
                serializer.save(reservation=reservation)
                reservation_expired = False

        if reservation_expired:
            raise ValidationError("This reservation has expired.")
