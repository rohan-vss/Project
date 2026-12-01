from rest_framework.routers import DefaultRouter
from .views import InventoryView

router = DefaultRouter()
router.register( "inventory", InventoryView)

urlpatterns = router.urls