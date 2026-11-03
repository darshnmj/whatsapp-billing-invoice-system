from django.urls import path
from . import views

urlpatterns = [
    path('invoices/',views.InvoiceView,name="invoice"),
    path('invoices/<uuid:invoice_id>/pdf/',views.InvoicePdfView,name="invoive-pdf"),
    path('customers/<uuid:customer_id>/invoices/',views.CustomerInvoiceHistoryView,name="customer-invoice-history"),
    path('invoices/daily/',views.DailyInvoiceHistoryView,name='daily-invoice-history'),
]

# Both <str:customer_id> and <uuid:customer_id> can accept this value.