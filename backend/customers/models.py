from django.db import models
import uuid

class Customer(models.Model):
    name=models.CharField(max_length=100)
    mobile=models.CharField(max_length=15)
    email=models.EmailField(blank=True)
    address=models.TextField(blank=True)
    created=models.DateTimeField(auto_now_add=True)

    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)

    def __str__(self):
        return self.name