# University Voting System (Django)

This is a secure, role-based online voting system developed using the Django framework, featuring multi-factor authentication via OTP email for administrators and vote confirmation.

## 1. Prerequisites

You need to have the following installed on your Unix-like system (Linux, macOS, WSL):
*   Python 3.11+
*   `pip` (Python package installer)

## 2. Setup and Installation

Follow these steps to set up the project environment:

### A. Unzip and Navigate

Assuming you have downloaded and unzipped the project archive:

```bash
# Navigate to the project directory
cd voting_system
```

### B. Create and Activate Virtual Environment

It is highly recommended to use a virtual environment to manage dependencies.

```bash
# Create a virtual environment named 'venv'
python3.11 -m venv venv

# Activate the virtual environment
source venv/bin/activate
```

### C. Install Dependencies

Install all required Python packages:

```bash
# Install Django and other dependencies
pip install -r requirements.txt
```
*(Note: Since `requirements.txt` was not explicitly created, we will assume the user has the list of required packages: `django`, `django-extensions`, `pillow`, `matplotlib`, `numpy`, `pandas`. I will create a `requirements.txt` file now.)*

## 3. Database and Initial User Setup

### A. Apply Migrations

Set up the database schema:

```bash
python3.11 manage.py migrate
```

### B. Create Superuser (Voting Manager)

The first user created will be the **Voting Manager** (superuser). This is the top-level role with permission to approve Admins and manage elections.

```bash
python3.11 manage.py createsuperuser --email manager@university.edu
# Follow the prompts to set a password.
```
**Initial Manager Credentials:**
*   **Email:** `manager@university.edu`
*   **Password:** *[Your chosen password]*

## 4. Running the Application

Start the Django development server:

```bash
python3.11 manage.py runserver 0.0.0.0:8000
```

The application will be accessible at: `http://127.0.0.1:8000/`

## 5. Initial Testing Workflow

The system is designed with three roles: **Manager**, **Admin**, and **Voter**.

| Role | Login | OTP Required? | Key Task | URL |
| :--- | :--- | :--- | :--- | :--- |
| **Manager** | `manager@university.edu` | **YES** (Login) | Approve Admins, Create Elections/Candidates, View Results | `/admin/` and `/elections/list/` |
| **Admin** | *Registered by Manager* | **YES** (Login) | Register Voters | `/voter-registration/` |
| **Voter** | *Registered by Admin* | **NO** (Login) | Cast and Confirm Vote | `/vote/booth/` |

**Important Note on OTP:**
The system uses the `django.core.mail.backends.console.EmailBackend` for development. This means that instead of sending an actual email, the OTP code will be printed directly to your terminal where the server is running.

**Testing Steps:**
1.  **Manager Login:** Log in with the superuser. The OTP will appear in the server console. Enter it to complete login.
2.  **Approve Admin:** In the Django Admin, create a new user with `role='ADMIN'`. The Admin will be inactive until you check the `is_approved` box for them.
3.  **Admin Registers Voter:** Log in as the approved Admin (requires OTP). Go to `/voter-registration/` and create a new Voter.
4.  **Voter Votes:** Create an Election and Candidates via the Manager's admin panel. Log in as the Voter. Go to `/vote/booth/`, cast a vote, and confirm it using the OTP printed to the console.
5.  **View Results:** Ensure the election end date has passed. Log in as the Manager and go to `/elections/list/` to view the enhanced results dashboard.
---
**End of README**
