from decimal import Decimal

from django.db import models
from django.utils import timezone


class BusinessProfile(models.Model):
    name = models.CharField(max_length=140, default="KwachaFlow")
    owner_name = models.CharField(max_length=140, blank=True)
    phone = models.CharField(max_length=40, blank=True)
    location = models.CharField(max_length=120, blank=True)
    currency = models.CharField(max_length=8, default="K")
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    opening_cash = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class MoneyRecord(models.Model):
    SALE = "sale"
    EXPENSE = "expense"
    STOCK = "stock"
    CASH_IN = "cash_in"
    CASH_OUT = "cash_out"

    RECORD_TYPES = [
        (SALE, "Sale"),
        (EXPENSE, "Expense"),
        (STOCK, "Stock bought"),
        (CASH_IN, "Cash added"),
        (CASH_OUT, "Owner withdrawal"),
    ]

    CASH = "cash"
    MOBILE_MONEY = "mobile_money"
    BANK = "bank"

    PAYMENT_METHODS = [
        (CASH, "Cash"),
        (MOBILE_MONEY, "Mobile money"),
        (BANK, "Bank"),
    ]

    business = models.ForeignKey(BusinessProfile, on_delete=models.CASCADE, related_name="records")
    record_type = models.CharField(max_length=20, choices=RECORD_TYPES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.CharField(max_length=220)
    category = models.CharField(max_length=100, blank=True)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS, default=CASH)
    record_date = models.DateField(default=timezone.localdate)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-record_date", "-created_at"]

    def __str__(self):
        return f"{self.category_label} - {self.amount_display}"

    @property
    def category_label(self):
        return self.category or self.get_record_type_display()

    @property
    def amount_display(self):
        return f"{self.amount}"

    @property
    def signed_amount(self):
        if self.record_type in [self.SALE, self.CASH_IN]:
            return self.amount
        return self.amount * Decimal("-1")


class CustomerDebt(models.Model):
    OPEN = "open"
    PAID = "paid"

    STATUS_CHOICES = [
        (OPEN, "Open"),
        (PAID, "Paid"),
    ]

    business = models.ForeignKey(BusinessProfile, on_delete=models.CASCADE, related_name="debts")
    customer_name = models.CharField(max_length=140)
    phone = models.CharField(max_length=40, blank=True)
    item_or_reason = models.CharField(max_length=220)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    amount_paid = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    due_date = models.DateField(blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=OPEN)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["status", "due_date", "-created_at"]

    def __str__(self):
        return f"{self.customer_name} owes K{self.balance}"

    @property
    def balance(self):
        balance = self.amount - self.amount_paid
        return max(balance, Decimal("0"))

    @property
    def is_overdue(self):
        return self.due_date and self.balance > 0 and self.due_date < timezone.localdate()

    def save(self, *args, **kwargs):
        self.status = self.PAID if self.balance <= 0 else self.OPEN
        super().save(*args, **kwargs)
