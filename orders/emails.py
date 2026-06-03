import threading
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings

class EmailThread(threading.Thread):
    def __init__(self, email):
        self.email = email
        threading.Thread.__init__(self)

    def run(self):
        try:
            self.email.send()
        except Exception as e:
            print(f"Error sending email: {e}")

def send_order_confirmation(order):
    subject = f"Order Confirmation - #{order.id} - Sri Thanam Papers"
    
    # We create a simple HTML template inline or using django templates
    # For simplicity, we will just construct an HTML string here
    html_content = f"""
    <html>
        <body style="font-family: Arial, sans-serif; color: #333;">
            <div style="max-width: 600px; margin: auto; border: 1px solid #e2e8f0; border-radius: 8px; overflow: hidden;">
                <div style="background-color: #1b5e20; color: white; padding: 20px; text-align: center;">
                    <h2>Thank you for your order!</h2>
                </div>
                <div style="padding: 20px;">
                    <p>Hi {order.user.username},</p>
                    <p>We have successfully received your order <strong>#{order.id}</strong>.</p>
                    <p>Your payment has been confirmed and we are now processing your order.</p>
                    
                    <h3>Order Details</h3>
                    <p><strong>Total:</strong> ₹{order.total_price}</p>
                    <p><strong>Shipping Address:</strong><br/>{order.shipping_address}</p>
                    
                    <hr style="border-top: 1px solid #eee;" />
                    <p style="font-size: 12px; color: #777;">If you have any questions, reply to this email or contact our support.</p>
                </div>
            </div>
        </body>
    </html>
    """
    
    text_content = strip_tags(html_content)
    
    email = EmailMultiAlternatives(
        subject=subject,
        body=text_content,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[order.user.email]
    )
    email.attach_alternative(html_content, "text/html")
    
    # Send email asynchronously using a thread
    EmailThread(email).start()
