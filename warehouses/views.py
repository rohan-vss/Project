from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet
from warehouses.models import warehouse, WarehouseStaff
from warehouses.serializers import WarehouseSerializer, WarehouseStaffSerializer
from rest_framework.permissions import IsAuthenticated, IsAdminUser


# Create your views here.
class WarehouseViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = warehouse.objects.all()
    serializer_class = WarehouseSerializer


class WarehouseStaffViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    GenericViewSet,
):
    queryset = WarehouseStaff.objects.all()
    serializer_class = WarehouseStaffSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
