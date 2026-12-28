from rest_framework import serializers

from theatre.models import (
    Actor,
    Genre,
    Performance,
    Play,
    Reservation,
    TheatreHall,
    Ticket,
)


class TheatreHallSerializer(serializers.ModelSerializer):
    class Meta:
        model = TheatreHall
        fields = ["id", "name", "rows", "seats_in_row"]

    def validate(self, attrs):
        rows = attrs.get("rows", getattr(self.instance, "rows", None))
        seats = attrs.get("seats_in_row", getattr(self.instance, "seats_in_row", None))
        if rows is not None and rows < 1:
            raise serializers.ValidationError(
                {"rows": "The number of rows must be greater than zero."}
            )
        if seats is not None and seats < 1:
            raise serializers.ValidationError(
                {"seats_in_row": "The number of seats must be greater than zero."}
            )
        return attrs


class PlaySerializer(serializers.ModelSerializer):
    class Meta:
        model = Play
        fields = "__all__"


class ActorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Actor
        fields = "__all__"


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = "__all__"


class PerformanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Performance
        fields = "__all__"


class TicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ticket
        fields = "__all__"

    def validate(self, attrs):
        Reservation.expire_overdue()
        performance = attrs.get(
            "performance", getattr(self.instance, "performance", None)
        )
        row = attrs.get("row", getattr(self.instance, "row", None))
        seat = attrs.get("seat", getattr(self.instance, "seat", None))

        if performance is None:
            raise serializers.ValidationError(
                {"performance": "This field is required."}
            )

        hall = performance.theatre_hall
        if row is not None and not 1 <= row <= hall.rows:
            raise serializers.ValidationError(
                {"row": f"Row must be between 1 and {hall.rows}."}
            )
        if seat is not None and not 1 <= seat <= hall.seats_in_row:
            raise serializers.ValidationError(
                {"seat": f"Seat must be between 1 and {hall.seats_in_row}."}
            )

        if Ticket.objects.filter(performance=performance, row=row, seat=seat).exists():
            raise serializers.ValidationError(
                "This seat is already reserved for the performance."
            )

        return attrs


class ReservationSerializer(serializers.ModelSerializer):
    tickets = TicketSerializer(many=True, read_only=True)

    class Meta:
        model = Reservation
        fields = ["id", "created_at", "expires_at", "status", "user", "tickets"]
        read_only_fields = ["user", "created_at", "status", "expires_at"]
