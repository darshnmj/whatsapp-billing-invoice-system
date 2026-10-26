from django.urls import path
from . import views

urlpatterns = [
    path('invoices/',views.InvoiceView,name="invoice"),
    path('invoices/<uuid:invoice_id>/pdf/',views.InvoicePdfView,name="invoive-pdf"),
]
