from django.shortcuts import render

# Create your views here.

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .utils import send_whatsapp_message


@api_view(['POST'])
def SendWhatsAppMessageView(request):

    to = request.data.get('to')
    message = request.data.get('message')

    if not to or not message:
        return Response(
            {"error": "Phone number and message are required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        result = send_whatsapp_message(to, message)

        return Response({
            "message": "WhatsApp message sent successfully",
            "data": result
        }, status=status.HTTP_200_OK)

    except Exception as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )