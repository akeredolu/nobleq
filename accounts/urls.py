from django.urls import path
from .views import ParentDashboardView

urlpatterns = [
    path('parent/<int:parent_id>/', ParentDashboardView.as_view()),
]
