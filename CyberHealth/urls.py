from django.urls import path
from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from cyberhealthapp import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index, name='index'),
    path('register/', views.register, name='register'),
    path('login/', LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', LogoutView.as_view(next_page='index'), name='logout'),
    path("incidents/", views.incidents, name="incidents"),
    path("analytics/", views.analytics, name="analytics"),
    path("incident/<int:pk>/", views.incident_detail, name="incident_detail"),
]
