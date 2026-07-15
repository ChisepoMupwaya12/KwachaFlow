from django import forms
import re


class PhoneVerificationForm(forms.Form):
    phone_number = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+260 976 123456',
            'type': 'tel',
        }),
        label='Phone Number'
    )

    def clean_phone_number(self):
        phone = self.cleaned_data.get('phone_number')
        # Remove spaces and special characters
        phone = re.sub(r'[\s\-\(\)]+', '', phone)
        
        # Validate phone number format
        if not re.match(r'^\+?[1-9]\d{1,14}$', phone):
            raise forms.ValidationError('Invalid phone number format. Use format: +260976123456')
        
        return phone


