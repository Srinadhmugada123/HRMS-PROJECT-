from django.shortcuts import render
from graphene_django.views import GraphQLView
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

class DRFAuthenticatedGraphQLView(GraphQLView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    @method_decorator(csrf_exempt)
    def dispatch(self, request, *args, **kwargs):
        # Attach DRF authentication
        for authenticator in self.authentication_classes:
            user_auth_tuple = authenticator().authenticate(request)
            if user_auth_tuple is not None:
                request.user, request.auth = user_auth_tuple
                break
        return super().dispatch(request, *args, **kwargs)
