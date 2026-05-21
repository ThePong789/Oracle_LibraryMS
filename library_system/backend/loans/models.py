"""
loans/models.py
Oracle tables: loans, loan_details, loan_process
loan_details.status CHECK: borrowed / returned / late / lost
"""
from django.db import models
from accounts.models import Member, Staff
from books.models import BookCopy


class Loan(models.Model):
    STATUS_CHOICES = [
        ('borrowed',  'Borrowed'),
        ('returned',  'Returned'),
        ('late',      'Late'),
        ('lost',      'Lost'),
    ]
    loan_id     = models.AutoField(primary_key=True)
    member      = models.ForeignKey(Member,   on_delete=models.PROTECT, db_column='member_id', related_name='loans')
    staff       = models.ForeignKey(Staff,    on_delete=models.PROTECT, db_column='staff_id')
    loan_date   = models.DateField(auto_now_add=True)
    due_date    = models.DateField()
    return_date = models.DateField(null=True, blank=True)
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default='borrowed')
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'loans'

    def __str__(self):
        return f"Loan #{self.loan_id} — {self.member.full_name}"

    @property
    def is_overdue(self):
        import datetime
        return self.status == 'borrowed' and self.due_date < datetime.date.today()


class LoanDetail(models.Model):
    STATUS_CHOICES = [
        ('borrowed',  'Borrowed'),
        ('returned',  'Returned'),
        ('late',      'Late'),
        ('lost',      'Lost'),
    ]
    loan_detail_id = models.AutoField(primary_key=True)
    loan           = models.ForeignKey(Loan,     on_delete=models.CASCADE, db_column='loan_id',  related_name='details')
    copy           = models.ForeignKey(BookCopy, on_delete=models.PROTECT, db_column='copy_id')
    return_date    = models.DateField(null=True, blank=True)
    status         = models.CharField(max_length=20, choices=STATUS_CHOICES, default='borrowed', null=True, blank=True)
    created_at     = models.DateTimeField(auto_now_add=True)
    updated_at     = models.DateTimeField(auto_now=True)

    class Meta:
        db_table        = 'loan_details'
        unique_together = ('loan', 'copy')

    def __str__(self):
        return f"Detail #{self.loan_detail_id} [{self.copy.barcode}]"


class LoanProcess(models.Model):
    ACTION_CHOICES = [
        ('borrow', 'Borrow'),
        ('return', 'Return'),
        ('fine',   'Fine'),
        ('lost',   'Lost'),
    ]
    process_id  = models.AutoField(primary_key=True)
    loan        = models.ForeignKey(Loan,  on_delete=models.CASCADE, db_column='loan_id',  related_name='processes')
    action      = models.CharField(max_length=20, choices=ACTION_CHOICES)
    old_status  = models.CharField(max_length=20, blank=True, null=True)
    new_status  = models.CharField(max_length=20, blank=True, null=True)
    action_date = models.DateTimeField(auto_now_add=True)
    staff       = models.ForeignKey(Staff, on_delete=models.PROTECT, db_column='staff_id')
    description = models.CharField(max_length=500, blank=True, null=True)

    class Meta:
        db_table = 'loan_process'

    def __str__(self):
        return f"Process #{self.process_id} — {self.action}"
