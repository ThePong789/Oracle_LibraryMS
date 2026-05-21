"""dashboard/views.py — Stats for admin/staff/member dashboards"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
import datetime
from accounts.models import Member
from books.models import Book, BookCopy
from loans.models import Loan
from reservations.models import Reservation
from fines.models import Fine
from accounts.permissions import IsStaffOrAdmin


class DashboardStatsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        role = user.role_name
        today = datetime.date.today()

        if role == 'admin':
            data = {
                'role': 'admin',
                'total_books':       Book.objects.count(),
                'total_copies':      BookCopy.objects.count(),
                'available_copies':  BookCopy.objects.filter(status='available').count(),
                'total_members':     Member.objects.count(),
                'active_members':    Member.objects.filter(status='active').count(),
                'active_loans':      Loan.objects.filter(status='borrowed').count(),
                'overdue_loans':     Loan.objects.filter(status='borrowed', due_date__lt=today).count(),
                'late_loans':        Loan.objects.filter(status='late').count(),
                'total_reservations': Reservation.objects.count(),
                'pending_reservations': Reservation.objects.filter(status='pending').count(),
                'total_fines':       Fine.objects.count(),
                'unpaid_fines':      Fine.objects.filter(fine_status='unpaid').count(),
                'unpaid_amount':     str(
                    Fine.objects.filter(fine_status='unpaid')
                    .aggregate(total=__import__('django.db.models', fromlist=['Sum']).Sum('amount'))['total'] or 0
                ),
                'revenue':           str(
                    Fine.objects.filter(fine_status='paid')
                    .aggregate(total=__import__('django.db.models', fromlist=['Sum']).Sum('amount'))['total'] or 0
                ),
            }

        elif role == 'staff':
            data = {
                'role': 'staff',
                'today_loans':          Loan.objects.filter(loan_date=today).count(),
                'today_returns':        Loan.objects.filter(return_date=today).count(),
                'pending_reservations': Reservation.objects.filter(status='pending').count(),
                'active_loans':         Loan.objects.filter(status='borrowed').count(),
                'overdue_loans':        Loan.objects.filter(status='borrowed', due_date__lt=today).count(),
                'available_copies':     BookCopy.objects.filter(status='available').count(),
                'unpaid_fines':         Fine.objects.filter(fine_status='unpaid').count(),
            }

        else:  # member
            member_id = user.member_id
            data = {
                'role': 'member',
                'borrowed_books':        Loan.objects.filter(member_id=member_id, status='borrowed').count(),
                'pending_reservations':  Reservation.objects.filter(member_id=member_id, status='pending').count(),
                'unpaid_fines':          Fine.objects.filter(
                    loan_detail__loan__member_id=member_id, fine_status='unpaid'
                ).count(),
                'unpaid_amount': str(
                    Fine.objects.filter(
                        loan_detail__loan__member_id=member_id, fine_status='unpaid'
                    ).aggregate(
                        total=__import__('django.db.models', fromlist=['Sum']).Sum('amount')
                    )['total'] or 0
                ),
                'overdue_loans': Loan.objects.filter(
                    member_id=member_id, status='borrowed', due_date__lt=today
                ).count(),
            }

        return Response(data)
