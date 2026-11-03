from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.http import FileResponse
from .models import InvoiceItem,Invoice
from .serializers import InvoiceSerializer ,InvoiceItemSerializer
from .utils import generate_invoice_pdf
from django.core.files.base import ContentFile
from django.utils.dateparse import parse_date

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
    
     # Generate the PDF
    pdf_buffer=generate_invoice_pdf(invoice)
    
     # Save the PDF against the invoice
     
    filename=f"{invoice.invoice_number}.pdf"

    invoice.pdf_file.save(
        filename,
        ContentFile(pdf_buffer.getvalue()),
        save=True
        
    )
     # Return the saved PDF as a download
    invoice.pdf_file.open('rb')
    return FileResponse(
        invoice.pdf_file,
        content_type="application/pdf",
        as_attachment=True,
        filename=filename
    )


@api_view(['GET'])
def CustomerInvoiceHistoryView(request,customer_id):
    invoices=Invoice.objects.filter(customer_id=customer_id).order_by('-created')
    serializers=InvoiceSerializer(invoices,many=True)

    return Response(serializers.data,status=201)


# When we create a ForeignKey:
#     customer = models.ForeignKey(Customer, on_delete=models.PROTECT)
# Django automatically provides two ways to access the relationship:
# 1. invoice.customer – Returns the related Customer object.
# 2. invoice.customer_id – Returns only the related Customer's ID.
# We don't define customer_id manually. Django creates it automatically using the ForeignKey field name + _id.

# invoice.customer.name  # Gets customer name
# invoice.customer.id    # Gets customer ID
# invoice.customer_id    # Gets customer ID directly

# customer_id                                             	created__date
# Automatically provided by Django for a ForeignKey.	    Django ORM lookup.
# Single _ is part of the field name.	                    Double __ separates the field and lookup.
# Gets the customer's ID.                                	Filters using only the date part.


# The automatically generated _id syntax is specifically for accessing the ForeignKey's ID.

# Syntax 
# 1. ForeignKey ID syntax (single _)
# model_name.objects.filter(foreignkey_field_id=value)

# 2. ORM lookup syntax (double __)
# model_name.objects.filter(field_name__lookup=value)

@api_view(['GET'])
def DailyInvoiceHistoryView(request):
    date_value=request.query_params.get('date')
    date=parse_date(date_value) if date_value else None 
    
    if date is None:
        return Response(
            {"error": "Please provide a valid date (YYYY-MM-DD)."},
            status=400
        )
    
    invoices=Invoice.objects.filter(created__date=date)
    serializer=InvoiceSerializer(invoices,many=True)
    return Response(serializer.data,status=200)