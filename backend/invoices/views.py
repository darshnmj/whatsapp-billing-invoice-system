from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.http import FileResponse
from .models import InvoiceItem,Invoice
from .serializers import InvoiceSerializer ,InvoiceItemSerializer
from .utils import generate_invoice_pdf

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

        
@api_view(['GET']) 
def InvoicePdfView(request,invoice_id):
    try:
        invoice=Invoice.objects.get(id=invoice_id)
    except(Invoice.DoesNotExist):
        return Response({"error" :  "Invoice not found" },status=400)
    
    pdf_buffer=generate_invoice_pdf(invoice)
    response=FileResponse(
        pdf_buffer,
        content_type="application/pdf",
        as_attachment=True,
        filename=f"{invoice.invoice_number}.pdf"
    )
    return response