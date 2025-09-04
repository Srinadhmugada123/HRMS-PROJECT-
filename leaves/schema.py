import graphene 
from graphene_django import DjangoObjectType
from .models import Leave, Employee
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from graphql_jwt.shortcuts import get_user_by_token
from django.conf import settings
import jwt


User = get_user_model()
# Graphql type of leave
class LeaveType(DjangoObjectType):
    class Meta:
        model = Leave
        fields = "__all__"


# Graphql Queries
class LeaveQuery(graphene.ObjectType):
    all_leaves = graphene.List(LeaveType)
    leave_by_id = graphene.Field(LeaveType, id=graphene.Int(required=True))
    pending_leaves_for_manager = graphene.List(
        LeaveType,
        manager_id=graphene.Int(required=True)
    )


    def resolve_all_leaves(root, info):
        leaves = Leave.objects.all()
        return leaves if leaves.exists() else []
    
    def resolve_leave_by_id(root, info, id):
        try:
            return Leave.objects.get(id=id)
        except Leave.DoesNotExist:
            return None
    
    def resolve_pending_leaves_for_manager(self, info, manager_id):
        return Leave.objects.filter(
            employee__reporting_manager__id=manager_id,
            status="Pending"
        )



class CreateLeave(graphene.Mutation):
    class Arguments:
        employee_id = graphene.Int(required=True)
        start_date = graphene.types.datetime.Date(required=True)
        end_date   = graphene.types.datetime.Date(required=True)
        reason     = graphene.String(required=True)

    success = graphene.Boolean()
    message = graphene.String()
    leave   = graphene.Field(LeaveType)

    def mutate(self, info, employee_id, start_date, end_date, reason):
        # 1) get employee
        try:
            emp = Employee.objects.get(pk=employee_id)
        except Employee.DoesNotExist:
            return CreateLeave(success=False, message="Employee not found", leave=None)

        # 2) pick the first reviewer
        first_reviewer = emp.reporting_manager
        if not first_reviewer:
            # fallback to HR (role name can be “HR” or “Hr” etc.)
            hr_user = Employee.objects.filter(roles__name__iexact="HR").first()
            first_reviewer = hr_user  # may still be None if no HR exists

        # 3) create the leave
        leave = Leave.objects.create(
            employee=emp,
            start_date=start_date,
            end_date=end_date,
            reason=reason,
            status="Pending",
            # these two fields assume you added them earlier for the workflow
            current_reviewer=first_reviewer,
            final_stage=False,
        )

        msg = "Leave created"
        if not first_reviewer:
            msg += " (no manager/HR found yet)"

        return CreateLeave(success=True, message=msg, leave=leave)


class UpdateLeave(graphene.Mutation):
    class Arguments:
        id = graphene.Int(required=True)
        employee = graphene.Int()
        start_date = graphene.DateTime(required=True)
        end_date = graphene.DateTime(required=True)
        reason = graphene.String()
        status = graphene.String()
    
    leave = graphene.Field(LeaveType)

    def mutate(self, info, id, **kwargs):
        leave = Leave.objects.get(pk=id)
        for field, value in kwargs.items():
            setattr(leave, field, value)
        leave.save()
        return UpdateLeave(leave=leave)


class DeleteLeave(graphene.Mutation):
    class Arguments:
        id = graphene.Int(required=True)
    
    success = graphene.Boolean()

    def mutate(self, info, id):
        try:
            emp = Leave.objects.get(pk=id)
        except Leave.DoesNotExist:
            raise Exception(f"Leave with ID {id} not found")
        emp.delete()
        return DeleteLeave(success=True)


class DecideLeave(graphene.Mutation):
    class Arguments:
        leave_id = graphene.ID(required=True)
        decision = graphene.String(required=True)  # "Approved" / "Rejected"

    leave = graphene.Field(LeaveType)
    success = graphene.Boolean()
    message = graphene.String()

    def mutate(self, info, leave_id, decision):
        # Step 1: Print headers
        headers = info.context.META
        print("HEADERS:", headers)

        # Step 2: Get Authorization header
        auth_header = headers.get("HTTP_AUTHORIZATION")
        print("Authorization header:", auth_header)

        if not auth_header:
            raise PermissionDenied("Authentication required: No token provided")

        try:
            token_type, token = auth_header.split()
            print("Token Type:", token_type)
            print("Token:", token)
        except ValueError:
            raise PermissionDenied("Invalid Authorization header format")

        # Step 3: Decode JWT manually
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
            print("Decoded JWT payload:", payload)
            user_id = int(payload.get("user_id"))
            user = User.objects.get(id=user_id)
            print("Authenticated User:", user)
        except jwt.ExpiredSignatureError:
            print("JWT expired")
            raise PermissionDenied("Token expired")
        except jwt.InvalidTokenError as e:
            print("JWT decode error:", e)
            raise PermissionDenied("Invalid token")
        except User.DoesNotExist:
            print("User from token does not exist")
            raise PermissionDenied("Invalid user")

        # Step 4: Check authentication
        if not user.is_authenticated:
            raise PermissionDenied("Authentication required")

        # Step 5: Fetch leave
        try:
            leave = Leave.objects.get(id=leave_id)
            print(f"Leave fetched: {leave.id}, Status: {leave.status}")
        except Leave.DoesNotExist:
            print("Leave not found")
            return DecideLeave(success=False, message="Leave not found")

        # Step 6: Check if user is reviewer
        if leave.current_reviewer != user:
            print(f"User {user} is not current reviewer {leave.current_reviewer}")
            return DecideLeave(success=False, message="You are not the reviewer")

        # Step 7: Validate decision
        decision = (decision or "").strip().lower()
        print("Decision received:", decision)
        if decision not in {"approved", "rejected"}:
            print("Invalid decision")
            return DecideLeave(success=False, message="Invalid decision")

        # Step 8: Process rejection
        if decision == "rejected":
            leave.status = "Rejected"
            leave.final_stage = True
            leave.current_reviewer = None
            leave.save()
            print("Leave rejected and saved")
            return DecideLeave(leave=leave, success=True, message="Leave rejected")

        # Step 9: Process approval
        print("Processing approval")
        if user.roles.filter(name__iexact="HR").exists():
            leave.status = "Approved"
            leave.final_stage = True
            leave.current_reviewer = None
            print("HR approved, leave finalized")
        elif getattr(user, "reporting_manager", None):
            leave.current_reviewer = user.reporting_manager
            leave.status = "Pending"
            print(f"Escalated to reporting manager: {leave.current_reviewer}")
        else:
            hr_user = Employee.objects.filter(roles__name__iexact="HR").first()
            if hr_user:
                leave.current_reviewer = hr_user
                leave.status = "Pending"
                print(f"Escalated to HR: {hr_user}")
            else:
                leave.status = "Approved"
                leave.final_stage = True
                leave.current_reviewer = None
                print("No HR found, leave finalized")

        # Step 10: Save leave
        leave.save()
        print("Leave saved after approval decision")

        return DecideLeave(leave=leave, success=True, message="Decision recorded")# Combine into schema
class LeaveMutation(graphene.ObjectType):
    create_leave = CreateLeave.Field()
    update_leave = UpdateLeave.Field()
    delete_leave = DeleteLeave.Field()
    decide_leave = DecideLeave.Field()
 

schema = graphene.Schema(query=LeaveQuery, mutation=LeaveMutation)



