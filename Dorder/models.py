from django.db import models
from django.conf import settings
from Dstore.models import Product

class Order(models.Model):
    STATUS_CHOICES = (
        ('cart', 'سبد خرید'),
        ('pending', 'در انتظار پرداخت'),
        ('sandbox_paid', 'پرداخت آزمایشی موفق'),
        ('completed', 'تکمیل شده'),
        ('canceled', 'لغو شده'),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='cart')
    # sandbox_reference = models.UUIDField(null=True, blank=True, unique=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user'], condition=models.Q(status='cart'),
                name='dorder_one_open_cart_per_user',
            ),
        ]

    def __str__(self):
        return f"سفارش {self.id} - {self.user.username} ({self.get_status_display()})"

    def get_total_price(self):
        return sum(item.get_cost() for item in self.items.all())


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    player_uid = models.CharField(max_length=24, blank=True, default='')
    player_name = models.CharField(max_length=80, blank=True, default='')
    supercell_email = models.EmailField(blank=True, default='')
    price = models.DecimalField(max_digits=12, decimal_places=0) # قیمت لحظه خرید

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['order', 'product', 'player_uid', 'supercell_email'],
                name='dorder_one_line_per_recipient_product',
            ),
        ]

    def __str__(self):
        return f"{self.quantity} x {self.product.title}"

    def get_cost(self):
        return self.price * self.quantity

