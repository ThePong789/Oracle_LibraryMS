"""fines/models.py"""
from django.db import models
from loans.models import LoanDetail


class Fine(models.Model):
    STATUS_CHOICES = [('paid', 'Paid'), ('unpaid', 'Unpaid')]

    fine_id         = models.AutoField(primary_key=True)
    loan_detail     = models.OneToOneField(LoanDetail, on_delete=models.CASCADE, db_column='loan_detail_id')
    overdue_days    = models.IntegerField()
    amount          = models.DecimalField(max_digits=10, decimal_places=2)
    fine_status     = models.CharField(max_length=20, choices=STATUS_CHOICES, default='unpaid')
    calculated_date = models.DateField(auto_now_add=True)
    paid_date       = models.DateField(null=True, blank=True)
    updated_at      = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'fines'

    def __str__(self):
        return f"Fine #{self.fine_id} — ${self.amount} [{self.fine_status}]"
