from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from rest_framework.test import APIClient
from .models import Candidate, Employer, EmployerNotification, JobApplication, JobListing, Resume

User = get_user_model()

class JobBoardApiTests(TestCase):
    def setUp(self):
        self.company_user = User.objects.create_user(username="company", password="test-password-123")
        self.employer = Employer.objects.create(user=self.company_user, company_name="Northstar Labs")
        self.candidate_user = User.objects.create_user(username="candidate", password="test-password-123")
        self.candidate = Candidate.objects.create(user=self.candidate_user, location="Hyderabad", skills="Python, Django")
        self.job = JobListing.objects.create(
            employer=self.employer, title="Junior Python Developer",
            description="Build backend services.", location="Hyderabad",
        )
        self.resume = Resume.objects.create(
            candidate=self.candidate, title="Developer CV",
            file=SimpleUploadedFile("cv.pdf", b"sample resume"),
        )
        self.client = APIClient()

    def test_visitors_can_search_active_jobs(self):
        response = self.client.get("/api/jobs/?search=Python")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)

    def test_employer_can_publish_job(self):
        self.client.force_authenticate(self.company_user)
        response = self.client.post("/api/jobs/", {
            "title": "Backend Intern", "description": "Build Django APIs.",
            "location": "Remote", "employment_type": "internship",
        }, format="json")
        self.assertEqual(response.status_code, 201)

    def test_candidate_can_apply_and_employer_is_notified(self):
        self.client.force_authenticate(self.candidate_user)
        response = self.client.post("/api/applications/", {
            "job": self.job.id, "resume": self.resume.id, "cover_letter": "I enjoy backend work.",
        }, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(JobApplication.objects.count(), 1)
        self.assertEqual(EmployerNotification.objects.count(), 1)

    def test_duplicate_application_is_rejected(self):
        JobApplication.objects.create(job=self.job, candidate=self.candidate, resume=self.resume)
        self.client.force_authenticate(self.candidate_user)
        response = self.client.post("/api/applications/", {
            "job": self.job.id, "resume": self.resume.id,
        }, format="json")
        self.assertEqual(response.status_code, 400)

    def test_employer_can_change_application_status(self):
        application = JobApplication.objects.create(job=self.job, candidate=self.candidate, resume=self.resume)
        self.client.force_authenticate(self.company_user)
        response = self.client.patch(
            f"/api/applications/{application.id}/status/",
            {"status": "shortlisted"}, format="json",
        )
        self.assertEqual(response.status_code, 200)
        application.refresh_from_db()
        self.assertEqual(application.status, "shortlisted")
