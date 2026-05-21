"""reservations/serializers.py"""
from rest_framework import serializers
from .models import Reservation


class ReservationSerializer(serializers.ModelSerializer):
    member_name = serializers.CharField(source='member.full_name', read_only=True)
    book_title  = serializers.CharField(source='book.title',       read_only=True)
    book_cover  = serializers.CharField(source='book.book_cover',  read_only=True)

    class Meta:
        model  = Reservation
        fields = '__all__'
