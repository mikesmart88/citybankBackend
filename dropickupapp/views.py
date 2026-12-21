from django.shortcuts import render

# Create your views here.

from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status

from .models import Shipment
from .serializers import ShipmentTrackingSerializer


class TrackShipmentView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, tracking_code):

        shipment = get_object_or_404(
            Shipment,
            tracking_code__iexact=tracking_code.strip()
        )

        serializer = ShipmentTrackingSerializer(
            shipment,
            context={"request": request}
        )

        return Response({
            "success": True,
            "shipment": serializer.data
        }, status=status.HTTP_200_OK)
