"""reservations/views.py"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Reservation
from .serializers import ReservationSerializer
from accounts.permissions import IsStaffOrAdmin


class ReservationViewSet(viewsets.ModelViewSet):
    queryset           = Reservation.objects.select_related('member', 'book').all()
    serializer_class   = ReservationSerializer
    filterset_fields   = ['status', 'member', 'book']
    search_fields      = ['member__full_name', 'book__title']
    ordering_fields    = ['created_at', 'priority']
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role_name == 'member' and user.member_id:
            return Reservation.objects.filter(member_id=user.member_id)
        return self.queryset

    @action(detail=True, methods=['put'])
    def cancel(self, request, pk=None):
        res = self.get_object()
        if res.status != 'pending':
            return Response({'error': 'Only pending reservations can be cancelled.'}, status=400)
        res.status = 'cancelled'
        res.save()
        return Response(self.get_serializer(res).data)

    @action(detail=True, methods=['put'], permission_classes=[IsStaffOrAdmin])
    def fulfill(self, request, pk=None):
        res = self.get_object()
        res.status = 'fulfilled'
        res.save()
        return Response(self.get_serializer(res).data)
