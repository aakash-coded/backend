from decimal import Decimal

from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from authentication.models import User
from cart.models import Cart, CartItem
from payments.models import Payment
from orders.models import Order, OrderItem
from products.models import Category, Product


class OrderCheckoutTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='paperbuyer',
            email='buyer@example.com',
            password='test-pass-123',
        )
        self.category = Category.objects.create(name='Paper Products')
        self.product = Product.objects.create(
            category=self.category,
            title='A4 Copier Paper',
            description='Premium white copier paper.',
            price=Decimal('250.00'),
            stock_quantity=10,
            sku='A4-COPIER-TEST',
        )
        self.cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=self.cart, product=self.product, quantity=2)
        self.client.force_authenticate(user=self.user)

    def test_checkout_always_creates_cash_on_delivery_payment(self):
        response = self.client.post(
            '/api/orders/',
            {
                'shipping_address': '12 Paper Street, Chennai',
                'payment_method': 'Credit Card',
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['payment_method'], 'Cash on Delivery')
        self.assertEqual(response.data['payment_status'], 'Pending')
        self.assertTrue(response.data['transaction_id'].startswith('COD-'))

        payment = Payment.objects.get(order_id=response.data['id'])
        self.assertEqual(payment.payment_method, 'Cash on Delivery')
        self.assertEqual(payment.status, 'Pending')
        self.assertTrue(payment.transaction_id.startswith('COD-'))

        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_quantity, 8)

    def test_customer_can_cancel_pending_order(self):
        order = Order.objects.create(
            user=self.user,
            status='Pending',
            payment_method='Cash on Delivery',
            total_price=Decimal('525.00'),
            shipping_address='Coimbatore, Tamil Nadu',
        )
        OrderItem.objects.create(
            order=order,
            product=self.product,
            price=self.product.price,
            quantity=2,
        )
        Payment.objects.create(
            order=order,
            user=self.user,
            payment_method='Cash on Delivery',
            status='Pending',
            amount=order.total_price,
            transaction_id='COD-CANCELTEST',
        )
        self.product.stock_quantity = 8
        self.product.save(update_fields=['stock_quantity'])

        response = self.client.post(
            f'/api/orders/{order.id}/cancel/',
            {'reason': 'Ordered by mistake'},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'Cancelled')
        self.assertFalse(response.data['can_cancel'])
        self.assertEqual(response.data['cancellation_reason'], 'Ordered by mistake')
        self.assertIsNotNone(response.data['cancelled_at'])

        order.refresh_from_db()
        self.assertEqual(order.status, 'Cancelled')
        self.assertEqual(order.cancelled_by, self.user)

        payment = Payment.objects.get(order=order)
        self.assertEqual(payment.status, 'Cancelled')

        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_quantity, 10)
