# mysiteF25 (Django POC)

Small eBook/library proof‑of‑concept built with Django 6.0.1. Models include `Publisher`, `Book`, `Member` (extends `User`), and `Order`, with a basic public list/detail view and Django admin customizations.

## Quick start
1. Create or recreate the virtual environment (optional but recommended):
   ```
   python -m venv .venv
   .\.venv\Scripts\activate
   pip install django==6.0.1
   ```
2. Apply migrations:
   ```
   python manage.py migrate
   ```
3. Create a superuser for the admin:
   ```
   python manage.py createsuperuser
   ```
4. Run the dev server:
   ```
   python manage.py runserver
   ```
5. Visit:
   - Public site: http://127.0.0.1:8000/
   - Admin: http://127.0.0.1:8000/admin/

## Admin highlights (Lab 10)
- `BookAdmin`: grouped fields `(title, category, publisher)` and `(num_pages, price, num_reviews)`; list shows title, category, price.
- `OrderAdmin`: form shows books on the first row, then `(member, order_type, order_date)`; list shows id, member, order type, order date, and total items.
- `Member` has a custom verbose name; `Book` includes `num_reviews`.

## Notes
- Default primary key type set to `BigAutoField` in `settings.py`.
- SQLite database (`db.sqlite3`) is ignored by git by default.
