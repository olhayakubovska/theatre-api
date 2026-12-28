from rest_framework import routers

from theatre.views import (
    ActorViewSet,
    GenreViewSet,
    PerformanceViewSet,
    PlayViewSet,
    ReservationViewSet,
    TheatreHallViewSet,
    TicketViewSet,
)

router = routers.DefaultRouter()
router.register("theatrehalls", TheatreHallViewSet, basename="theatrehall")
router.register("plays", PlayViewSet, basename="play")
router.register("actors", ActorViewSet, basename="actor")
router.register("genres", GenreViewSet, basename="genre")
router.register("performances", PerformanceViewSet, basename="performance")
router.register("reservations", ReservationViewSet, basename="reservation")
router.register("tickets", TicketViewSet, basename="ticket")

urlpatterns = router.urls
