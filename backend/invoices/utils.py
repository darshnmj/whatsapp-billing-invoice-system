from reportlab.pdfgen import canvas
from io import BytesIO

def generate_invoice_pdf(invoice):
    buffer=BytesIO()
    pdf=canvas.Canvas(buffer)

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, 800, "INVOICE")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, 770, f"Invoice Number: {invoice.invoice_number}")
    pdf.drawString(50, 750, f"Customer: {invoice.customer.name}")

    y=710
    
    for item in invoice.items.all():
        pdf.drawString(
            50, y,
            f"{item.item_name} | Qty: {item.quantity} | "
            f"Price: {item.unit_price} | Subtotal: {item.subtotal}"
        )
        y -= 25
        
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y - 10, f"Total: {invoice.total}")
    
    pdf.save()
    buffer.seek(0)

    return buffer
        
    