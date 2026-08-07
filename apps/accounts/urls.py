from django.urls import path
from . import views

urlpatterns = [
    path("register/", views.register, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("forgot-password/", views.forgot_password, name="forgot-password"),
    path("reset-password/", views.reset_password, name="reset-password"),
    path("send-otp/", views.send_otp, name="send_otp"),
    path("verify-otp/", views.verify_otp, name="verify_otp"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("send-email/", views.send_test_email, name="send-email"),
    path(
        "roles/",
        views.role_list,
        name="role-list",
    ),
    path("roles/create/", views.role_create, name="role-create"),
    path("roles/<int:pk>/edit/", views.role_edit, name="role-edit"),
    path("roles/<int:pk>/delete/", views.role_delete, name="role-delete"),
    path(
        "users/",
        views.user_list,
        name="user_list",
    ),
    path("users/<int:id>/assign-role/", views.assign_role, name="assign_role"),

    path(
        "users/<int:pk>/status/",
        views.user_status,
        name="user-status",
    ),
    path('profile/create/', views.create_user_view, name='create_user'),
    path('profile/<int:id>/', views.user_details_view, name='user_details'),
    path('profile/<int:id>/edit/', views.edit_user_profile, name='edit_user_profile'),
    path('profile/<int:id>/delete/', views.delete_user_account, name='delete_account'),
]