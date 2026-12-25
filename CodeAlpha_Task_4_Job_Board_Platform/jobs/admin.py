from django.contrib import admin
from .models import Candidate, Employer, EmployerNotification, JobApplication, JobListing, Resume

@admin.register(Employer)
class EmployerAdmin(admin.ModelAdmin):
    list_display = ("company_name", "user", "created_at")
    search_fields = ("company_name", "user__username", "user__email")

@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ("user", "phone_number", "location")
    search_fields = ("user__username", "user__email", "skills")

@admin.register(JobListing)
class JobListingAdmin(admin.ModelAdmin):
    list_display = ("title", "employer", "location", "employment_type", "is_active", "posted_at")
    list_filter = ("employment_type", "is_active", "location")
    search_fields = ("title", "employer__company_name", "description")

@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ("title", "candidate", "uploaded_at")

@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ("job", "candidate", "status", "applied_at")
    list_filter = ("status", "applied_at")

@admin.register(EmployerNotification)
class EmployerNotificationAdmin(admin.ModelAdmin):
    list_display = ("employer", "message", "is_read", "created_at")
    list_filter = ("is_read", "created_at")
