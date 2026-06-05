from rest_framework import serializers
from .models import InventoryTransaction


class InventoryTransactionSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_sku = serializers.CharField(source='product.sku', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = InventoryTransaction
        fields = [
            'id', 'product', 'product_name', 'product_sku',
            'transaction_type', 'quantity',
            'user', 'username',
            'notes', 'created_at',
        ]
        read_only_fields = ('user', 'created_at')

    def validate(self, data):
        if data['transaction_type'] == InventoryTransaction.TransactionType.EXPENSE:
            product = data['product']
            if product.current_stock < data['quantity']:
                raise serializers.ValidationError({
                    'quantity': (
                        f'Недостаточно товара на складе. '
                        f'Доступно: {product.current_stock}, '
                        f'запрошено: {data["quantity"]}'
                    )
                })
        return data

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        transaction = super().create(validated_data)

        product = transaction.product
        if transaction.transaction_type == InventoryTransaction.TransactionType.INCOME:
            product.current_stock += transaction.quantity
        else:
            product.current_stock -= transaction.quantity
        product.save(update_fields=['current_stock', 'updated_at'])

        return transaction