"""fines/serializers.py"""
from rest_framework import serializers
from .models import Fine


class FineSerializer(serializers.ModelSerializer):
    member_name = serializers.CharField(source='loan_detail.loan.member.full_name', read_only=True)
    book_title  = serializers.CharField(source='loan_detail.copy.book.title',       read_only=True)
    due_date    = serializers.DateField(source='loan_detail.loan.due_date',         read_only=True)

    class Meta:
        model  = Fine
        fields = '__all__'
