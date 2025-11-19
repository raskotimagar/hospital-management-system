from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'staff'
router = DefaultRouter()

# Staff & HR--------------------------------

router.register(r'roles', views.RoleViewSet)
router.register(r'staff', views.StaffViewSet)
router.register(r'doctors', views.DoctorViewSet)
router.register(r'shifts', views.ShiftViewSet)
router.register(r'staff-schedules', views.StaffSchedleViewSet)

urlpatterns = [
    path('', include(router.urls))
]