from django.db import models
import uuid
from customers.models import Customer

class Invoice(models.Model):
    customer=models.ForeignKey(Customer,on_delete=models.PROTECT,related_name="invoices")
    invoice_number=models.CharField(max_length=50,unique=True)
    created=models.DateTimeField(auto_now_add=True)
    is_paid=models.BooleanField(default=False)
    
    pdf_file=models.FileField(upload_to='invoices/',blank=True,null=True)
    
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    
    @property
    def total(self):
        return sum(item.subtotal for item in self.items.all())
    
    def __str__(self):
        return self.invoice_number
    

class InvoiceItem(models.Model):
    invoice=models.ForeignKey(Invoice,on_delete=models.CASCADE,related_name="items")
    item_name=models.CharField(max_length=200)
    quantity=models.PositiveIntegerField()
    unit_price=models.DecimalField(max_digits=10,decimal_places=2)

    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)

    @property
    def subtotal(self):
        return self.quantity * self.unit_price
    
    
    
    def __str__(self):
        return self.item_name
    
    
    