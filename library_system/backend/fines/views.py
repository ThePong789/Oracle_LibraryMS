"""fines/views.py"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
import datetime
from .models import Fine
from .serializers import FineSerializer
from accounts.permissions import IsStaffOrAdmin


class FineViewSet(viewsets.ModelViewSet):
    queryset = (
        Fine.objects
        .select_related('loan_detail__loan__member', 'loan_detail__copy__book')
        .all()
    )
    serializer_class = FineSerializer
    filterset_fields = ['fine_status']
    search_fields    = ['loan_detail__loan__member__full_name']
    ordering_fields  = ['amount', 'calculated_date']

    def get_permissions(self):
        if self.action in ('list', 'retrieve', 'my_fines'):
            return [IsAuthenticated()]
        return [IsStaffOrAdmin()]

    def get_queryset(self):
        user = self.request.user
        if user.role_name == 'member' and user.member_id:
            return Fine.objects.filter(loan_detail__loan__member_id=user.member_id)
        return self.queryset

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def my_fines(self, request):
        fines = Fine.objects.filter(
            loan_detail__loan__member_id=request.user.member_id
        )
        return Response(FineSerializer(fines, many=True).data)

    @action(detail=True, methods=['put'], permission_classes=[IsStaffOrAdmin])
    def pay(self, request, pk=None):
        """Mark a fine as paid"""
        fine = self.get_object()
        if fine.fine_status == 'paid':
            return Response({'error': 'Fine already paid.'}, status=400)
        fine.fine_status = 'paid'
        fine.paid_date   = datetime.date.today()
        fine.save()
        return Response(FineSerializer(fine).data)
