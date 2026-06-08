# KwachaFlow

A mobile-first bookkeeping MVP for informal and small businesses in Zambia.

KwachaFlow helps market sellers, salons, barbershops, food vendors, thrift sellers,
poultry traders, and small shops understand their money without needing a full
accounting background.

## What it does

- Records daily sales, expenses, stock purchases, cash additions, and owner withdrawals.
- Tracks customers who owe money.
- Shows today sales, monthly sales, simple profit, cash position, and open debt.
- Provides record history, debt list, 30-day report, and business profile setup.

## Tech stack

- Python
- Django
- SQLite for local development
- HTML templates
- CSS

## Run locally

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install django
python manage.py migrate
python manage.py runserver 127.0.0.1:8001
```

Open `http://127.0.0.1:8001/`.

## Main screens

- Dashboard: quick entry and business summary
- Records: money movement history
- Debts: customer credit tracking
- Reports: 30-day simple profit view
- Profile: business identity and opening cash setup

## Product direction

The goal is not a complex accounting system. The first user should be a market seller, salon owner, food vendor, thrift seller, poultry trader, or small shop owner who needs to know whether the business is actually making money.

## Next product milestones

- Add user accounts so each business has private data.
- Add CSV export for records and reports.
- Add mobile-money-style payment labels for Zambia.
- Add offline-friendly data entry.
- Add WhatsApp reminders for customer debts.
