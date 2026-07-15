from django.contrib import admin
from .models import PhoneVerification, UserPhoneProfile


@admin.register(PhoneVerification)
class PhoneVerificationAdmin(admin.ModelAdmin):
    list_display = ('phone_number', 'is_verified', 'is_otp_locked', 'created_at')
    list_filter = ('is_verified', 'created_at')
    search_fields = ('phone_number',)
    readonly_fields = ('otp_code', 'created_at', 'updated_at', 'expires_at')


@admin.register(UserPhoneProfile)
class UserPhoneProfileAdmin(admin.ModelAdmin):
    list_display = ('phone_number', 'is_active', 'created_at', 'last_login')
    list_filter = ('is_active', 'created_at')
    search_fields = ('phone_number', 'user_email')
