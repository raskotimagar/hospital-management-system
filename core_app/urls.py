from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name ='core_app'

router = DefaultRouter()
# Audit-----------------------------------------------------------------
router.register(r'audit-logs', views.AuditLogViewSet)


urlpatterns = [
    path('', include(router.urls)),
]