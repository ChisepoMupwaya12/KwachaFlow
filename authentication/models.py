from django.db import models
from django.utils import timezone
from datetime import timedelta
import random
import string


class PhoneVerification(models.Model):
    phone_number = models.CharField(max_length=20, unique=True)
    otp_code = models.CharField(max_length=6)
    otp_attempts = models.IntegerField(default=0)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField()

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.phone_number} - {'Verified' if self.is_verified else 'Pending'}"

    @staticmethod
    def generate_otp():
        """Generate a 6-digit OTP"""
        return ''.join(random.choices(string.digits, k=6))

    def is_otp_valid(self):
        """Check if OTP has not expired"""
        return timezone.now() < self.expires_at

    def is_otp_locked(self):
        """Check if OTP attempts exceeded limit (5 attempts)"""
        return self.otp_attempts >= 5

    def send_otp(self):
        """Generate and send OTP (integrate with SMS service)"""
        self.otp_code = self.generate_otp()
        self.otp_attempts = 0
        self.expires_at = timezone.now() + timedelta(minutes=15)
        self.save()
        
        # TODO: Integrate with SMS service (Twilio, AfricasTalking, etc.)
        # For now, we'll log it or send to a webhook
        print(f"OTP for {self.phone_number}: {self.otp_code}")
        return self.otp_code

    def verify_otp(self, otp_input):
        """Verify the OTP entered by user"""
        if self.is_otp_locked():
            return False, "Too many attempts. Please try again later."
        
        if not self.is_otp_valid():
            return False, "OTP has expired. Request a new one."
        
        if self.otp_code != otp_input:
            self.otp_attempts += 1
            self.save()
            return False, f"Invalid OTP. {5 - self.otp_attempts} attempts remaining."
        
        self.is_verified = True
        self.otp_attempts = 0
        self.save()
        return True, "Phone number verified successfully!"


class UserPhoneProfile(models.Model):
    phone_number = models.CharField(max_length=20, unique=True)
    user_email = models.EmailField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"{self.phone_number}"
