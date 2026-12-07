from django.urls import path

from .views import RegistrationView, UserRoleUpdateView

urlpatterns = [
    path(
        "register/",
        RegistrationView.as_view(),
    ),
    path("users/<int:pk>/role/", UserRoleUpdateView.as_view(), name="user-role-update"),
]
