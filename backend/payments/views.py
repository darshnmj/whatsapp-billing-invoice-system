from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Payment
from .serializers import PaymentSerializer
from django.http import HttpResponse
from .utils import generate_invoice_qr,create_razorpay_order,verify_razorpay_payment,verify_razorpay_webhook
from invoices.models import Invoice
from io import BytesIO
from django.conf import settings
import json

@api_view(['GET','POST'])
def PaymentView(request):
    if request.method == 'GET':
        payment=Payment.objects.all().order_by("-created")
        serializer=PaymentSerializer(payment,many=True)
        return Response(serializer.data,status=201)
    
    if request.method == 'POST':
        serializer=PaymentSerializer(data=request.data)
        if serializer.is_valid():
            payment=serializer.save()
            
            invoice=payment.invoice
            # total_paid=sum(p.amount for p in invoice.payments.all())    
            total_paid=sum(
                p.amount for p in invoice.payments.filter(verified=True)
                )    
            invoice.is_paid=total_paid >= invoice.total
            invoice.save(update_fields=['is_paid'])

            return Response(serializer.data,status=201)
        
        return Response(serializer.errors ,status=400)
    
    
    
#  total_paid=sum(p.amount for p in invoice.payments.all())    # and here the payments is the realted name for the realtionship 


@api_view(['GET'])
def InvoiceQRView(request,invoice_id):
    try:
        invoice=Invoice.objects.get(id=invoice_id)
    except(Invoice.DoesNotExist):
        return Response(
            {"error": "Invoice not found"},
            status=400
        )
    
    qr=generate_invoice_qr(invoice)
    buffer=BytesIO()
    qr.save(buffer,format='PNG')

    return HttpResponse(
        buffer.getvalue(),
        content_type='image/png'
    )

@api_view(['POST'])
def VerifyPaymentView(request,payment_id):
    try:
        payment=Payment.objects.get(id=payment_id)
    except Invoice.DoesNotExist :
        return Response(
            {"error": "Payment not found"},
            status=400
        )
    payment.verified=True
    payment.save()
    
    invoice=payment.invoice
    total=sum(
        p.amount for p in invoice.payments.filter(verified=True)
    )
    invoice.is_paid = total > invoice.total
    invoice.save(update_fields=['is_paid'])

    return Response(
        {"message": "Payment verified successfully"}, 
        status=200
    )
    
@api_view(['POST'])
def CreateRazorpayOrderView(request,invoice_id):
    try:
        invoice=Invoice.objects.get(id=invoice_id)
    except Invoice.DoesNotExist:
        return Response(
            {"error": "Invoice not found"},
            status=400
        )
    
    if invoice.is_paid :
        return Response(
            {"error": "Invoice is already paid"},
            status=400
        )
    
    order=create_razorpay_order(invoice)
    
    Payment.objects.create(
        invoice=invoice,
        amount=invoice.total,
        method='razorpay',
        razorpay_order_id=order['id'],
        verified=False
    )
    
    return Response(
        {
            'order_id' : order['id'],
            'key_id' : settings.RAZORPAY_KEY_ID,
            'amount' : order['amount'],
            'currency' : order['currency'],
            'invoice_id' : str(invoice.id)
        },
        status=200
    )
    
@api_view(['POST'])
def VerifyRazorpayPaymentView(request):
    order_id=request.data.get('razorpay_order_id')
    payment_id=request.data.get('razorpay_payment_id')
    signature=request.data.get('razorpay_signature')

    if not all([order_id,payment_id,signature]):
        return Response(
            {"error": "Missing payment details"},
            status=400
        )
    
    try:
        payment=Payment.objects.get(
            razorpay_order_id=order_id,
            method='razorpay'
        )
        
    except Payment.DoesNotExist:
        return Response(
            {"error": "Payment record not found"},
            status=404
        )
    
    if payment.verified:
        return Response(
            {"message": "Payment already verified"},
            status=200
        )
    
    is_valid=verify_razorpay_payment(
        order_id,
        payment_id,
        signature
    )
    
    if not is_valid:
        return Response(
            {"error": "Invalid payment signature"},
            status=400
        )
    
    payment.razorpay_payment_id=payment_id
    payment.verified=True
    payment.save()
    
    invoice=payment.invoice
    
    total_paid=sum(
        p.amount for p in invoice.payments.filter(verified=True)
    )
    invoice.is_paid=total_paid>invoice.total
    invoice.save(update_fields=['is_paid'])
    
    return Response(
        {"message": "Payment verified successfully"},
        status=200
    )
    
@api_view(['POST'])
def RazorpayWebhookView(request):
    payload=request.body.decode('utf-8')
    signature=request.headers.get('X-Razorpay-Signature')

    if not signature :
        return Response({"error": "Missing signature"},status=400 )
    
    if not verify_razorpay_webhook(payload,signature):
        return Response({"error": "Invalid signature"}, status=400)
    
    data=json.loads(payload)
    event=data.get('event')
    
    if event in ['payment.captured','payment.failed']:
        payment_data=data['payload']['payment']['entity']
        order_id=payment_data['order_id']
        payment_id=payment_data['id']

        try:
            payment=Payment.objects.get(
                razorpay_order_id=order_id,
                method='razorpay'
            )
        except Payment.DoesNotExist:
            return Response(
                {"error": "Payment record not found"},
                status=400
            )
            
        #successfull payment
        if event=='payment.captured':
            razorpay_amount=payment_data['amount']
            expected_amount=int(payment.amount*100)

            if razorpay_amount != expected_amount:
                return Response(
                    {"error": "Payment amount mismatch"},
                    status=400
                )
                
            payment.razorpay_payment_id=payment_id
            payment.status='success'
            payment.verified=True
            payment.save()

            invoice=payment.invoice
            total_paid=sum(p.amount for p in invoice.payments.filter(verified=True))
            invoice.is_paid=total_paid >= invoice.total
            invoice.save(update_fields=['is_paid'])

        #failed payments
        elif event=='payment.failed':
            if payment.status != 'success':
                payment.status='failed'
                payment.save(update_fields=['status'])
            
    return Response(
        {"message": "Webhook received"},
        status=200
    )