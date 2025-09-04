import graphene
from graphene_django import DjangoObjectType
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password, check_password
from django.utils.timezone import now
from rest_framework_simplejwt.tokens import RefreshToken

# Get User Model (Employee is just a custom user if extended)
User = get_user_model()
    
# ========= Utility =========
def get_tokens_for_user(user):
    """
    Given a user, return a dictionary of refresh and access tokens
    to be sent in the response of a JWT-based login endpoint.

    :param user: django.contrib.auth.models.User
    :return: dict with keys "refresh" and "access"
    """
    refresh = RefreshToken.for_user(user)
    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }

# ========= Types =========
class UserType(DjangoObjectType):
    class Meta:
        model = User
        fields = ("id", "username", "email", "phone", "join_date", "department")

class TokenType(graphene.ObjectType):
    refresh = graphene.String()
    access = graphene.String()

# ========= Mutations =========

# ---- Register ----
class RegisterUser(graphene.Mutation):
    class Arguments:
        username = graphene.String(required=True)
        email = graphene.String(required=True)
        password = graphene.String(required=True)
        phone = graphene.String(required=False)
        department_id = graphene.Int(required=False)

    access = graphene.String()
    refresh = graphene.String()
    message = graphene.String()
    success = graphene.Boolean()
    user = graphene.Field(UserType)

    def mutate(self, info, username, email, password, phone=None, department_id=None):
        if User.objects.filter(email=email).exists():
            return RegisterUser(
                access=None,
                refresh=None,
                message="Email already in use",
                success=False,
                user=None
            )

        user = User(
            username=username,
            email=email,
            password=make_password(password),
            phone=phone,
            department_id=department_id
        )
        user.save()

        tokens = get_tokens_for_user(user)
        return RegisterUser(
            access=tokens["access"],
            refresh=tokens["refresh"],
            message="Registration successful",
            success=True,
            user=user
        )

# ---- Login ----
class LoginUser(graphene.Mutation):
    class Arguments:
        email_or_username = graphene.String(required=True)
        password = graphene.String(required=True)

    access = graphene.String()
    refresh = graphene.String()
    username = graphene.String()
    email = graphene.String()
    message = graphene.String()
    success = graphene.Boolean()

    def mutate(self, info, email_or_username, password):
        try:
            if '@' in email_or_username:
                user = User.objects.get(email=email_or_username)
            else:
                user = User.objects.get(username=email_or_username)
        except User.DoesNotExist:
            return LoginUser(
                access=None,
                refresh=None,
                username=None,
                email=None,
                message="Email/Username not found",
                success=False
            )

        if not check_password(password, user.password):
            return LoginUser(
                access=None,
                refresh=None,
                username=None,
                email=None,
                message="Invalid password",
                success=False
            )

        user.last_login = now()
        user.save()

        tokens = get_tokens_for_user(user)
        return LoginUser(
            access=tokens["access"],
            refresh=tokens["refresh"],
            username=user.username,
            email=user.email,
            message="Login successful",
            success=True
        )

# ---- Generate Tokens (refresh) ----
class RefreshAccessToken(graphene.Mutation):
    class Arguments:
        refresh_token = graphene.String(required=True)

    access_token = graphene.String()
    message = graphene.String()
    success = graphene.Boolean()

    def mutate(self, info, refresh_token):
        try:
            refresh = RefreshToken(refresh_token)   # validate refresh
            new_access = refresh.access_token       # generate new access
            return RefreshAccessToken(
                access_token=str(new_access),
                message="New access token generated",
                success=True
            )
        except Exception as e:
            return RefreshAccessToken(
                access_token=None,
                message=f"Invalid refresh token: {str(e)}",
                success=False
            )

# ========= Root Mutation =========
class UserMutation(graphene.ObjectType):
    register_user = RegisterUser.Field()
    login_user = LoginUser.Field()
    refresh_access_token = RefreshAccessToken.Field()
    

schema = graphene.Schema(mutation=UserMutation)
