from rest_framework.routers import DefaultRouter
from django.urls import path, include

from .views import (
    PatientViewSet,
    DoctorViewSet,
    AppointmentViewSet,
    SignupView,
    LoginView
)

router = DefaultRouter()

router.register(r'patients', PatientViewSet)
router.register(r'doctors', DoctorViewSet)
router.register(r'appointments', AppointmentViewSet)

urlpatterns = [
    path('signup/', SignupView.as_view()),
    path('login/', LoginView.as_view()),

    path('', include(router.urls)),
]