from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import InvoiceItem,Invoice
from .serializers import InvoiceSerializer ,InvoiceItemSerializer

@api_view(['GET','POST'])
def InvoiceView(request):

    if request.method == 'GET':
        invoice=Invoice.objects.all().order_by("-created")
        serializer=InvoiceSerializer(invoice,many=True)
        return Response(serializer.data,status=201)

    if request.method == 'POST':
        serializer=InvoiceSerializer(data=request.data)
        
        if serializer.is_valid():
            serializer.save()
            
            return Response(serializer.data,status=201)
        
        return Response(serializer.errors,status=400)

        
    
