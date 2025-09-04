import graphene
from graphene import ObjectType
import graphql_jwt
from employees.schema import EmployeeQuery, EmployeeMutation
from accounts.schema import UserMutation
from departments.schema import DepartmentQuery, DepartmentMutation
from leaves.schema import LeaveQuery, LeaveMutation
from reimbursements.schema import ReimbursementQuery, ReimbursementMutation


class Query(
    EmployeeQuery,
    DepartmentQuery,
    LeaveQuery,
    ReimbursementQuery,
    graphene.ObjectType
):

    ping = graphene.String()

    def resolve_ping(root, info):
        return "pong"

class Mutation(
    UserMutation,
    EmployeeMutation,
    DepartmentMutation,
    LeaveMutation,
    ReimbursementMutation,

    graphene.ObjectType
):
    token_auth = graphql_jwt.ObtainJSONWebToken.Field()
    verify_token = graphql_jwt.Verify.Field()
    refresh_token = graphql_jwt.Refresh.Field()


schema = graphene.Schema(query=Query, mutation=Mutation)
