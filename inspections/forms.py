from django import forms
from .models import Facility, Evaluation, RiskAssessment, VisitPlan, FacilityPortalRequest, InspectorAssignment, EnforcementCase

class FacilityForm(forms.ModelForm):
    class Meta:
        model = Facility
        fields = '__all__'

class EvaluationForm(forms.ModelForm):
    class Meta:
        model = Evaluation
        fields = ['facility','visit_date','visit_type','inspector_name','notes']
        widgets = {'visit_date': forms.DateInput(attrs={'type':'date'})}

class RiskAssessmentForm(forms.ModelForm):
    class Meta:
        model = RiskAssessment
        fields = ['facility','assessment_date','product_risk','compliance_history','fsms_haccp','production_volume','other_indicators','notes']
        widgets = {'assessment_date': forms.DateInput(attrs={'type':'date'})}

class VisitPlanForm(forms.ModelForm):
    class Meta:
        model = VisitPlan
        fields = ['facility','planned_date','visit_type','status','notes']
        widgets = {'planned_date': forms.DateInput(attrs={'type':'date'})}

class FacilityPortalRequestForm(forms.ModelForm):
    class Meta:
        model = FacilityPortalRequest
        fields = ['facility','request_type','submitted_by','submitted_email','description','document']

class InspectorAssignmentForm(forms.ModelForm):
    class Meta:
        model = InspectorAssignment
        fields = '__all__'

class EnforcementCaseForm(forms.ModelForm):
    class Meta:
        model = EnforcementCase
        fields = ['facility','evaluation','response','severity','decision','status','legal_basis','corrective_deadline','description','decision_text']
        widgets = {'corrective_deadline': forms.DateInput(attrs={'type':'date'})}

class ExcelImportForm(forms.Form):
    IMPORT_TYPES = [('facilities','مخرج 1 - بيانات المصانع'),('risk','مخرج 2 - تحليل المخاطر')]
    import_type = forms.ChoiceField(label='نوع الاستيراد', choices=IMPORT_TYPES)
    excel_file = forms.FileField(label='ملف Excel')
