"""accounts/serializers.py"""
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import get_user_model
from .models import Role, Member, Staff, MembershipType

User = get_user_model()


# ── JWT with extra claims ────────────────────────────────────────────────────
class LoginSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['username']  = user.username
        token['email']     = user.email
        token['role']      = user.role_name
        token['member_id'] = user.member_id
        token['staff_id']  = user.staff_id if hasattr(user, 'staff_id') else None
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data['user'] = {
            'user_id':  self.user.user_id,
            'username': self.user.username,
            'email':    self.user.email,
            'role':     self.user.role_name,
        }
        return data


# ── Role ─────────────────────────────────────────────────────────────────────
class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Role
        fields = '__all__'


# ── MembershipType ───────────────────────────────────────────────────────────
class MembershipTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model  = MembershipType
        fields = '__all__'


# ── Member ───────────────────────────────────────────────────────────────────
class MemberSerializer(serializers.ModelSerializer):
    membership_type_name = serializers.CharField(source='membership_type.type_name', read_only=True)
    max_books_allowed    = serializers.IntegerField(source='membership_type.max_books_allowed', read_only=True)
    loan_duration_days   = serializers.IntegerField(source='membership_type.loan_duration_days', read_only=True)

    class Meta:
        model  = Member
        fields = '__all__'


# ── Staff ────────────────────────────────────────────────────────────────────
class StaffSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Staff
        fields = '__all__'


# ── User ─────────────────────────────────────────────────────────────────────
class UserSerializer(serializers.ModelSerializer):
    role_name   = serializers.CharField(source='role.role_name', read_only=True)
    password    = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model  = User
        fields = [
            'user_id', 'username', 'email', 'password',
            'role', 'role_name', 'member', 'staff',
            'is_active', 'created_at', 'updated_at',
        ]
        read_only_fields = ['user_id', 'created_at', 'updated_at']

    def create(self, validated_data):
        pw = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(pw)
        user.save()
        return user

    def update(self, instance, validated_data):
        pw = validated_data.pop('password', None)
        for k, v in validated_data.items():
            setattr(instance, k, v)
        if pw:
            instance.set_password(pw)
        instance.save()
        return instance
