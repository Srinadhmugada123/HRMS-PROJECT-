from django.db import models
from employees.models import Employee
from django.utils import timezone

class Leave(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    ]

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    current_reviewer = models.ForeignKey(
    Employee, null=True, blank=True, on_delete=models.SET_NULL, related_name="reviewing_leaves"
    )
    final_stage = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.employee.get_full_name()} - {self.status}"




