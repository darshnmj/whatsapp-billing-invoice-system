from rest_framework import serializers
from .models import InvoiceItem, Invoice


class InvoiceItemSerializer(serializers.ModelSerializer):
    # DRF encounters subtotal = serializers.ReadOnlyField() and reads item.subtotal.
    # Python executes the property method and returns quantity * unit_price.
    
    subtotal = serializers.ReadOnlyField()
    class Meta:
        model=InvoiceItem
        fields='__all__'
        read_only_fields = ("invoice",)

    def validate_quantity(self,value):
        if value < 0:
            raise serializers.ValidationError("Quantity must be greater than zero.")
        return value

            
    def validate_unit_price(self,value):
        if value < 0:
            raise serializers.ValidationError("Price cannot be negative.")
        return value
    
    
class InvoiceSerializer(serializers.ModelSerializer):
    # related_name="items" lets us access related invoice items using invoice.items.all() menas simply we needs the multiple items also in json so we get it using the realted name  without it, Django uses invoice.invoiceitem_set.all() by default.

    total=serializers.ReadOnlyField()
    items = InvoiceItemSerializer(many=True)   
    
    customer_name=serializers.CharField(
        source='customer.name',
        read_only=True
    ) 
    class Meta:
        model=Invoice
        fields='__all__'
        
        
    def create(self, validated_data):
        # Extract the items list and remove it from invoice data.
        items_data=validated_data.pop("items")
        # Create and save the invoice using the remaining data.
        invoice=Invoice.objects.create(**validated_data)
        # Loop through each item and save it linked to the invoice.
        for item_data in items_data:
            InvoiceItem.objects.create(invoice=invoice,**item_data) 
        # Return the created invoice object.
        return invoice
        
    
# 1. is_valid() validates the incoming data.
# 2. save() checks whether the serializer already has an object.
# 3. If it's a new object, DRF calls create(validated_data).
# 4. Your custom create() saves the invoice and its items.