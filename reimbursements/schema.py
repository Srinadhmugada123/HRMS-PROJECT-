import graphene
from graphene_django import DjangoObjectType
from .models import ReimbursementClaim, Employee
from graphene_file_upload.scalars import Upload
from decimal import Decimal
import jwt
from django.conf import settings
from django.core.exceptions import PermissionDenied


# ----------------------------
# Types
# ----------------------------
class ReimbursementType(DjangoObjectType):
    class Meta:
        model = ReimbursementClaim
        fields = "__all__"


# ----------------------------
# Queries
# ----------------------------
class ReimbursementQuery(graphene.ObjectType):
    all_reimbursements = graphene.List(ReimbursementType)
    reimbursement_by_id = graphene.Field(ReimbursementType, id=graphene.Int(required=True))

    def resolve_all_reimbursements(root, info):
        return ReimbursementClaim.objects.all()

    def resolve_reimbursement_by_id(root, info, id):
        try:
            return ReimbursementClaim.objects.get(id=id)
        except ReimbursementClaim.DoesNotExist:
            return None


class CreateReimbursement(graphene.Mutation):
    class Arguments:
        employee_id = graphene.ID(required=True)
        amount = graphene.Float(required=True)
        claim_type = graphene.String(required=True)
        submitted_at = graphene.DateTime(required=True)
        remarks = graphene.String()
        status = graphene.String()
        file = Upload()

    reimbursement = graphene.Field(ReimbursementType)

    def mutate(self, info, employee_id, amount, claim_type, submitted_at, remarks=None, status=None, file=None):
        try:
            employee = Employee.objects.get(id=employee_id)
        except Employee.DoesNotExist:
            raise Exception("Employee not found")

        current_reviewer = getattr(employee, "reporting_manager", None)

        reimbursement = ReimbursementClaim.objects.create(
            employee=employee,
            amount=Decimal(str(amount)),
            claim_type=claim_type,
            submitted_at=submitted_at,
            remarks=remarks,
            status=status or "Pending",
            current_reviewer=current_reviewer
        )

        if file:
            reimbursement.file.save(file.name, file, save=False)
        reimbursement.save()

        print("Reimbursement created:", reimbursement.id)
        print("Employee:", employee.username)
        print("Current reviewer:", current_reviewer)

        return CreateReimbursement(reimbursement=reimbursement)


class UpdateReimbursement(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)
        amount = graphene.Float()
        claim_type = graphene.String()
        remarks = graphene.String()
        status = graphene.String()
        submitted_at = graphene.DateTime()
        file = Upload()  # <- change to Upload

    reimbursement = graphene.Field(ReimbursementType)

    def mutate(self, info, id, **kwargs):
        reimbursement = ReimbursementClaim.objects.get(id=id)
        if "amount" in kwargs and kwargs["amount"] is not None:
            kwargs["amount"] = Decimal(str(kwargs["amount"]))
        for key, value in kwargs.items():
            setattr(reimbursement, key, value)
        reimbursement.save()
        return UpdateReimbursement(reimbursement=reimbursement)


class DeleteReimbursement(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)

    ok = graphene.Boolean()
    message = graphene.String()  # Add message field

    # Remove static method
    def mutate(self, info, id):
        try:
            reimbursement = ReimbursementClaim.objects.get(id=id)
            reimbursement.delete()
            return DeleteReimbursement(
                ok=True,
                message=f"Reimbursement with ID {id} deleted successfully."
            )
        except ReimbursementClaim.DoesNotExist:
            return DeleteReimbursement(
                ok=False,
                message=f"Reimbursement with ID {id} does not exist."
            )


class AdminReimbursementAction(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)
        action = graphene.String(required=True)  # "Approve" / "Reject"
        remarks = graphene.String()

    ok = graphene.Boolean()
    message = graphene.String()
    reimbursement = graphene.Field(ReimbursementType)

    def mutate(self, info, id, action, remarks=None):
        headers = info.context.META
        auth_header = headers.get("HTTP_AUTHORIZATION")

        if not auth_header:
            raise PermissionDenied("Authentication required: No token provided")
        try:
            token_type, token = auth_header.split()
        except ValueError:
            raise PermissionDenied("Invalid Authorization header format")

        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
            user_id = int(payload.get("user_id"))
            user = Employee.objects.get(id=user_id)
        except Exception:
            raise PermissionDenied("Invalid or expired token")

        try:
            reimbursement = ReimbursementClaim.objects.get(id=id)
        except ReimbursementClaim.DoesNotExist:
            return AdminReimbursementAction(ok=False, message="Reimbursement not found.", reimbursement=None)

        if reimbursement.current_reviewer != user:
            return AdminReimbursementAction(ok=False, message="You are not the reviewer.", reimbursement=None)

        action_clean = (action or "").strip().lower()
        if action_clean not in {"approve", "reject"}:
            return AdminReimbursementAction(ok=False, message="Invalid action.", reimbursement=None)

        # Rejection
        if action_clean == "reject":
            reimbursement.status = "Rejected"
            reimbursement.final_stage = True
            reimbursement.current_reviewer = None
            if remarks:
                reimbursement.remarks = remarks
            reimbursement.save()
            return AdminReimbursementAction(ok=True, message="Reimbursement rejected", reimbursement=reimbursement)

        # Approval
        if user.roles.filter(name__iexact="HR").exists():
            reimbursement.status = "Approve"
            reimbursement.final_stage = True
            reimbursement.current_reviewer = None
            print("HR approved, reimbursement finalized")
        elif getattr(user, "reporting_manager", None):
    # escalate to next manager
            reimbursement.current_reviewer = user.reporting_manager
            reimbursement.status = "Pending"
        else:
    # find any HR if no manager
            hr_user = Employee.objects.filter(roles__name__iexact="HR").first()
            if hr_user:
                reimbursement.current_reviewer = hr_user
                reimbursement.status = "Pending"
            else:
                reimbursement.status = "Approve"
                reimbursement.final_stage = True
                reimbursement.current_reviewer = None

        if remarks:
            reimbursement.remarks = remarks

        reimbursement.save()
        return AdminReimbursementAction(ok=True, message="Decision recorded", reimbursement=reimbursement)


# ----------------------------
# Mutation Root
# ----------------------------
class ReimbursementMutation(graphene.ObjectType):
    create_reimbursement = CreateReimbursement.Field()
    update_reimbursement = UpdateReimbursement.Field()
    delete_reimbursement = DeleteReimbursement.Field()
    admin_reimbursement_action = AdminReimbursementAction.Field()


# ----------------------------
# Schema
# ----------------------------
schema = graphene.Schema(query=ReimbursementQuery, mutation=ReimbursementMutation)
