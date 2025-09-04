"""
URL configuration for hrms_backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
# from django.contrib import admin
# from django.urls import path
# from django.conf import settings
# from django.conf.urls.static import static
# from graphene_file_upload.django import FileUploadGraphQLView
# from django.views.decorators.csrf import csrf_exempt

# # DRF
# from rest_framework.authentication import TokenAuthentication, SessionAuthentication
# from rest_framework.exceptions import AuthenticationFailed
# from rest_framework.request import Request  # ✅ needed

# from .schema import schema


# class AuthenticatedGraphQLView(FileUploadGraphQLView):
#     """
#     Custom GraphQL view that supports:
#     ✅ File uploads
#     ✅ DRF TokenAuthentication + SessionAuthentication
#     """

#     authentication_classes = [TokenAuthentication, SessionAuthentication]

#     def dispatch(self, request, *args, **kwargs):
#         # ✅ Wrap Django WSGIRequest into DRF Request
#         drf_request = Request(request)

#         # Run DRF authentication
#         for authenticator in self.authentication_classes:
#             auth = authenticator()
#             try:
#                 user_auth_tuple = auth.authenticate(drf_request)
#             except AuthenticationFailed as e:
#                 print("❌ Authentication failed:", str(e))
#                 request.user = None
#                 break

#             if user_auth_tuple is not None:
#                 request.user, _ = user_auth_tuple
#                 print("✅ Authenticated user:", request.user)
#                 break

#         return super().dispatch(request, *args, **kwargs)


# urlpatterns = [
#     path("admin/", admin.site.urls),
#     path(
#         "graphql/",
#         csrf_exempt(
#             AuthenticatedGraphQLView.as_view(graphiql=True, schema=schema)
#         ),
#     ),
# ]

# if settings.DEBUG:
#     urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from graphene_file_upload.django import FileUploadGraphQLView
from django.views.decorators.csrf import csrf_exempt
from .schema import schema

urlpatterns = [
    path("admin/", admin.site.urls),
    path("graphql/", csrf_exempt(FileUploadGraphQLView.as_view(graphiql=True, schema=schema))),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

