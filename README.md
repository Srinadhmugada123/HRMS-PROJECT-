HRMS Project
📌 About

The Human Resource Management System (HRMS) is a backend application that centralizes core HR operations — employee management, department structures, leave requests, and reimbursement workflows. It exposes flexible GraphQL APIs for data querying and manipulation, making it a scalable backend foundation for HR solutions.

This project demonstrates strong backend development skills using Python, Django, PostgreSQL, and GraphQL, with proper version control via Git/GitHub and testing using Postman and Altair GraphQL. Development and debugging are carried out in Visual Studio Code (VS Code).

✨ Features

🔑 Authentication (via Django admin / user accounts)

👨‍💼 Employee & Manager management (CRUD operations)

🏢 Department management with hierarchical relationships

📅 Leave management system (apply, approve, reject)

💰 Reimbursement workflows (submit, approve, reject)

📊 GraphQL APIs for flexible data queries & mutations

🛠 Tested with Postman and Altair GraphQL

🛠 Tech Stack

Language: Python

Framework: Django

Database: PostgreSQL

API: GraphQL (Graphene / graphene-django)

Version Control: Git & GitHub

Testing Tools: Postman, Altair GraphQL

IDE: Visual Studio Code

🚀 Installation & Setup
Prerequisites

Git

Python 3.8+

PostgreSQL (installed & running)

VS Code (recommended)

Steps

Clone the repo

git clone https://github.com/Srinadhmugada123/HRMS-PROJECT-.git
cd HRMS-PROJECT-


Create and activate a virtual environment

# Windows
python -m venv venv
.\venv\Scripts\Activate.ps1

# macOS/Linux
python3 -m venv venv
source venv/bin/activate


Install dependencies

pip install -r requirements.txt


Configure PostgreSQL

Create a database hrms_db in PostgreSQL

Update your settings.py:

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'hrms_db',
        'USER': 'your_db_user',
        'PASSWORD': 'your_db_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}


Run migrations

python manage.py migrate


Create a superuser

python manage.py createsuperuser


Run the development server

python manage.py runserver


Access

Admin Panel → http://127.0.0.1:8000/admin/

GraphQL Endpoint → http://127.0.0.1:8000/graphql/

🎯 Usage

Use Altair GraphQL or Postman to test GraphQL queries/mutations.

Example queries:

# Get all employees
query {
  employees {
    id
    firstName
    lastName
    email
    department { name }
  }
}

# Apply for leave
mutation {
  applyLeave(input: {
    employeeId: 1,
    startDate: "2025-09-01",
    endDate: "2025-09-03",
    reason: "Vacation"
  }) {
    leave {
      id
      status
    }
  }
}

📂 Project Structure
HRMS-PROJECT-/
├─ accounts/           # Authentication & user accounts
├─ departments/        # Department models & APIs
├─ employees/          # Employee models & APIs
├─ leaves/             # Leave management
├─ reimbursements/     # Reimbursement workflows
├─ manage.py
├─ requirements.txt
└─ README.md


👤 Author

MUGADA SRINADH

GitHub: Srinadhmugada123
