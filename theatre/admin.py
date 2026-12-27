from django.contrib import admin
from .models import Actor, Genre, Performance, Play, Reservation, TheatreHall, Ticket

# Register your models here.

admin.site.register((Actor, Genre, Play, TheatreHall, Performance, Reservation, Ticket))
