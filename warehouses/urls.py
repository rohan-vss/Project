from rest_framework.routers import DefaultRouter
from .views import WarehouseViewSet, WarehouseStaffViewSet

router = DefaultRouter()

router.register("register", WarehouseViewSet, basename="warehouse")
router.register("staff", WarehouseStaffViewSet, basename="warehousestaff")
urlpatterns = router.urls
