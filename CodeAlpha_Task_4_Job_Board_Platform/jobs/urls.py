from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    ApplicationListCreateView, ApplicationStatusUpdateView, CandidateProfileView,
    EmployerNotificationListView, EmployerNotificationReadView, JobListingViewSet,
    ResumeDeleteView, ResumeListCreateView,
)
router = DefaultRouter()
router.register("jobs", JobListingViewSet, basename="job")
urlpatterns = [
    path("", include(router.urls)),
    path("candidate/profile/", CandidateProfileView.as_view()),
    path("resumes/", ResumeListCreateView.as_view()),
    path("resumes/<int:pk>/", ResumeDeleteView.as_view()),
    path("applications/", ApplicationListCreateView.as_view()),
    path("applications/<int:pk>/status/", ApplicationStatusUpdateView.as_view()),
    path("employer/notifications/", EmployerNotificationListView.as_view()),
    path("employer/notifications/<int:pk>/read/", EmployerNotificationReadView.as_view()),
]
