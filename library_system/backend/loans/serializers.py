"""loans/serializers.py"""
from rest_framework import serializers
from .models import Loan, LoanDetail, LoanProcess
from books.models import BookCopy
import datetime


class LoanDetailSerializer(serializers.ModelSerializer):
    book_title = serializers.CharField(source='copy.book.title',      read_only=True)
    book_cover = serializers.CharField(source='copy.book.book_cover',  read_only=True)
    barcode    = serializers.CharField(source='copy.barcode',          read_only=True)

    class Meta:
        model  = LoanDetail
        fields = '__all__'


class LoanSerializer(serializers.ModelSerializer):
    member_name = serializers.CharField(source='member.full_name',  read_only=True)
    staff_name  = serializers.CharField(source='staff.full_name',   read_only=True)
    details     = LoanDetailSerializer(many=True, read_only=True)
    is_overdue  = serializers.BooleanField(read_only=True)
    # Write-only: list of copy PKs when issuing a loan
    copy_ids    = serializers.ListField(child=serializers.IntegerField(), write_only=True, required=False)

    class Meta:
        model  = Loan
        fields = [
            'loan_id', 'member', 'member_name', 'staff', 'staff_name',
            'loan_date', 'due_date', 'return_date', 'status',
            'is_overdue', 'details', 'copy_ids',
            'created_at', 'updated_at',
        ]

    def create(self, validated_data):
        copy_ids = validated_data.pop('copy_ids', [])
        loan = Loan.objects.create(**validated_data)
        for cid in copy_ids:
            LoanDetail.objects.create(loan=loan, copy_id=cid, status='borrowed')
            BookCopy.objects.filter(copy_id=cid).update(status='borrowed')
        LoanProcess.objects.create(
            loan=loan, action='borrow', new_status='borrowed',
            staff=loan.staff,
            description=f'Issued {len(copy_ids)} copy(ies)',
        )
        return loan


class LoanProcessSerializer(serializers.ModelSerializer):
    staff_name = serializers.CharField(source='staff.full_name', read_only=True)

    class Meta:
        model  = LoanProcess
        fields = '__all__'
