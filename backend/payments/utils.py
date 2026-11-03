from urllib.parse import urlencode
from django.conf import settings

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