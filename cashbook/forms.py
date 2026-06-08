from django import forms

from .models import BusinessProfile, CustomerDebt, MoneyRecord


class BusinessProfileForm(forms.ModelForm):
    class Meta:
        model = BusinessProfile
        fields = ["name", "owner_name", "phone", "location", "opening_cash"]


class MoneyRecordForm(forms.ModelForm):
    class Meta:
        model = MoneyRecord
        fields = ["record_type", "amount", "description", "payment_method", "record_date"]
        widgets = {
            "record_date": forms.DateInput(attrs={"type": "date"}),
            "description": forms.TextInput(attrs={"placeholder": "e.g. Sold 3 plates of nshima"}),
        }


class CustomerDebtForm(forms.ModelForm):
    class Meta:
        model = CustomerDebt
        fields = ["customer_name", "phone", "item_or_reason", "amount", "amount_paid", "due_date"]
        widgets = {
            "due_date": forms.DateInput(attrs={"type": "date"}),
            "item_or_reason": forms.TextInput(attrs={"placeholder": "e.g. Hairpiece balance"}),
        }
