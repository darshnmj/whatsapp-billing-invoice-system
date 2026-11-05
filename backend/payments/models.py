from django.db import models
from invoices.models import Invoice
import uuid
# Create your models here.

class Payment(models.Model):
    Payment_method=[
        ('cash','Cash'),
        ('upi','UPI'),
        ('card','Card'),
        ("razorpay", "Razorpay"),
    ]
    
    invoice=models.ForeignKey(Invoice,on_delete=models.PROTECT,related_name='payments')
    amount=models.DecimalField(max_digits=10, decimal_places=2)
    method=models.CharField(max_length=10 ,choices=Payment_method)
    created=models.DateTimeField(auto_now_add=True)
    verified=models.BooleanField(default=False)
    
    razorpay_order_id=models.CharField(
        max_length=100,
        unique=True,
        null=True,
        blank=True
    )
    
    razorpay_payment_id=models.CharField(
        max_length=100,
        unique=True,
        null=True,
        blank=True
    )

    status_choice = [
        ('pending', 'Pending'),
        ('success', 'Success'),
        ('failed', 'Failed'),
    ]

    status = models.CharField(
        max_length=10,
        choices=status_choice,
        default='pending'
    )

    id=models.UUIDField(primary_key=True, default=uuid.uuid4,editable=False)

    def __str__(self):
        return f"{self.method} - {self.amount}"
