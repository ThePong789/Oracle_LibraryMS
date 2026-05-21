# 📚 LibraryOS — Library Management System
### Oracle + Django REST Framework + Bootstrap 5 Frontend

---

## 📁 Project Structure

```
library_system/
├── backend/                        ← Django project
│   ├── library_project/
│   │   ├── settings.py             ← Django config + Oracle DB
│   │   └── urls.py                 ← Root URL router
│   ├── accounts/                   ← Users, Members, Staff, Roles
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── permissions.py
│   │   └── urls.py
│   ├── books/                      ← Books, Categories, Authors, Publishers, Copies
│   ├── loans/                      ← Loans, LoanDetails, LoanProcess
│   ├── reservations/               ← Reservations
│   ├── fines/                      ← Fines (auto-calculated)
│   └── dashboard/                  ← Stats API
│
├── frontend/                       ← Pure HTML/CSS/JS + Bootstrap 5
│   ├── index.html                  ← Login page
│   ├── dashboard.html              ← Admin & Staff dashboard
│   ├── member-dashboard.html       ← Member portal
│   ├── css/
│   │   └── style.css               ← Shared styles
│   └── js/
│       └── api.js                  ← JWT + API utility
│
├── Library_Management_System2.sql  ← Oracle schema (run this first)
├── requirements.txt
└── .env.example
```

---

## ⚙️ Installation Guide

### Step 1 — Oracle Database Setup

```sql
-- 1. Login as SYSDBA and create the library user:
CREATE USER library_user IDENTIFIED BY library_pass;
GRANT CONNECT, RESOURCE, CREATE SESSION TO library_user;
GRANT CREATE TABLE, CREATE SEQUENCE, CREATE TRIGGER TO library_user;
GRANT CREATE VIEW, CREATE PROCEDURE TO library_user;
ALTER USER library_user QUOTA UNLIMITED ON USERS;

-- 2. Connect as library_user and run the SQL file:
@Library_Management_System2.sql
```

---

### Step 2 — Python Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

### Step 3 — Environment Variables

Copy `.env.example` to `.env` and fill in your Oracle credentials:

```env
SECRET_KEY=django-insecure-change-me-in-production
DEBUG=True
ORACLE_SERVICE_NAME=XEPDB1
ORACLE_USER=library_user
ORACLE_PASSWORD=library_pass
ORACLE_HOST=localhost
ORACLE_PORT=1521
```

---

### Step 4 — Oracle Instant Client (required for oracledb)

Download from: https://www.oracle.com/database/technologies/instant-client/downloads.html

```python
# Add to settings.py if using thick mode:
import oracledb
oracledb.init_oracle_client(lib_dir=r"C:\oracle\instantclient_21_9")
```

---

### Step 5 — Run Migrations

```bash
cd backend

# Django will create tables using Oracle sequences (GENERATED AS IDENTITY)
python manage.py migrate

# Create Django superuser (optional, for /admin/ panel)
python manage.py createsuperuser
```

---

### Step 6 — Create Initial Roles (run once in Django shell)

```bash
python manage.py shell
```

```python
from accounts.models import Role, MembershipType

# Roles (must match Oracle data)
Role.objects.get_or_create(role_name='admin',  defaults={'description':'System administrator'})
Role.objects.get_or_create(role_name='staff',  defaults={'description':'Library staff'})
Role.objects.get_or_create(role_name='member', defaults={'description':'Library member'})

# Membership types
MembershipType.objects.get_or_create(type_name='Student', defaults={'max_books_allowed':3,  'loan_duration_days':14})
MembershipType.objects.get_or_create(type_name='Staff',   defaults={'max_books_allowed':5,  'loan_duration_days':30})
MembershipType.objects.get_or_create(type_name='VIP',     defaults={'max_books_allowed':10, 'loan_duration_days':60})

print("Done!")
```

---

### Step 7 — Create Admin User

```python
# In Django shell:
from accounts.models import Role, Staff, User

admin_role = Role.objects.get(role_name='admin')
staff_obj  = Staff.objects.create(full_name='Admin User', job_title='System Admin', email='admin@library.com')

User.objects.create_user(
    username='admin01',
    email='admin@library.com',
    password='admin123',
    role=admin_role,
    staff=staff_obj,
    is_staff=True,
)
print("Admin created: admin01 / admin123")
```

---

### Step 8 — Start the Server

```bash
cd backend
python manage.py runserver 0.0.0.0:8000
```

---

### Step 9 — Open the Frontend

Open `frontend/index.html` in your browser, or serve it:

```bash
cd frontend
python -m http.server 5500
# Then open: http://localhost:5500
```

**Default login credentials:**
| Username | Password  | Role   |
|----------|-----------|--------|
| admin01  | admin123  | Admin  |
| staff01  | staff123  | Staff  |
| sovan01  | member123 | Member |

---

## 🌐 API Endpoints Reference

| Method | Endpoint                          | Description              | Auth        |
|--------|-----------------------------------|--------------------------|-------------|
| POST   | `/api/login/`                     | JWT login                | Public      |
| POST   | `/api/register/`                  | Register user            | Public      |
| POST   | `/api/token/refresh/`             | Refresh JWT token        | Public      |
| GET    | `/api/users/me/`                  | Current user info        | Any         |
| GET    | `/api/books/`                     | List books               | Any         |
| POST   | `/api/books/`                     | Create book              | Staff/Admin |
| PUT    | `/api/books/{id}/`                | Update book              | Staff/Admin |
| DELETE | `/api/books/{id}/`                | Delete book              | Staff/Admin |
| GET    | `/api/loans/`                     | List loans               | Any         |
| POST   | `/api/loans/`                     | Issue loan               | Staff/Admin |
| PUT    | `/api/loans/{id}/return_book/`    | Return book              | Staff/Admin |
| PUT    | `/api/loans/{id}/mark_late/`      | Mark loan as late        | Staff/Admin |
| GET    | `/api/loans/my_loans/`            | Member's own loans       | Member      |
| GET    | `/api/reservations/`              | List reservations        | Any         |
| POST   | `/api/reservations/`              | Create reservation       | Any         |
| PUT    | `/api/reservations/{id}/cancel/`  | Cancel reservation       | Any         |
| PUT    | `/api/reservations/{id}/fulfill/` | Fulfill reservation      | Staff/Admin |
| GET    | `/api/fines/`                     | List fines               | Any         |
| PUT    | `/api/fines/{id}/pay/`            | Mark fine as paid        | Staff/Admin |
| GET    | `/api/fines/my_fines/`            | Member's own fines       | Member      |
| GET    | `/api/dashboard/stats/`           | Dashboard statistics     | Any         |
| GET    | `/api/members/`                   | List members             | Staff/Admin |
| POST   | `/api/members/`                   | Add member               | Admin       |
| GET    | `/api/staff/`                     | List staff               | Admin       |
| GET    | `/api/categories/`                | List categories          | Any         |
| GET    | `/api/authors/`                   | List authors             | Any         |
| GET    | `/api/publishers/`                | List publishers          | Any         |

---

## 🧪 Postman Testing Examples

### 1. Login
```json
POST /api/login/
{
  "username": "admin01",
  "password": "admin123"
}
```

### 2. Create Book (with Bearer token)
```json
POST /api/books/
Authorization: Bearer <access_token>
{
  "title": "Introduction to Oracle",
  "isbn": "9789999999999",
  "publish_year": 2024,
  "category": 1,
  "publisher": 1,
  "shelf_location": "D-05",
  "author_ids": [1, 2]
}
```

### 3. Issue Loan
```json
POST /api/loans/
Authorization: Bearer <access_token>
{
  "member": 1,
  "staff": 1,
  "due_date": "2026-06-15",
  "copy_ids": [1, 3]
}
```

### 4. Return Book
```
PUT /api/loans/1/return_book/
Authorization: Bearer <access_token>
```

### 5. Pay Fine
```
PUT /api/fines/1/pay/
Authorization: Bearer <access_token>
```

---

## 🗄️ Oracle Views Available

```sql
-- Active loans with book and member info
SELECT * FROM vw_active_loans;

-- Book availability summary
SELECT * FROM vw_book_availability;
```

## 🔧 Oracle PL/SQL Objects

```sql
-- Auto-calculate fine amount for a due date
SELECT fn_calculate_fine(DATE '2026-05-01') FROM DUAL;

-- Return a book (procedure)
EXEC sp_return_book(1);
```

---

## 🔐 Role Permissions Summary

| Feature             | Admin | Staff | Member |
|---------------------|-------|-------|--------|
| View books          | ✅    | ✅    | ✅     |
| Add/edit books      | ✅    | ✅    | ❌     |
| Delete books        | ✅    | ✅    | ❌     |
| Issue loans         | ✅    | ✅    | ❌     |
| Return books        | ✅    | ✅    | ❌     |
| View own loans      | ✅    | ✅    | ✅     |
| Make reservations   | ✅    | ✅    | ✅     |
| Fulfill reservations| ✅    | ✅    | ❌     |
| Mark fines paid     | ✅    | ✅    | ❌     |
| View own fines      | ✅    | ✅    | ✅     |
| Manage members      | ✅    | 👁️    | ❌     |
| Manage staff        | ✅    | ❌    | ❌     |
| Manage users        | ✅    | ❌    | ❌     |

---

## 💡 Notes for Year 2 University Project

- **Oracle schema** matches exactly the `Library_Management_System2.sql` file
- **Django models** map to Oracle tables using `db_table = 'table_name'`
- **JWT tokens** expire in 8 hours (access) and 7 days (refresh)
- **Fine rate** is $0.50/day, matching Oracle `fn_calculate_fine()` function
- **LoanDetail.status** includes `'borrowed'` to match Oracle CHECK constraint
- **Triggers** in Oracle handle `updated_at` timestamps automatically
