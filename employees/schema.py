# my_app/schema.py
import graphene
from graphene_django.types import DjangoObjectType
from .models import Employee, Role, Department
# from employees.models import Employee, Department, Role


class RoleType(DjangoObjectType):
    class Meta:
        model = Role
        fields = "__all__"

# Define Employee Type
class EmployeeType(DjangoObjectType):
    class Meta:
        model = Employee
        fields = "__all__"

# Queries
class EmployeeQuery(graphene.ObjectType):
    # Get all employees
    all_employees = graphene.List(EmployeeType)
    # Get employee by ID
    employee_by_id = graphene.Field(EmployeeType, id=graphene.Int(required=True))
    # Get all managers
    all_managers = graphene.List(EmployeeType)
    # Get team members by manager ID
    team_members = graphene.List(EmployeeType, manager_id=graphene.Int(required=True))

    all_roles = graphene.List(RoleType)

# -----------Get all roles -------------
    def resolve_all_roles(self, info):
        roles = Role.objects.all()
        if not roles.exists():
            raise Exception("No Roles found")
        return roles

# ------------Get all employees ----------------
    def resolve_all_employees(self, info):
        employees = Employee.objects.all()
        if not employees.exists():
            raise Exception("No employees found")
        return employees

#------------Get employee by id ------------------
    def resolve_employee_by_id(self, info, id):
        try:
            return Employee.objects.get(pk=id)
        except Employee.DoesNotExist:
            raise Exception(f"Employee with ID {id} not found")
    
# ---------Get manager -------------------
    def resolve_all_managers(self, info):
    # Employees who are reporting managers
        reporting_managers = Employee.objects.filter(
        id__in=Employee.objects.values_list("reporting_manager", flat=True).distinct()
        )

    # Employees who have "Manager" role
        role_managers = Employee.objects.filter(roles__name="Manager")

    # Combine both querysets, remove duplicates
        return (reporting_managers | role_managers).distinct()

#------------Get team members by managers --------------------------
    def resolve_team_members(self, info, manager_id):
        # Get all employees whose reporting_manager is the given manager_id
        return Employee.objects.filter(reporting_manager_id=manager_id)


# create role mutation
class CreateRole(graphene.Mutation):
    class Arguments:
        name = graphene.String(required=True)

    role = graphene.Field(lambda: RoleType)

    def mutate(self, info, name):
        role = Role.objects.create(name=name)
        return CreateRole(role=role)


# Mutations
class CreateEmployee(graphene.Mutation):
    class Arguments:
        name = graphene.String(required=True)
        email = graphene.String(required=True)
        department = graphene.String(required=True)
        join_date = graphene.DateTime()
        reporting_manager = graphene.String(required=True)
        first_name = graphene.String()
        last_name = graphene.String()
        role_id = graphene.List(graphene.Int)

    employee = graphene.Field(EmployeeType)

    def mutate(self, info, name, email, department, role_id=None):
        emp = Employee.objects.create(
            name=name, email=email, department=department, 
        )
        if role_id:
            emp.roles.set(role_id)
        return CreateEmployee(employee=emp)


class UpdateEmployee(graphene.Mutation):
    class Arguments:
        id = graphene.Int(required=True)
        name = graphene.String()
        email = graphene.String()
        department = graphene.Int()
        join_date = graphene.DateTime()
        reporting_manager = graphene.Int()
        first_name = graphene.String()
        last_name = graphene.String()
        role_id = graphene.List(graphene.Int)



    employee = graphene.Field(EmployeeType)

    def mutate(self, info, id, **kwargs):
        try:
            emp = Employee.objects.get(pk=id)
        except Employee.DoesNotExist:
            raise Exception(f"Employee with ID {id} not found")
        

        #Department update
        if "department" in kwargs:
            try:
                dept = Department.objects.get(pk=kwargs["department"])
                emp.department = dept
            except Department.DoesNotExist:
                raise Exception(f"Department with ID {kwargs['department']} not found")
            del kwargs["department"]  
        
        #Reporting manager update
        if "reporting_manager" in kwargs:
            manager = Employee.objects.get(pk=kwargs["reporting_manager"])
            emp.reporting_manager = manager
            del kwargs["reporting_manager"]
        
        if "role_id" in kwargs:
            emp.roles.set(kwargs["role_id"])
            del kwargs["role_id"]
        
        for field, value in kwargs.items():
            setattr(emp, field, value)
    
        emp.save()
        return UpdateEmployee(employee=emp)

class DeleteEmployee(graphene.Mutation):
    class Arguments:
        id = graphene.Int(required=True)

    ok = graphene.Boolean()

    def mutate(self, info, id):
        try:
            emp = Employee.objects.get(pk=id)
        except Employee.DoesNotExist:
            raise Exception(f"Employee with ID {id} not found")
        emp.delete()
        return DeleteEmployee(ok=True)

# Main Mutation Class
class EmployeeMutation(graphene.ObjectType):
    create_employee = CreateEmployee.Field()
    update_employee = UpdateEmployee.Field()
    delete_employee = DeleteEmployee.Field()
    create_role = CreateRole.Field()

# Main Schema
schema = graphene.Schema(query=EmployeeQuery, mutation=EmployeeMutation)
