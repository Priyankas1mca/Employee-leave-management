# 🧠 Employee Leave Management System (Django)

A web-based system built using **Django** that allows employees to apply for leaves and enables administrators to review, approve, or reject leave requests.

---

##  Features

### Employee
- Register and log in securely  
- Apply for leave (with type, dates, and reason)  
- View leave request status (Pending, Approved, Rejected)

### Admin
- View all employee leave requests  
- Approve or reject leave requests directly from the admin panel  
- Filter leaves by status, type, and date  
- Optional email notification to employee on approval/rejection  

---

##  Tech Stack

| Component | Technology |
|------------|-------------|
| **Frontend** | HTML, CSS, Bootstrap |
| **Backend** | Django (Python) |
| **Database** | SQLite |
| **Version Control** | Git & GitHub |

---

## Installation & Setup

### 1️⃣ Clone this repository
```bash
git clone https://github.com/Priyankas1mca/Employee-leave-management.git


python -m venv venv
venv\Scripts\activate 

# Install dependencies
pip install -r requirements.txt


# Apply migrations
python manage.py migrate

# Run the development server
python manage.py runserver

# Email Notification
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'priyankanarayana12@gmail.com'
EMAIL_HOST_PASSWORD = 'gagz lrtn bunb edfy'
