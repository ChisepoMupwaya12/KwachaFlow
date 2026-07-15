import csv
from datetime import timedelta
from decimal import Decimal

from django.contrib import messages
from django.db.models import Q, Sum
from django.http import HttpResponse
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import BusinessProfileForm, CustomerDebtForm, MoneyRecordForm
from .models import BusinessProfile, CustomerDebt, MoneyRecord


def get_business():
    business, _ = BusinessProfile.objects.get_or_create(
        pk=1,
        defaults={
            "name": "KwachaFlow",
            "owner_name": "Business Owner",
            "location": "",
            "currency": "K",
            "tax_rate": 0,
        },
    )
    return business


def money_sum(records, record_type):
    return records.filter(record_type=record_type).aggregate(total=Sum("amount"))["total"] or Decimal("0")


def dashboard(request):
    business = get_business()
    today = timezone.localdate()
    month_start = today.replace(day=1)

    record_form = MoneyRecordForm(prefix="record")
    debt_form = CustomerDebtForm(prefix="debt")

    if request.method == "POST":
        form_kind = request.POST.get("form_kind")
        if form_kind == "record":
            record_form = MoneyRecordForm(request.POST, prefix="record")
            if record_form.is_valid():
                record = record_form.save(commit=False)
                record.business = business
                record.save()
                messages.success(request, "Record saved.")
                return redirect("dashboard")
        elif form_kind == "debt":
            debt_form = CustomerDebtForm(request.POST, prefix="debt")
            if debt_form.is_valid():
                debt = debt_form.save(commit=False)
                debt.business = business
                debt.save()
                messages.success(request, "Customer debt saved.")
                return redirect("dashboard")

    all_records = business.records.all()
    today_records = all_records.filter(record_date=today)
    month_records = all_records.filter(record_date__gte=month_start)

    month_sales = money_sum(month_records, MoneyRecord.SALE)
    month_expenses = money_sum(month_records, MoneyRecord.EXPENSE)
    month_stock = money_sum(month_records, MoneyRecord.STOCK)
    month_withdrawals = money_sum(month_records, MoneyRecord.CASH_OUT)
    month_profit = month_sales - month_expenses - month_stock

    cash_position = business.opening_cash + sum((record.signed_amount for record in all_records), Decimal("0"))
    debt_total = sum((debt.balance for debt in business.debts.filter(status=CustomerDebt.OPEN)), Decimal("0"))

    type_breakdown = []
    for value, label in MoneyRecord.RECORD_TYPES:
        type_breakdown.append({
            "label": label,
            "total": money_sum(month_records, value),
        })

    category_totals = (
        all_records
        .exclude(category="")
        .values("category")
        .annotate(total=Sum("amount"))
        .order_by("-total")[:4]
    )
    max_type_total = max((item["total"] for item in type_breakdown), default=Decimal("1"))
    for item in type_breakdown:
        item["percent"] = int((item["total"] / max_type_total) * 100) if max_type_total else 0

    max_category_total = max((item["total"] for item in category_totals), default=Decimal("1"))
    for item in category_totals:
        item["percent"] = int((item["total"] / max_category_total) * 100) if max_category_total else 0

    context = {
        "business": business,
        "record_form": record_form,
        "debt_form": debt_form,
        "today": today,
        "today_records": today_records[:8],
        "recent_debts": business.debts.all()[:6],
        "metrics": {
            "today_sales": money_sum(today_records, MoneyRecord.SALE),
            "month_sales": month_sales,
            "month_expenses": month_expenses,
            "month_stock": month_stock,
            "month_profit": month_profit,
            "month_withdrawals": month_withdrawals,
            "cash_position": cash_position,
            "debt_total": debt_total,
        },
        "type_breakdown": type_breakdown,
        "category_totals": category_totals,
        "max_type_total": max_type_total,
        "max_category_total": max_category_total,
    }
    return render(request, "cashbook/dashboard.html", context)


def records(request):
    business = get_business()
    record_type = request.GET.get("type", "")
    search = request.GET.get("search", "")
    export = request.GET.get("export") == "csv"
    records_qs = business.records.all()

    if record_type:
        records_qs = records_qs.filter(record_type=record_type)

    if search:
        records_qs = records_qs.filter(
            Q(description__icontains=search)
            | Q(category__icontains=search)
            | Q(payment_method__icontains=search)
        )

    record_total = records_qs.aggregate(total=Sum("amount"))["total"] or Decimal("0")

    if export:
        filename = f"kwachaflow_records_{timezone.localdate()}.csv"
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = f"attachment; filename=\"{filename}\""
        writer = csv.writer(response)
        writer.writerow(["Date", "Type", "Category", "Description", "Payment Method", "Amount"])
        for record in records_qs.order_by("-record_date")[:500]:
            writer.writerow([
                record.record_date,
                record.get_record_type_display(),
                record.category_label,
                record.description,
                record.get_payment_method_display(),
                record.amount,
            ])
        return response

    context = {
        "business": business,
        "records": records_qs[:80],
        "record_type": record_type,
        "record_types": MoneyRecord.RECORD_TYPES,
        "record_count": records_qs.count(),
        "record_total": record_total,
        "search": search,
    }
    return render(request, "cashbook/records.html", context)


def debts(request):
    business = get_business()
    status = request.GET.get("status", "all")
    search = request.GET.get("search", "")
    export = request.GET.get("export") == "csv"
    debts_qs = business.debts.all()

    if status in [CustomerDebt.OPEN, CustomerDebt.PAID]:
        debts_qs = debts_qs.filter(status=status)

    if search:
        debts_qs = debts_qs.filter(
            Q(customer_name__icontains=search)
            | Q(item_or_reason__icontains=search)
            | Q(phone__icontains=search)
        )

    open_total = sum((debt.balance for debt in business.debts.filter(status=CustomerDebt.OPEN)), Decimal("0"))
    overdue_total = sum((debt.balance for debt in debts_qs.filter(due_date__lt=timezone.localdate(), status=CustomerDebt.OPEN)), Decimal("0"))

    if export:
        filename = f"kwachaflow_debts_{timezone.localdate()}.csv"
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = f"attachment; filename=\"{filename}\""
        writer = csv.writer(response)
        writer.writerow(["Customer", "Phone", "Item", "Due Date", "Status", "Balance"])
        for debt in debts_qs.order_by("status", "due_date")[:500]:
            writer.writerow([
                debt.customer_name,
                debt.phone,
                debt.item_or_reason,
                debt.due_date or "",
                debt.get_status_display(),
                debt.balance,
            ])
        return response

    context = {
        "business": business,
        "debts": debts_qs[:80],
        "status": status,
        "search": search,
        "open_total": open_total,
        "overdue_total": overdue_total,
    }
    return render(request, "cashbook/debts.html", context)


@require_POST
def mark_debt_paid(request, debt_id):
    debt = get_object_or_404(CustomerDebt, pk=debt_id, business=get_business())
    debt.amount_paid = debt.amount
    debt.save()
    messages.success(request, f"{debt.customer_name}'s debt was marked paid.")
    return redirect("debts")


def profile(request):
    business = get_business()
    form = BusinessProfileForm(instance=business)

    if request.method == "POST":
        form = BusinessProfileForm(request.POST, instance=business)
        if form.is_valid():
            form.save()
            messages.success(request, "Business profile updated.")
            return redirect("profile")

    return render(request, "cashbook/profile.html", {"business": business, "form": form})


def reports(request):
    business = get_business()
    today = timezone.localdate()
    start = today - timedelta(days=29)
    export = request.GET.get("export") == "csv"
    records_qs = business.records.filter(record_date__gte=start)

    sales = money_sum(records_qs, MoneyRecord.SALE)
    expenses = money_sum(records_qs, MoneyRecord.EXPENSE)
    stock = money_sum(records_qs, MoneyRecord.STOCK)
    withdrawals = money_sum(records_qs, MoneyRecord.CASH_OUT)
    profit = sales - expenses - stock
    report_total = records_qs.aggregate(total=Sum("amount"))["total"] or Decimal("0")

    if export:
        filename = f"kwachaflow_report_{timezone.localdate()}.csv"
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = f"attachment; filename=\"{filename}\""
        writer = csv.writer(response)
        writer.writerow(["Date", "Type", "Category", "Description", "Payment Method", "Amount"])
        for record in records_qs.order_by("-record_date")[:500]:
            writer.writerow([
                record.record_date,
                record.get_record_type_display(),
                record.category_label,
                record.description,
                record.get_payment_method_display(),
                record.amount,
            ])
        return response

    context = {
        "business": business,
        "start": start,
        "today": today,
        "sales": sales,
        "expenses": expenses,
        "stock": stock,
        "withdrawals": withdrawals,
        "profit": profit,
        "records": records_qs[:120],
        "record_count": records_qs.count(),
        "report_total": report_total,
    }
    return render(request, "cashbook/reports.html", context)
