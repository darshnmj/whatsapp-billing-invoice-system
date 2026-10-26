from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Payment
from .serializers import PaymentSerializer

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
            total_paid=sum(p.amount for p in invoice.payments.all())    
            invoice.is_paid=total_paid >= invoice.total
            invoice.save(update_fields=['is_paid'])

            return Response(serializer.data,status=201)
        
        return Response(serializer.errors ,status=400)
    
    
    
#  total_paid=sum(p.amount for p in invoice.payments.all())    # and here the payments is the realted name for the realtionship 