from  rest_framework.viewsets import GenericViewSet
from rest_framework import mixins
from rest_framework.permissions import IsAuthenticated
from .models import Inventory
from .serializers import  InventorySerializer

class InventoryView(mixins.ListModelMixin,mixins.CreateModelMixin,mixins.RetrieveModelMixin,mixins.DestroyModelMixin
                    ,GenericViewSet,mixins.UpdateModelMixin):
     queryset = Inventory.objects.select_related("product","warehouse")
     serializer_class = InventorySerializer
     permission_classes = [IsAuthenticated]


