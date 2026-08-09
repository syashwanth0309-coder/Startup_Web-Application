"""
Backend permission helpers used by both regular Django views and DRF
viewsets. Panel navigation may also hide links a user can't use, but every
one of these checks is re-enforced here server-side (spec §16: "Do not rely
only on frontend hiding").
"""
from django.contrib.auth.decorators import user_passes_test
from rest_framework.permissions import BasePermission


def _is_super_admin(user):
    return user.is_authenticated and user.is_super_admin


def _is_content_manager(user):
    return user.is_authenticated and user.is_content_manager


def _is_enquiry_manager(user):
    return user.is_authenticated and user.is_enquiry_manager


super_admin_required = user_passes_test(_is_super_admin, login_url="accounts:login")
content_manager_required = user_passes_test(_is_content_manager, login_url="accounts:login")
enquiry_manager_required = user_passes_test(_is_enquiry_manager, login_url="accounts:login")


class IsSuperAdmin(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_super_admin)


class IsContentManager(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_content_manager)


class IsEnquiryManager(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_enquiry_manager)
