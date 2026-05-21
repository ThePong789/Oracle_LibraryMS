"""accounts/urls.py"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import LoginView, RegisterView, UserViewSet, RoleViewSet, MemberViewSet, StaffViewSet, MembershipTypeViewSet

router = DefaultRouter()
router.register('users',            UserViewSet,           basename='user')
router.register('roles',            RoleViewSet,           basename='role')
router.register('members',          MemberViewSet,         basename='member')
router.register('staff',            StaffViewSet,          basename='staff')
router.register('membership-types', MembershipTypeViewSet, basename='membership-type')

urlpatterns = [
    path('login/',    LoginView.as_view(),    name='login'),
    path('register/', RegisterView.as_view(), name='register'),
    path('', include(router.urls)),
]
