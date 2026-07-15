from django.shortcuts import redirect
from django.urls import reverse


class PhoneVerificationRequiredMiddleware:
    """
    Middleware to ensure users have verified their phone number
    before accessing protected views.
    """
    
    # Routes that don't require phone verification
    ALLOWED_PATHS = [
        '/auth/login/',
        '/auth/logout/',
        '/admin/',
        '/static/',
        '/favicon.ico',
        '/manifest.webmanifest',
        '/service-worker.js',
    ]
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Check if path is allowed without verification
        if any(request.path.startswith(path) for path in self.ALLOWED_PATHS):
            return self.get_response(request)
        
        # Check if user has verified their phone
        if not request.session.get('phone_verified'):
            return redirect('phone_login')
        
        response = self.get_response(request)
        return response
