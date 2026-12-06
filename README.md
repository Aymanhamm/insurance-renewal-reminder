# Insurance Renewal Reminder System

**Automates car-insurance renewal reminders: upload the client list, and the system sends SMS and makes voice calls before each contract expires.**

Built during an internship at Atlanta Sanad Assurance (Morocco, 2025) to replace manual follow-up of expiring contracts, and used by the operations team.

---

## What it does

1. An employee uploads the Excel file of clients and their contract expiry dates.
2. Every day, a scheduled Celery task reads the latest file and computes the days left before each expiry.
3. **5 days or less** before expiry: the client receives an SMS (in Arabic) with their vehicle and plate number.
4. **2 days or less** before expiry: the client also receives an automated voice call.
5. Every SMS and call is logged, so the team can see who was contacted and when.

Admins manage employee accounts; employees upload files and follow the notifications from the dashboard.

## Tech stack

Python, Django, Celery (worker + beat scheduler), Redis, Pandas / openpyxl, Twilio (SMS and voice), SQLite.

## Excel format

One row per client, with these columns (see `sample_data.xlsx`):

| Client name | Phone number | Type of vehicle | Vehicle brand/model | Vehicle plate number | Expiration date |
| --- | --- | --- | --- | --- | --- |

## Quick start

```bash
git clone https://github.com/Aymanhamm/insurance-renewal-reminder.git
cd insurance-renewal-reminder
python -m venv venv && venv\Scripts\activate      # Windows
pip install -r requirements.txt
copy .env.example .env                            # then set SECRET_KEY (and Twilio keys for real SMS/calls)

python manage.py migrate
python manage.py create_admin
start_services.bat                                # Django + Celery worker + Celery beat (Redis must be running)
```

Without Twilio credentials, the app runs in **demo mode**: SMS and calls are printed to the console instead of being sent.

## Project structure

| Path | Role |
| --- | --- |
| `notifications/tasks.py` | Reads the Excel file, applies the 5-day / 2-day rules, sends SMS and calls via Twilio |
| `notifications/models.py` | Users (admin / employee), uploaded files, notification log |
| `notifications/views.py`, `templates/` | Dashboard, upload, user management |
| `reminder_sys/celery.py` | Celery configuration and daily schedule |

## Author

Ayman Hammouch – [portfolio](https://aymanhamm.github.io) · [GitHub](https://github.com/Aymanhamm)
