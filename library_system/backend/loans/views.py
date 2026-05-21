"""loans/views.py"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
import datetime
from .models import Loan, LoanDetail, LoanProcess
from .serializers import LoanSerializer, LoanProcessSerializer
from books.models import BookCopy
from accounts.permissions import IsStaffOrAdmin

FINE_RATE = 0.50  # $0.50 per overdue day — matches fn_calculate_fine()


class LoanViewSet(viewsets.ModelViewSet):
    queryset = (
        Loan.objects
        .select_related('member', 'staff')
        .prefetch_related('details__copy__book')
        .all()
    )
    serializer_class = LoanSerializer
    filterset_fields = ['status', 'member']
    search_fields    = ['member__full_name', 'member__email']
    ordering_fields  = ['loan_date', 'due_date', 'created_at']

    def get_permissions(self):
        if self.action in ('list', 'retrieve', 'my_loans'):
            return [IsAuthenticated()]
        return [IsStaffOrAdmin()]

    def get_queryset(self):
        user = self.request.user
        if user.role_name == 'member' and user.member_id:
            return Loan.objects.filter(member_id=user.member_id)
        return self.queryset

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def my_loans(self, request):
        """Member: view own active loans"""
        loans = Loan.objects.filter(member_id=request.user.member_id)
        return Response(LoanSerializer(loans, many=True).data)

    @action(detail=True, methods=['put'], permission_classes=[IsStaffOrAdmin])
    def return_book(self, request, pk=None):
        """Process book return — mirrors sp_return_book procedure logic in Django"""
        loan = self.get_object()
        if loan.status not in ('borrowed', 'late'):
            return Response({'error': 'Loan is not active.'}, status=status.HTTP_400_BAD_REQUEST)

        today = datetime.date.today()
        loan.return_date = today
        loan.status      = 'returned'
        loan.save()

        for detail in loan.details.filter(status='borrowed'):
            overdue_days = max(0, (today - loan.due_date).days)
            detail.return_date = today
            detail.status      = 'late' if overdue_days > 0 else 'returned'
            detail.save()

            # Reset book copy
            detail.copy.status = 'available'
            detail.copy.save()

            # Auto-create fine if overdue
            if overdue_days > 0:
                from fines.models import Fine
                Fine.objects.get_or_create(
                    loan_detail=detail,
                    defaults={
                        'overdue_days':    overdue_days,
                        'amount':          round(overdue_days * FINE_RATE, 2),
                        'fine_status':     'unpaid',
                        'calculated_date': today,
                    },
                )

        # Log action — mirrors trg_loans_updated trigger intent
        LoanProcess.objects.create(
            loan=loan, action='return',
            old_status='borrowed', new_status='returned',
            staff=loan.staff,
            description='Book returned via API',
        )
        return Response(LoanSerializer(loan).data)

    @action(detail=True, methods=['put'], permission_classes=[IsStaffOrAdmin])
    def mark_late(self, request, pk=None):
        """Mark overdue loans as late"""
        loan = self.get_object()
        if loan.status == 'borrowed' and loan.due_date < datetime.date.today():
            loan.status = 'late'
            loan.save()
            LoanProcess.objects.create(
                loan=loan, action='return',
                old_status='borrowed', new_status='late',
                staff=loan.staff, description='Marked late',
            )
        return Response(LoanSerializer(loan).data)
