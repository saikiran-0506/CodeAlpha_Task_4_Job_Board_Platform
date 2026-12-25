from django.conf import settings
from django.db import models
from django.utils import timezone

class Employer(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="employer_profile")
    company_name = models.CharField(max_length=150)
    website = models.URLField(blank=True)
    company_description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.company_name

class Candidate(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="candidate_profile")
    phone_number = models.CharField(max_length=20, blank=True)
    location = models.CharField(max_length=120, blank=True)
    skills = models.TextField(blank=True, help_text="Separate skills with commas.")
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.user.get_full_name() or self.user.username

class Resume(models.Model):
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name="resumes")
    title = models.CharField(max_length=120, default="My resume")
    file = models.FileField(upload_to="resumes/")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.title} - {self.candidate}"

class JobListing(models.Model):
    EMPLOYMENT_TYPES = [
        ("full_time", "Full time"), ("part_time", "Part time"),
        ("contract", "Contract"), ("internship", "Internship"),
    ]
    employer = models.ForeignKey(Employer, on_delete=models.CASCADE, related_name="job_listings")
    title = models.CharField(max_length=180)
    description = models.TextField()
    requirements = models.TextField(blank=True)
    location = models.CharField(max_length=150)
    employment_type = models.CharField(max_length=20, choices=EMPLOYMENT_TYPES, default="full_time")
    salary_min = models.PositiveIntegerField(null=True, blank=True)
    salary_max = models.PositiveIntegerField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    posted_at = models.DateTimeField(auto_now_add=True)
    closing_date = models.DateField(null=True, blank=True)
    class Meta:
        ordering = ["-posted_at"]
    def __str__(self):
        return f"{self.title} at {self.employer.company_name}"
    @property
    def is_accepting_applications(self):
        return self.is_active and (self.closing_date is None or self.closing_date >= timezone.localdate())

class JobApplication(models.Model):
    STATUS_CHOICES = [
        ("submitted", "Submitted"), ("reviewing", "Under review"),
        ("shortlisted", "Shortlisted"), ("rejected", "Rejected"), ("hired", "Hired"),
    ]
    job = models.ForeignKey(JobListing, on_delete=models.CASCADE, related_name="applications")
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name="applications")
    resume = models.ForeignKey(Resume, on_delete=models.PROTECT, related_name="applications")
    cover_letter = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="submitted")
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ["-applied_at"]
        constraints = [models.UniqueConstraint(fields=["job", "candidate"], name="one_application_per_candidate_per_job")]
    def __str__(self):
        return f"{self.candidate} applied for {self.job.title}"

class EmployerNotification(models.Model):
    employer = models.ForeignKey(Employer, on_delete=models.CASCADE, related_name="notifications")
    message = models.CharField(max_length=250)
    application = models.ForeignKey(JobApplication, on_delete=models.CASCADE, null=True, blank=True, related_name="notifications")
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-created_at"]
    def __str__(self):
        return self.message
