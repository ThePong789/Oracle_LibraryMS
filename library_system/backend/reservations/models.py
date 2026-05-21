"""reservations/models.py"""
from django.db import models
from accounts.models import Member
from books.models import Book


class Reservation(models.Model):
    STATUS_CHOICES = [
        ('pending',   'Pending'),
        ('fulfilled', 'Fulfilled'),
        ('cancelled', 'Cancelled'),
    ]
    reservation_id = models.AutoField(primary_key=True)
    member         = models.ForeignKey(Member, on_delete=models.CASCADE, db_column='member_id', related_name='reservations')
    book           = models.ForeignKey(Book,   on_delete=models.CASCADE, db_column='book_id',   related_name='reservations')
    expiry_date    = models.DateField(null=True, blank=True)
    priority       = models.IntegerField(default=1)
    status         = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at     = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'reservations'

    def __str__(self):
        return f"Res #{self.reservation_id} — {self.member.full_name} → {self.book.title}"
