from datetime import timedelta

from django.db import migrations
from django.utils import timezone


def seed_demo_catalog(apps, schema_editor):
    Actor = apps.get_model("theatre", "Actor")
    Genre = apps.get_model("theatre", "Genre")
    Play = apps.get_model("theatre", "Play")
    TheatreHall = apps.get_model("theatre", "TheatreHall")
    Performance = apps.get_model("theatre", "Performance")
    database = schema_editor.connection.alias

    actors = {}
    for first_name, last_name in [
        ("Maya", "Bennett"),
        ("Oliver", "Reed"),
        ("Sofia", "Chen"),
        ("Daniel", "Brooks"),
        ("Emma", "Clarke"),
    ]:
        actor, _ = Actor.objects.using(database).get_or_create(
            first_name=first_name,
            last_name=last_name,
        )
        actors[first_name] = actor

    genres = {}
    for name in ["Drama", "Comedy", "Classic", "Mystery"]:
        genre, _ = Genre.objects.using(database).get_or_create(name=name)
        genres[name] = genre

    plays_data = [
        (
            "The Winter Garden",
            "A family faces change as their historic estate is sold.",
            ["Maya", "Sofia", "Emma"],
            ["Drama", "Classic"],
        ),
        (
            "The Unexpected Inspector",
            "A visiting stranger turns a quiet town upside down.",
            ["Oliver", "Daniel", "Maya"],
            ["Comedy", "Classic"],
        ),
        (
            "The Final Curtain",
            "A theatre troupe investigates a mysterious disappearance.",
            ["Sofia", "Daniel", "Emma"],
            ["Drama", "Mystery"],
        ),
    ]

    plays = []
    for title, description, actor_names, genre_names in plays_data:
        play, _ = Play.objects.using(database).get_or_create(
            title=title,
            defaults={"description": description},
        )
        play.actors.add(*(actors[name] for name in actor_names))
        play.genres.add(*(genres[name] for name in genre_names))
        plays.append(play)

    halls = []
    for name, rows, seats_in_row in [
        ("Main Hall", 12, 18),
        ("Studio Hall", 8, 12),
    ]:
        hall, _ = TheatreHall.objects.using(database).get_or_create(
            name=name,
            defaults={"rows": rows, "seats_in_row": seats_in_row},
        )
        halls.append(hall)

    start_time = timezone.now().replace(second=0, microsecond=0)
    for days_ahead, (play_index, hall_index) in enumerate(
        [(0, 0), (1, 1), (2, 0), (0, 1), (1, 0), (2, 1)],
        start=1,
    ):
        Performance.objects.using(database).get_or_create(
            play=plays[play_index],
            theatre_hall=halls[hall_index],
            show_time=start_time + timedelta(days=days_ahead),
        )


class Migration(migrations.Migration):
    dependencies = [
        ("theatre", "0003_alter_reservation_expires_at"),
    ]

    operations = [
        migrations.RunPython(seed_demo_catalog, migrations.RunPython.noop),
    ]
