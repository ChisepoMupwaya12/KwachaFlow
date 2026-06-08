from django.urls import path

from . import views


urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("records/", views.records, name="records"),
    path("debts/", views.debts, name="debts"),
    path("debts/<int:debt_id>/paid/", views.mark_debt_paid, name="mark_debt_paid"),
    path("reports/", views.reports, name="reports"),
    path("profile/", views.profile, name="profile"),
]
