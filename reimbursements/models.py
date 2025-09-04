from django.db import models
from employees.models import Employee

# Create your models here.
class ReimbursementClaim(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    claim_type = models.CharField(max_length=100)
    submitted_at = models.DateTimeField()
    approve_at = models.DateTimeField(null=True, blank=True)
    remarks = models.TextField(null=True, blank=True)
    status = models.CharField(max_length=30, choices=[
        ('Pending', 'Pending'), 
        ('Approve', 'Approve'), 
        ('Rejected', 'Rejected')
    ], default='pending')
    file = models.FileField(upload_to="reimbursements/", null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True,  null=True, blank=True)

    current_reviewer = models.ForeignKey(
        Employee,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="pending_reimbursements"
    )
    final_stage = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.employee.username} - {self.claim_type} - {self.status}"