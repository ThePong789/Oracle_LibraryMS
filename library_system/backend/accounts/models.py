"""
accounts/models.py
Matches Oracle schema exactly:
  roles, membership_types, members, staff, users
"""
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


# ── Roles ────────────────────────────────────────────────────────────────────
class Role(models.Model):
    role_id   = models.AutoField(primary_key=True)
    role_name = models.CharField(max_length=30, unique=True)   # admin / staff / member
    description = models.CharField(max_length=200, blank=True, null=True)

    class Meta:
        db_table = 'roles'

    def __str__(self):
        return self.role_name


# ── Membership Types ─────────────────────────────────────────────────────────
class MembershipType(models.Model):
    membership_type_id = models.AutoField(primary_key=True)
    type_name          = models.CharField(max_length=50, unique=True)  # Student/Staff/VIP
    max_books_allowed  = models.IntegerField()
    loan_duration_days = models.IntegerField()

    class Meta:
        db_table = 'membership_types'

    def __str__(self):
        return self.type_name


# ── Members ──────────────────────────────────────────────────────────────────
class Member(models.Model):
    STATUS_CHOICES = [('active', 'Active'), ('inactive', 'Inactive')]

    member_id          = models.AutoField(primary_key=True)
    full_name          = models.CharField(max_length=100)
    email              = models.EmailField(max_length=150, unique=True)
    phone              = models.CharField(max_length=20, blank=True, null=True)
    address            = models.CharField(max_length=300, blank=True, null=True)
    status             = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    join_date          = models.DateField(auto_now_add=True)
    membership_type    = models.ForeignKey(
        MembershipType, on_delete=models.PROTECT, db_column='membership_type_id'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'members'

    def __str__(self):
        return self.full_name


# ── Staff ────────────────────────────────────────────────────────────────────
class Staff(models.Model):
    staff_id  = models.AutoField(primary_key=True)
    full_name = models.CharField(max_length=100)
    job_title = models.CharField(max_length=50)
    email     = models.EmailField(max_length=150, unique=True, blank=True, null=True)
    phone     = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        db_table = 'staff'

    def __str__(self):
        return self.full_name


# ── Custom User Manager ──────────────────────────────────────────────────────
class UserManager(BaseUserManager):
    def create_user(self, username, email, password=None, **extra):
        if not email:
            raise ValueError('Email is required')
        user = self.model(username=username, email=self.normalize_email(email), **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, email, password=None, **extra):
        extra.setdefault('is_staff', True)
        extra.setdefault('is_superuser', True)
        return self.create_user(username, email, password, **extra)


# ── Users ────────────────────────────────────────────────────────────────────
class User(AbstractBaseUser, PermissionsMixin):
    user_id    = models.AutoField(primary_key=True)
    username   = models.CharField(max_length=50, unique=True)
    email      = models.EmailField(max_length=150, unique=True)
    password = models.CharField(max_length=255, db_column='password_hash')
    role       = models.ForeignKey(Role, on_delete=models.PROTECT, db_column='role_id', null=True, blank=True)
    member     = models.OneToOneField(Member, on_delete=models.SET_NULL, null=True, blank=True, db_column='member_id')
    staff      = models.OneToOneField(Staff,  on_delete=models.SET_NULL, null=True, blank=True, db_column='staff_id')
    is_active  = models.BooleanField(default=True)
    is_staff   = models.BooleanField(default=False)
    last_login = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD  = 'username'
    REQUIRED_FIELDS = ['email']
    objects = UserManager()

    class Meta:
        db_table = 'users'

    def __str__(self):
        return self.username

    @property
    def role_name(self):
        return self.role.role_name if self.role else None
