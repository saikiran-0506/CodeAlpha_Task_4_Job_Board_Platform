from django.db import IntegrityError, transaction
from rest_framework import generics, permissions, status, viewsets
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response

from .models import Candidate, EmployerNotification, JobApplication, JobListing, Resume
from .permissions import IsApplicationEmployer, IsJobOwnerOrReadOnly
from .serializers import (
    ApplicationStatusSerializer, CandidateSerializer, EmployerNotificationSerializer,
    JobApplicationSerializer, JobListingSerializer, ResumeSerializer,
)

def candidate_profile_for(user):
    try:
        return user.candidate_profile
    except Candidate.DoesNotExist:
        raise PermissionDenied("Your account does not have a candidate profile. Ask an administrator to create one.")

class JobListingViewSet(viewsets.ModelViewSet):
    serializer_class = JobListingSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsJobOwnerOrReadOnly]
    filterset_fields = ["location", "employment_type", "is_active", "employer"]
    search_fields = ["title", "description", "requirements", "location", "employer__company_name"]
    ordering_fields = ["posted_at", "salary_min", "salary_max"]
    ordering = ["-posted_at"]

    def get_queryset(self):
        jobs = JobListing.objects.select_related("employer")
        if not self.request.user.is_authenticated:
            return jobs.filter(is_active=True)
        employer = getattr(self.request.user, "employer_profile", None)
        if employer:
            return jobs.filter(employer=employer) | jobs.filter(is_active=True)
        return jobs.filter(is_active=True)

    def perform_create(self, serializer):
        employer = getattr(self.request.user, "employer_profile", None)
        if employer is None:
            raise PermissionDenied("Only an employer account can publish jobs.")
        serializer.save(employer=employer)

class CandidateProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = CandidateSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_object(self):
        return candidate_profile_for(self.request.user)

class ResumeListCreateView(generics.ListCreateAPIView):
    serializer_class = ResumeSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]
    def get_queryset(self):
        return Resume.objects.filter(candidate=candidate_profile_for(self.request.user))
    def perform_create(self, serializer):
        serializer.save(candidate=candidate_profile_for(self.request.user))

class ResumeDeleteView(generics.DestroyAPIView):
    serializer_class = ResumeSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self):
        return Resume.objects.filter(candidate=candidate_profile_for(self.request.user))

class ApplicationListCreateView(generics.ListCreateAPIView):
    serializer_class = JobApplicationSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self):
        user = self.request.user
        candidate = getattr(user, "candidate_profile", None)
        employer = getattr(user, "employer_profile", None)
        if candidate:
            return JobApplication.objects.filter(candidate=candidate).select_related("job", "candidate__user", "resume")
        if employer:
            return JobApplication.objects.filter(job__employer=employer).select_related("job", "candidate__user", "resume")
        return JobApplication.objects.none()

    def perform_create(self, serializer):
        candidate = candidate_profile_for(self.request.user)
        job = serializer.validated_data["job"]
        resume = serializer.validated_data["resume"]
        if not job.is_accepting_applications:
            raise ValidationError("This job is no longer accepting applications.")
        if resume.candidate_id != candidate.id:
            raise ValidationError({"resume": "You can only apply with a resume you uploaded."})
        try:
            with transaction.atomic():
                application = serializer.save(candidate=candidate)
                EmployerNotification.objects.create(
                    employer=job.employer,
                    application=application,
                    message=f"New application received for '{job.title}'.",
                )
        except IntegrityError:
            raise ValidationError("You have already applied for this job.")

class ApplicationStatusUpdateView(generics.UpdateAPIView):
    serializer_class = ApplicationStatusSerializer
    permission_classes = [permissions.IsAuthenticated, IsApplicationEmployer]
    http_method_names = ["patch", "head", "options"]
    def get_queryset(self):
        employer = getattr(self.request.user, "employer_profile", None)
        if employer is None:
            return JobApplication.objects.none()
        return JobApplication.objects.filter(job__employer=employer)

class EmployerNotificationListView(generics.ListAPIView):
    serializer_class = EmployerNotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self):
        employer = getattr(self.request.user, "employer_profile", None)
        if employer is None:
            raise PermissionDenied("Only employers can view these notifications.")
        return EmployerNotification.objects.filter(employer=employer)

class EmployerNotificationReadView(generics.GenericAPIView):
    serializer_class = EmployerNotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self):
        employer = getattr(self.request.user, "employer_profile", None)
        if employer is None:
            raise PermissionDenied("Only employers can update these notifications.")
        return EmployerNotification.objects.filter(employer=employer)
    def patch(self, request, *args, **kwargs):
        notification = self.get_queryset().filter(pk=kwargs["pk"]).first()
        if notification is None:
            from rest_framework.exceptions import NotFound
            raise NotFound("Notification not found.")
        notification.is_read = True
        notification.save(update_fields=["is_read"])
        return Response(self.get_serializer(notification).data, status=status.HTTP_200_OK)
