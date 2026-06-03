from decimal import Decimal
from django.db import transaction
from uuid import uuid4
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.decorators import action
from .models import Order, OrderItem, Coupon
from .serializers import OrderSerializer, CouponSerializer
from cart.models import Cart, CartItem
from payments.models import Payment

COD_PAYMENT_METHOD = 'Cash on Delivery'


class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Order.objects.all().order_by('-created_at')
        return Order.objects.filter(user=user).order_by('-created_at')

    def create(self, request, *args, **kwargs):
        user = request.user
        data = request.data
        shipping_address = data.get('shipping_address', '').strip()
        payment_method = COD_PAYMENT_METHOD
        coupon_code = data.get('coupon_code', '').strip().upper()

        if not shipping_address:
            return Response({'error': 'Shipping address is required.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            cart = Cart.objects.get(user=user)
            cart_items = cart.items.select_related('product').all()
        except Cart.DoesNotExist:
            return Response({'error': 'Cart is empty'}, status=status.HTTP_400_BAD_REQUEST)

        if not cart_items.exists():
            return Response({'error': 'Cart is empty'}, status=status.HTTP_400_BAD_REQUEST)

        subtotal = sum(item.product.price * item.quantity for item in cart_items)
        if subtotal <= 0:
            return Response({'error': 'Cart total must be greater than zero.'}, status=status.HTTP_400_BAD_REQUEST)

        for item in cart_items:
            if item.quantity < 1:
                return Response({'error': f'Invalid quantity for {item.product.title}.'}, status=status.HTTP_400_BAD_REQUEST)
            if item.product.stock_quantity < item.quantity:
                return Response({'error': f'Not enough stock for {item.product.title}.'}, status=status.HTTP_400_BAD_REQUEST)

        coupon = None
        discount_amount = Decimal('0.00')
        if coupon_code:
            try:
                coupon = Coupon.objects.get(code=coupon_code)
            except Coupon.DoesNotExist:
                return Response({'error': 'Coupon code is invalid.'}, status=status.HTTP_400_BAD_REQUEST)

            valid, message = coupon.validate_for_order(subtotal)
            if not valid:
                return Response({'error': message}, status=status.HTTP_400_BAD_REQUEST)

            discount_amount = coupon.get_discount_value(subtotal)
            if discount_amount > 0:
                coupon.times_used += 1
                coupon.save()

        delivery_charge = Decimal('0.00') if subtotal > Decimal('500') else Decimal('49.00')
        taxable_amount = max(subtotal - discount_amount, Decimal('0.00'))
        tax = (taxable_amount * Decimal('0.05')).quantize(Decimal('0.01'))
        final_total = (taxable_amount + delivery_charge + tax).quantize(Decimal('0.01'))

        with transaction.atomic():
            order = Order.objects.create(
                user=user,
                status='Pending',
                payment_method=payment_method,
                coupon_code=coupon.code if coupon else '',
                discount_amount=discount_amount,
                total_price=final_total,
                shipping_address=shipping_address,
            )

            for item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    price=item.product.price,
                    quantity=item.quantity,
                )
                item.product.stock_quantity -= item.quantity
                item.product.save(update_fields=['stock_quantity', 'updated_at'])

            payment_status = 'Pending'
            transaction_id = f"COD-{uuid4().hex[:12].upper()}"

            Payment.objects.create(
                order=order,
                user=user,
                payment_method=payment_method,
                status=payment_status,
                amount=final_total,
                transaction_id=transaction_id,
            )

            cart_items.delete()

        serializer = self.get_serializer(order)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def validate_coupon(self, request):
        code = request.query_params.get('code', '').strip().upper()
        if not code:
            return Response({'error': 'Coupon code is required.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            coupon = Coupon.objects.get(code=code)
        except Coupon.DoesNotExist:
            return Response({'error': 'Coupon code is invalid.'}, status=status.HTTP_404_NOT_FOUND)

        subtotal = 0
        try:
            cart = Cart.objects.get(user=request.user)
            subtotal = sum(item.product.price * item.quantity for item in cart.items.select_related('product').all())
        except Cart.DoesNotExist:
            pass

        valid, message = coupon.validate_for_order(subtotal)
        if not valid:
            return Response({'error': message}, status=status.HTTP_400_BAD_REQUEST)

        discount_value = coupon.get_discount_value(subtotal)
        serializer = CouponSerializer(coupon)
        return Response({
            'coupon': serializer.data,
            'discount_value': discount_value,
            'subtotal': subtotal,
            'final_total': max(subtotal - discount_value, 0),
        })

    @action(detail=True, methods=['patch'], permission_classes=[IsAdminUser])
    def update_status(self, request, pk=None):
        order = self.get_object()
        new_status = request.data.get('status')
        valid_statuses = ['Pending', 'Processing', 'Shipped', 'Delivered', 'Cancelled']
        if new_status not in valid_statuses:
            return Response({'error': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)
        order.status = new_status
        order.save()
        return Response({'message': 'Status updated', 'status': order.status})

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def cancel(self, request, pk=None):
        order = self.get_object()
        if order.user != request.user and not request.user.is_staff:
            return Response({'error': 'You do not have permission to cancel this order.'}, status=status.HTTP_403_FORBIDDEN)
        if not order.can_cancel:
            return Response({'error': f'Orders with status {order.status} cannot be cancelled.'}, status=status.HTTP_400_BAD_REQUEST)

        reason = request.data.get('reason', '').strip()
        if len(reason) > 500:
            return Response({'error': 'Cancellation reason must be 500 characters or less.'}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            order.status = 'Cancelled'
            order.cancellation_reason = reason or 'Cancelled by customer'
            order.cancelled_at = timezone.now()
            order.cancelled_by = request.user
            order.save(update_fields=['status', 'cancellation_reason', 'cancelled_at', 'cancelled_by', 'updated_at'])

            for item in order.items.select_related('product').all():
                item.product.stock_quantity += item.quantity
                item.product.save(update_fields=['stock_quantity', 'updated_at'])

            payment = getattr(order, 'payment', None)
            if payment and payment.status == 'Pending':
                payment.status = 'Cancelled'
                payment.save(update_fields=['status'])

        serializer = self.get_serializer(order)
        return Response(serializer.data, status=status.HTTP_200_OK)


class CouponViewSet(viewsets.ModelViewSet):
    queryset = Coupon.objects.all().order_by('-id')
    serializer_class = CouponSerializer
    permission_classes = [IsAdminUser]
