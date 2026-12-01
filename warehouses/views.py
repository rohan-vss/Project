
from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet


from warehouses.models import warehouse
from warehouses.serializers import WarehouseSerializer
# Create your views here.
class WarehouseViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, 
                       mixins.CreateModelMixin, mixins.UpdateModelMixin, 
                       mixins.DestroyModelMixin, 
                       GenericViewSet):
    queryset = warehouse.objects.all()
    serializer_class = WarehouseSerializer  
