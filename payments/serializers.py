from rest_framework import serializers
from .models import Payment
from orders.serializers import OrderSerializer

class PaymentSerializer(serializers.ModelSerializer):
    order = OrderSerializer(read_only=True)

    class Meta:
        model = Payment
        fields = ['id', 'order', 'user', 'payment_method', 'status', 'amount', 'transaction_id', 'created_at']
        read_only_fields = ['id', 'order', 'user', 'status', 'transaction_id', 'created_at']
