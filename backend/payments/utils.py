from urllib.parse import urlencode
from django.conf import settings

import razorpay

import qrcode

def generate_upi_qr(upi_link):
    qr=qrcode.make(upi_link)
    return qr


def create_upi_payment_link(invoice):
    params = {
        'pa' : settings.MERCHANT_UPI_ID,
        'pn' : settings.MERCHANT_NAME,
        'am' : f'{invoice.total : .2f}',
        'cu' : 'INR',
        'tn' : f'Invoice {invoice.invoice_number}',
    }
    
    return 'upi://pay?' + urlencode(params) 

def generate_invoice_qr(invoice):
    upi_link=create_upi_payment_link(invoice)
    qr=generate_upi_qr(upi_link)
    return qr



# Key	Meaning     	    Example
# pa	Payee address       (merchant UPI ID)	merchant@upi
# pn	Payee name	        Darshan Store
# am	Amount to pay	    1500.00
# cu	Currency	        INR
# tn	Transaction note	Invoice INV001
# Generated UPI link
# Payment link

# Example (URL-encoded)

# upi://pay?pa=merchant%40upi&pn=Darshan+Store&am=1500.00&cu=INR&tn=Invoice+INV001

# upi://pay? is the standard UPI payment URI format used to initiate UPI payments.

client=razorpay.Client(
    auth=(
        settings.RAZORPAY_KEY_ID,
        settings.RAZORPAY_KEY_SECRET
    )
)

def create_razorpay_order(invoice):
    amount_in_paise=int(invoice.total * 100)

    order_data={
        'amount' : amount_in_paise,
        'currency' : 'INR',
        'receipt' : invoice.invoice_number,
        'notes' : {
            'invoice_id' : str(invoice.id),
            'customer_name' : invoice.customer.name
        }
    }
    
    order=client.order.create(data=order_data)

    return order 


def verify_razorpay_payment(order_id,payment_id,signature):

    params={
        'razorpay_order_id':order_id,
        'razorpay_payment_id':payment_id,
        'razorpay_signature':signature
    }
    
    try:
        client.utility.verify_payment_signature(params)
        return True
    except razorpay.errors.SignatureVerificationError:
        return False
    
def verify_razorpay_webhook(payload,signature):
    try:
        client.utility.verify_webhook_signature(
            payload,
            signature,
            settings.RAZORPAY_WEBHOOK_SECRET
        )
        return True
    except razorpay.errors.SignatureVerificationErorr:
        return False