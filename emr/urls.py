from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'emr'

router = DefaultRouter()
# EMR-------------------------------------------------------
router.register(r'encounters', views.EncounterViewSet)
router.register(r'vital-signs', views.VitalSignViewSet)
router.register(r'clinical-notes', views.ClinicalNoteViewSet)

urlpatterns = [
    path('', include(router.urls))
]
