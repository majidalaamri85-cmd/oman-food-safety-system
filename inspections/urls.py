from django.urls import path
from . import views
urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('facilities/', views.facility_list, name='facility_list'),
    path('facilities/new/', views.facility_create, name='facility_create'),
    path('risk/', views.risk_list, name='risk_list'),
    path('risk/new/', views.risk_create, name='risk_create'),
    path('visits/', views.visit_plan_list, name='visit_plan_list'),
    path('visits/new/', views.visit_plan_create, name='visit_plan_create'),
    path('import-excel/', views.excel_import, name='excel_import'),
    path('evaluations/new/', views.evaluation_create, name='evaluation_create'),
    path('evaluations/<int:pk>/', views.evaluation_detail, name='evaluation_detail'),
    path('evaluations/<int:pk>/edit/', views.evaluation_edit, name='evaluation_edit'),
    path('evaluations/<int:pk>/approve/', views.evaluation_approve, name='evaluation_approve'),
    path('evaluations/<int:pk>/pdf/', views.evaluation_pdf, name='evaluation_pdf'),

    path('portal/', views.portal_dashboard, name='portal_dashboard'),
    path('portal/request/new/', views.portal_request_create, name='portal_request_create'),
    path('inspectors/', views.inspector_assignments, name='inspector_assignments'),
    path('inspectors/new/', views.inspector_assignment_create, name='inspector_assignment_create'),
    path('enforcement/', views.enforcement_list, name='enforcement_list'),
    path('enforcement/new/', views.enforcement_create, name='enforcement_create'),
    path('evaluations/<int:pk>/generate-enforcement/', views.enforcement_generate_from_evaluation, name='enforcement_generate_from_evaluation'),
    path('enforcement/<int:pk>/pdf/', views.enforcement_pdf, name='enforcement_pdf'),
]
