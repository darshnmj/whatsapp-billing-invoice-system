from django.urls import path
from . import views

urlpatterns = [
    path('payments/',views.PaymentView,name='payment-view'),
    path('invoices/<uuid:invoice_id>/qr/',views.InvoiceQRView,name='invoice-QR-view'),
    path('payments/<uuid:payment_id>/verify/',views.VerifyPaymentView,name='verify-payment'),
    path('invoices/<uuid:invoice_id>/razorpay-order/',views.CreateRazorpayOrderView,name='creare-razopay-order'),
    path('payments/razorpay/verify/',views.VerifyRazorpayPaymentView,name='verify-razorpay-payment-view'),
    path('payments/razorpay/webhook/',views.RazorpayWebhookView,name='razorpay-webhook-view'),
]
