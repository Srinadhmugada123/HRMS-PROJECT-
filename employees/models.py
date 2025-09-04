from django.db import models
from django.contrib.auth.models import AbstractUser
from departments.models import Department  



class Role(models.Model):
    name = models.CharField(max_length=100)


class Employee(AbstractUser):
    phone = models.CharField(max_length=20, null=True, blank=True)
    join_date = models.DateField(null=True, blank=True)
    department = models.ForeignKey(
        Department, on_delete=models.CASCADE, null=True, blank=True
    )
    reporting_manager = models.ForeignKey(
        'self', on_delete=models.SET_NULL, null=True, blank=True, related_name='team_members'
    )

    roles = models.ManyToManyField(Role, related_name="employees")
    


    def __str__(self):
        return self.get_full_name()


class Manager(models.Model):
    employee = models.OneToOneField(
        Employee,
        on_delete=models.CASCADE,
        related_name="manager_profile"
    )

    def __str__(self):
        return f"Manager: {self.employee.get_full_name()}"


