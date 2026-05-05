from django.contrib import admin
from .models import *

for model in [Governorate, Wilayat, Facility, Section, Criterion, RiskAssessment, VisitPlan, Evaluation, Response, ResponseImage, LabSample, FacilityPortalRequest, InspectorAssignment, EnforcementCase]:
    try:
        admin.site.register(model)
    except admin.sites.AlreadyRegistered:
        pass
