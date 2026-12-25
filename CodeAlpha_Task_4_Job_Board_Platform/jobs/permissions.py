from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsJobOwnerOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, job):
        if request.method in SAFE_METHODS:
            return True
        employer = getattr(request.user, "employer_profile", None)
        return employer is not None and job.employer_id == employer.id

class IsApplicationEmployer(BasePermission):
    def has_object_permission(self, request, view, application):
        employer = getattr(request.user, "employer_profile", None)
        return employer is not None and application.job.employer_id == employer.id
