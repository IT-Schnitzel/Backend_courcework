from django.conf import settings
from django.db import models


class InventoryTransaction(models.Model):
    class TransactionType(models.TextChoices):
        INCOME = 'in', 'Приход'
        EXPENSE = 'out', 'Расход'

    product = models.ForeignKey(
        'products.Product',
        on_delete=models.PROTECT,
        related_name='transactions',
        verbose_name='Товар'
    )
    transaction_type = models.CharField(
        max_length=3,
        choices=TransactionType.choices,
        verbose_name='Тип операции'
    )
    quantity = models.PositiveIntegerField(verbose_name='Количество')
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='transactions',
        verbose_name='Пользователь'
    )
    notes = models.TextField(blank=True, verbose_name='Примечания')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата операции')

    class Meta:
        verbose_name = 'Складская операция'
        verbose_name_plural = 'Складские операции'
        ordering = ['-created_at']

    def __str__(self):
        type_display = 'Приход' if self.transaction_type == 'in' else 'Расход'
        return f'{type_display}: {self.product.name} x{self.quantity}'