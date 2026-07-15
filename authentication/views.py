from django.shortcuts import render, redirect
from django.views import View
from django.contrib import messages
from .forms import PhoneVerificationForm


class PhoneLoginView(View):
    """View for entering phone number"""
    template_name = 'authentication/phone_login.html'
    form_class = PhoneVerificationForm

    def get(self, request):
        form = self.form_class()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            phone = form.cleaned_data['phone_number']
            request.session['phone_number'] = phone
            request.session['phone_verified'] = True
            request.session['verified_phone'] = phone
            messages.success(request, f'Logged in as {phone}')
            return redirect('dashboard')

        return render(request, self.template_name, {'form': form})


class LogoutView(View):
    """View to logout user"""

    def post(self, request):
        request.session.clear()
        messages.success(request, 'Logged out successfully')
        return redirect('phone_login')
