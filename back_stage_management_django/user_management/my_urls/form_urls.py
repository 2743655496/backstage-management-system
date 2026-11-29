from django.urls import path
from user_management.system_views.form_views import (
    DynamicFormListCreateView,
    DynamicFormDetailView,
    DynamicFormDeleteView,DynamicFormCheckCodeView
)

form_urlpatterns = [
    # 动态表单
    path('', DynamicFormListCreateView.as_view(), name='dynamic-form-list'),
    path('<int:pk>/', DynamicFormDetailView.as_view(), name='dynamic-form-detail'),
    path('<int:pk>/delete/', DynamicFormDeleteView.as_view(), name='dynamic-form-delete'),
    path('check_code/', DynamicFormCheckCodeView.as_view()),
]