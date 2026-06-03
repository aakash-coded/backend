from rest_framework import serializers
from .models import Order, OrderItem, Coupon
from products.serializers import ProductSerializer


class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)

    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'price', 'quantity']


class CouponSerializer(serializers.ModelSerializer):
    class Meta:
        model = Coupon
        fields = ['id', 'code', 'discount_percent', 'discount_amount', 'min_order_value', 'usage_limit', 'times_used', 'active', 'expires_at', 'description']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    user_name = serializers.CharField(source='user.username', read_only=True)
    payment_status = serializers.SerializerMethodField()
    transaction_id = serializers.SerializerMethodField()
    can_cancel = serializers.BooleanField(read_only=True)
    cancelled_by_name = serializers.CharField(source='cancelled_by.username', read_only=True)

    class Meta:
        model = Order
        fields = [
            'id',
            'user_name',
            'status',
            'payment_method',
            'payment_status',
            'transaction_id',
            'can_cancel',
            'coupon_code',
            'discount_amount',
            'total_price',
            'shipping_address',
            'cancellation_reason',
            'cancelled_at',
            'cancelled_by_name',
            'created_at',
            'updated_at',
            'items',
        ]
        read_only_fields = [
            'id',
            'user_name',
            'can_cancel',
            'cancelled_by_name',
            'created_at',
            'updated_at',
        ]

    def get_payment_status(self, obj):
        return getattr(getattr(obj, 'payment', None), 'status', None)

    def get_transaction_id(self, obj):
        return getattr(getattr(obj, 'payment', None), 'transaction_id', None)
