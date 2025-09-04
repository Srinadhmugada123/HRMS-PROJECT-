import graphene
from graphene_django import DjangoObjectType
from .models import Department

# GraphQL type for Department model
class DepartmentType(DjangoObjectType):
    class Meta:
        model = Department
        fields = ("id", "name")


# QUERIES
class DepartmentQuery(graphene.ObjectType):
    all_departments = graphene.List(DepartmentType)
    department_by_id = graphene.Field(DepartmentType, id=graphene.Int(required=True))

    def resolve_all_departments(root, info):
        departments = Department.objects.all()
        if not departments.exists():
            return "No departments found"# Return empty list if no departments found
        return departments

    def resolve_department_by_id(root, info, id):
        try:
            return Department.objects.get(pk=id)
        except Department.DoesNotExist:
            return None


# MUTATIONS
class CreateDepartment(graphene.Mutation):
    class Arguments:
        name = graphene.String(required=True)

    department = graphene.Field(DepartmentType)
    success = graphene.Boolean()
    message = graphene.String()

    def mutate(self, info, name):
        if Department.objects.filter(name=name).exists():
            return CreateDepartment(
                success=False, 
                message="Department already exists"
            )
        department = Department.objects.create(name=name)
        return CreateDepartment(
            department=department, 
            success=True, 
            message="Department created successfully"
        )


class UpdateDepartment(graphene.Mutation):
    class Arguments:
        id = graphene.Int(required=True)
        name = graphene.String(required=True)

    department = graphene.Field(DepartmentType)
    success = graphene.Boolean()
    message = graphene.String()

    def mutate(self, info, id, name):
        try:
            department = Department.objects.get(pk=id)
        except Department.DoesNotExist:
            return UpdateDepartment(
                success=False, 
                message=f"Department with ID {id} not found"
            )
        
        department.name = name
        department.save()
        return UpdateDepartment(
            department=department, 
            success=True, 
            message="Department updated successfully"
        )


class DeleteDepartment(graphene.Mutation):
    class Arguments:
        id = graphene.Int(required=True)

    success = graphene.Boolean()
    message = graphene.String()

    def mutate(self, info, id):
        try:
            department = Department.objects.get(pk=id)
        except Department.DoesNotExist:
            return DeleteDepartment(
                success=False, 
                message=f"Department with ID {id} not found"
            )
        
        department.delete()
        return DeleteDepartment(
            success=True, 
            message=f"Department {id} deleted successfully"
        )


class DepartmentMutation(graphene.ObjectType):
    create_department = CreateDepartment.Field()
    update_department = UpdateDepartment.Field()
    delete_department = DeleteDepartment.Field()


schema = graphene.Schema(query=DepartmentQuery, mutation=DepartmentMutation)