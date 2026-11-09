from django.urls import path
from .views import SendWhatsAppMessageView

urlpatterns = [
    path('whatsapp/send/', SendWhatsAppMessageView, name='send-whatsapp'),
]