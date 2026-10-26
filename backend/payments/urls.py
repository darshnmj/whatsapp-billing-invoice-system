from django.urls import path
from . import views

urlpatterns = [
    path('payments/',views.PaymentView,name='payment-view'),
]
