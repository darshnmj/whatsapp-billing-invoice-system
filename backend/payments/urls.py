from django.urls import path
from . import views

urlpatterns = [
    path('payments/',views.PaymentView,name='payment-view'),
    path('invoices/<uuid:invoice_id>/qr/',views.InvoiceQRView,name='invoice-QR-view'),
]
