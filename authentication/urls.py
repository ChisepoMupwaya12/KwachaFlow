from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.PhoneLoginView.as_view(), name='phone_login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
]
