from django.contrib import admin

from .models import BusinessProfile, CustomerDebt, MoneyRecord


@admin.register(BusinessProfile)
class BusinessProfileAdmin(admin.ModelAdmin):
    list_display = ("name", "owner_name", "phone", "location", "opening_cash")


@admin.register(MoneyRecord)
class MoneyRecordAdmin(admin.ModelAdmin):
    list_display = ("record_date", "record_type", "description", "amount", "payment_method")
    list_filter = ("record_type", "payment_method", "record_date")
    search_fields = ("description",)


@admin.register(CustomerDebt)
class CustomerDebtAdmin(admin.ModelAdmin):
    list_display = ("customer_name", "item_or_reason", "amount", "amount_paid", "status", "due_date")
    list_filter = ("status", "due_date")
    search_fields = ("customer_name", "phone", "item_or_reason")
