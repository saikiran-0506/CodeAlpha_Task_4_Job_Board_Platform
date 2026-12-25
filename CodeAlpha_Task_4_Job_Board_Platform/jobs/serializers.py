from rest_framework import serializers
from .models import Candidate, EmployerNotification, JobApplication, JobListing, Resume

class CandidateSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    class Meta:
        model = Candidate
        fields = ["id", "username", "email", "phone_number", "location", "skills"]

class ResumeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resume
        fields = ["id", "title", "file", "uploaded_at"]
        read_only_fields = ["uploaded_at"]
    def validate_file(self, file):
        if not file.name.lower().endswith((".pdf", ".doc", ".docx")):
            raise serializers.ValidationError("Upload a PDF, DOC or DOCX resume.")
        if file.size > 5 * 1024 * 1024:
            raise serializers.ValidationError("The file must be 5 MB or smaller.")
        return file

class JobListingSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source="employer.company_name", read_only=True)
    class Meta:
        model = JobListing
        fields = [
            "id", "company_name", "title", "description", "requirements", "location",
            "employment_type", "salary_min", "salary_max", "is_active", "posted_at", "closing_date",
        ]
        read_only_fields = ["posted_at"]

class JobApplicationSerializer(serializers.ModelSerializer):
    candidate_name = serializers.CharField(source="candidate.user.get_full_name", read_only=True)
    job_title = serializers.CharField(source="job.title", read_only=True)
    resume_title = serializers.CharField(source="resume.title", read_only=True)
    class Meta:
        model = JobApplication
        fields = [
            "id", "job", "job_title", "candidate_name", "resume", "resume_title",
            "cover_letter", "status", "applied_at", "updated_at",
        ]
        read_only_fields = ["status", "applied_at", "updated_at"]

class ApplicationStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobApplication
        fields = ["status"]

class EmployerNotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmployerNotification
        fields = ["id", "message", "application", "is_read", "created_at"]
        read_only_fields = ["message", "application", "created_at"]
