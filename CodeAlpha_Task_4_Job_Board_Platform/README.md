# CodeAlpha Task 4 – Job Board Platform

A beginner-friendly Django REST Framework backend for a job portal. Employers can publish vacancies and review applications. Candidates can maintain a profile, upload resumes, apply for jobs and track progress.

## Features
- Employer and candidate profiles connected to Django users.
- Employer-owned job posting, editing and deletion.
- Public job browsing with keyword search, filters and sorting.
- Resume uploads (PDF, DOC or DOCX; maximum 5 MB).
- Candidate applications using their own uploaded resumes.
- Duplicate application protection and closing-date checks.
- Employer application inbox and status updates.
- In-app employer notification when an application arrives.
- Django admin and automated API tests.

## Install on Windows
Open PowerShell in this folder and run:

```powershell
py -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
python manage.py makemigrations jobs
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

API: `http://127.0.0.1:8000/api/`  
Admin: `http://127.0.0.1:8000/admin/`

## Create demo profiles
For this internship version, create accounts through Django admin:
1. Create a Django User for an employer and another for a candidate.
2. Add an Employer profile linked to the employer's user.
3. Add a Candidate profile linked to the candidate's user.
4. Sign out of admin. Use each account's username/password with Basic Authentication in the browsable API.

This keeps the sample project focused on backend functionality. A public sign-up flow can be added later.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/jobs/` | Browse jobs |
| GET | `/api/jobs/1/` | View one job |
| POST | `/api/jobs/` | Employer publishes a job |
| PATCH / PUT | `/api/jobs/1/` | Employer edits own job |
| DELETE | `/api/jobs/1/` | Employer removes own job |
| GET / PATCH | `/api/candidate/profile/` | Candidate profile |
| GET / POST | `/api/resumes/` | List or upload resumes |
| DELETE | `/api/resumes/1/` | Delete own resume |
| GET / POST | `/api/applications/` | Track applications or apply |
| PATCH | `/api/applications/1/status/` | Employer changes status |
| GET | `/api/employer/notifications/` | Employer notification list |
| PATCH | `/api/employer/notifications/1/read/` | Mark notification as read |

## Job search examples
- `/api/jobs/?search=Python`
- `/api/jobs/?location=Hyderabad`
- `/api/jobs/?employment_type=internship`
- `/api/jobs/?ordering=-posted_at`
- `/api/jobs/?search=developer&location=Hyderabad&employment_type=full_time`

## Example request bodies

Publish a job using the employer account:

```json
{
  "title": "Junior Python Developer",
  "description": "Build and maintain backend APIs.",
  "requirements": "Python basics, Django and SQL.",
  "location": "Hyderabad",
  "employment_type": "full_time",
  "salary_min": 200000,
  "salary_max": 350000
}
```

Upload a resume to `POST /api/resumes/` as multipart form data with `title` and `file`.

Apply to `POST /api/applications/` as a candidate:

```json
{
  "job": 1,
  "resume": 1,
  "cover_letter": "I am interested in this role and would like to be considered."
}
```

Update an application using `PATCH /api/applications/1/status/` as its employer:

```json
{"status": "shortlisted"}
```

Allowed statuses: `submitted`, `reviewing`, `shortlisted`, `rejected`, `hired`.

## Tests
Run `python manage.py test jobs`. Tests cover searching, publishing a job, applying, duplicate prevention, employer alerts and status updates.

## Notes and limitations
- SQLite is used to make local setup simple; PostgreSQL can be configured later.
- Uploaded files are stored under `media/resumes/` for local development.
- Employer notifications are in-app records. Email/SMS delivery is not configured.
- This starter uses Django Basic Authentication and the browsable API. For production, add registration, stronger authentication, HTTPS, private resume storage, rate limits and proper secret management.
- The included development secret key and `DEBUG=True` must not be used in a public deployment.

## Folder layout
```text
config/       Django project settings and URL configuration
jobs/         Models, serializers, views, permissions, admin and tests
manage.py     Django management command
requirements.txt
```
