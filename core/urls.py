from django.contrib import admin
from django.urls import path, include
from patients import views  # import home view
from django.contrib.auth import views as auth_views


urlpatterns = [
    path("admin/", admin.site.urls),
    path("patients/", include("patients.urls")),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", views.home, name="home"),   # 👈 root URL now shows homepage
    path("accounts/login/", auth_views.LoginView.as_view(template_name="patients/patient_login.html"), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
]
