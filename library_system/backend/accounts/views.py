"""accounts/views.py"""
from rest_framework import viewsets, generics, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import get_user_model
from .models import Role, Member, Staff, MembershipType
from .serializers import (
    LoginSerializer, RoleSerializer, UserSerializer,
    MemberSerializer, StaffSerializer, MembershipTypeSerializer
)
from .permissions import IsAdmin, IsStaffOrAdmin

User = get_user_model()


class LoginView(TokenObtainPairView):
    permission_classes = [AllowAny]
    serializer_class   = LoginSerializer


class RegisterView(generics.CreateAPIView):
    permission_classes = [AllowAny]
    serializer_class   = UserSerializer


class UserViewSet(viewsets.ModelViewSet):
    queryset           = User.objects.select_related('role', 'member', 'staff').all()
    serializer_class   = UserSerializer
    permission_classes = [IsAdmin]
    search_fields      = ['username', 'email']

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def me(self, request):
        return Response(UserSerializer(request.user).data)


class RoleViewSet(viewsets.ModelViewSet):
    queryset           = Role.objects.all()
    serializer_class   = RoleSerializer
    permission_classes = [IsAdmin]


class MembershipTypeViewSet(viewsets.ModelViewSet):
    queryset           = MembershipType.objects.all()
    serializer_class   = MembershipTypeSerializer
    permission_classes = [IsStaffOrAdmin]


class MemberViewSet(viewsets.ModelViewSet):
    queryset           = Member.objects.select_related('membership_type').all()
    serializer_class   = MemberSerializer
    filterset_fields   = ['status', 'membership_type']
    search_fields      = ['full_name', 'email', 'phone']
    ordering_fields    = ['full_name', 'join_date', 'created_at']

    def get_permissions(self):
        if self.action in ('list', 'retrieve'):
            return [IsStaffOrAdmin()]
        return [IsAdmin()]

    def get_queryset(self):
        user = self.request.user
        if user.role_name == 'member' and user.member_id:
            return Member.objects.filter(pk=user.member_id)
        return self.queryset


class StaffViewSet(viewsets.ModelViewSet):
    queryset           = Staff.objects.all()
    serializer_class   = StaffSerializer
    permission_classes = [IsAdmin]
    search_fields      = ['full_name', 'email', 'job_title']
