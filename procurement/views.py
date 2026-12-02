from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAdminUser, IsAuthenticated, AllowAny
from .models import ProcurementRequest, ProcurementRequestItem
from .serializers import (
    ProcurementRequestSerializer,
    ProcurementRequestItemSerializer,
    ProcurementRequestStatusSerializer,
)


# Create your views here.
class ProcurementRequestView(APIView):
    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]

        return [IsAuthenticated()]

    def get(self, request, pk=None):

        if pk:
            try:
                procurement_request = ProcurementRequest.objects.get(pk=pk)
                serializer = ProcurementRequestSerializer(procurement_request)
                return Response(serializer.data, status=status.HTTP_200_OK)
            except ProcurementRequest.DoesNotExist:
                return Response(
                    {"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND
                )

        else:
            procurement_requests = ProcurementRequest.objects.all()
            serializer = ProcurementRequestSerializer(procurement_requests, many=True)
            return Response(serializer.data)

        # procurement_requests = ProcurementRequest.objects.all()
        # serializer = ProcurementRequestSerializer(procurement_requests, many=True)
        # return Response(serializer.data)

    def post(self, request, format=None):
        serializer = ProcurementRequestSerializer(data=request.data)
        if serializer.is_valid():
            procurement_request = serializer.save(created_by=request.user)

            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProcurementRequestStatusUpdateView(APIView):
    permission_classes = [IsAdminUser]

    def patch(self, request, pk):

        try:
            procurement_req = ProcurementRequest.objects.get(id=pk)
        except ProcurementRequest.DoesNotExist:
            return Response(
                {"error": "Request not found"}, status=status.HTTP_404_NOT_FOUND
            )

        serializer = ProcurementRequestStatusSerializer(
            procurement_req, data=request.data
        )
        if serializer.is_valid():
            serializer.save()
            return Response(
                {"message": "Status updated success"}, status=status.HTTP_201_CREATED
            )
        else:
            return Response(serializer.errors, status=status.HTTP_403_FORBIDDEN)
