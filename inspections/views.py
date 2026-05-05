import os, tempfile
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Count, Avg
from django.utils import timezone
from django.contrib import messages
from django.http import FileResponse
from .models import *
from .forms import FacilityForm, EvaluationForm, RiskAssessmentForm, VisitPlanForm, ExcelImportForm
from .pdf import build_evaluation_pdf
from .importers import import_facilities_excel, import_risk_excel

CLASS_LABELS = {'excellent':'ممتاز','good':'جيد','acceptable':'مقبول','weak':'ضعيف'}
RISK_LABELS = {'high':'عالي الخطورة','medium':'متوسط الخطورة','low':'منخفض الخطورة'}

def dashboard(request):
    risk_counts = {x['risk_classification']: x['c'] for x in RiskAssessment.objects.values('risk_classification').annotate(c=Count('id'))}
    class_counts = {x['classification']: x['c'] for x in Evaluation.objects.values('classification').annotate(c=Count('id'))}
    ctx = {
        'facilities_count': Facility.objects.count(),
        'evaluations_count': Evaluation.objects.count(),
        'risk_count': RiskAssessment.objects.count(),
        'planned_count': VisitPlan.objects.filter(status='planned').count(),
        'latest': Evaluation.objects.select_related('facility').order_by('-id')[:10],
        'risk_rows': [(RISK_LABELS.get(k,k), v) for k,v in risk_counts.items()],
        'class_rows': [(CLASS_LABELS.get(k,k), v) for k,v in class_counts.items()],
        'avg_score': Evaluation.objects.aggregate(a=Avg('score'))['a'] or 0,
        'next_visits': VisitPlan.objects.select_related('facility').filter(status='planned').order_by('planned_date')[:8],
        'violations': Response.objects.filter(is_ok=False).select_related('evaluation__facility','criterion').order_by('-id')[:10],
    }
    return render(request, 'inspections/dashboard.html', ctx)

def facility_list(request):
    return render(request, 'inspections/facility_list.html', {'facilities': Facility.objects.select_related('governorate','wilayat').all().order_by('-id')})

def facility_create(request):
    form = FacilityForm(request.POST or None)
    if form.is_valid():
        form.save(); messages.success(request, 'تم حفظ بيانات المنشأة.'); return redirect('facility_list')
    return render(request, 'inspections/form.html', {'form': form, 'title': 'إضافة منشأة'})

def risk_list(request):
    rows = RiskAssessment.objects.select_related('facility').order_by('-assessment_date','-id')
    return render(request, 'inspections/risk_list.html', {'rows': rows})

def risk_create(request):
    form = RiskAssessmentForm(request.POST or None)
    if form.is_valid():
        ra = form.save()
        VisitPlan.objects.get_or_create(facility=ra.facility, risk_assessment=ra, visit_type='routine', defaults={'planned_date': VisitPlan.suggested_next_date(ra.risk_classification)})
        messages.success(request, 'تم حفظ تحليل المخاطر وتوليد زيارة رقابية مقترحة.')
        return redirect('risk_list')
    return render(request, 'inspections/form.html', {'form': form, 'title': 'تحليل مخاطر جديد'})

def visit_plan_list(request):
    rows = VisitPlan.objects.select_related('facility','risk_assessment').order_by('planned_date')
    return render(request, 'inspections/visit_plan_list.html', {'rows': rows})

def visit_plan_create(request):
    form = VisitPlanForm(request.POST or None)
    if form.is_valid():
        form.save(); return redirect('visit_plan_list')
    return render(request, 'inspections/form.html', {'form': form, 'title': 'إضافة زيارة مخططة'})

def excel_import(request):
    form = ExcelImportForm(request.POST or None, request.FILES or None)
    result = None
    if request.method == 'POST' and form.is_valid():
        uploaded = request.FILES['excel_file']
        suffix = os.path.splitext(uploaded.name)[1] or '.xlsx'
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            for chunk in uploaded.chunks(): tmp.write(chunk)
            tmp_path = tmp.name
        try:
            if form.cleaned_data['import_type'] == 'facilities':
                result = import_facilities_excel(tmp_path)
            else:
                result = import_risk_excel(tmp_path)
            messages.success(request, f'تم الاستيراد بنجاح: {result}')
        finally:
            os.unlink(tmp_path)
    return render(request, 'inspections/import_excel.html', {'form': form, 'result': result})

def evaluation_create(request):
    form = EvaluationForm(request.POST or None)
    if form.is_valid():
        ev = form.save()
        for c in Criterion.objects.all():
            Response.objects.create(evaluation=ev, criterion=c, is_ok=True, corrective_action=c.default_corrective_action)
        ev.calculate(); ev.save(); return redirect('evaluation_edit', ev.pk)
    return render(request, 'inspections/form.html', {'form': form, 'title': 'زيارة تقييم جديدة'})

def evaluation_detail(request, pk):
    ev = get_object_or_404(Evaluation, pk=pk)
    return render(request, 'inspections/evaluation_detail.html', {'ev': ev})

def evaluation_edit(request, pk):
    ev = get_object_or_404(Evaluation, pk=pk)
    if request.method == 'POST':
        for r in ev.responses.select_related('criterion'):
            r.is_ok = request.POST.get(f'ok_{r.id}') == '1'
            r.note = request.POST.get(f'note_{r.id}', '')
            r.corrective_action = request.POST.get(f'action_{r.id}', '')
            r.save()
        ev.calculate(); ev.status = 'draft'; ev.save(); messages.success(request, 'تم حفظ التقييم كمسودة.')
        return redirect('evaluation_detail', ev.pk)
    sections = Section.objects.prefetch_related('criteria')
    responses = {r.criterion_id: r for r in ev.responses.all()}
    return render(request, 'inspections/evaluation_edit.html', {'ev': ev, 'sections': sections, 'responses': responses})

def evaluation_approve(request, pk):
    ev = get_object_or_404(Evaluation, pk=pk)
    ev.calculate(); ev.status = 'approved'; ev.approved_at = timezone.now(); ev.save()
    messages.success(request, 'تم اعتماد التقرير النهائي.')
    return redirect('evaluation_detail', pk)

def evaluation_pdf(request, pk):
    ev = get_object_or_404(Evaluation, pk=pk)
    path = build_evaluation_pdf(ev)
    return FileResponse(open(path, 'rb'), as_attachment=True, filename=f'evaluation-{ev.pk}.pdf')

from .forms import FacilityPortalRequestForm, InspectorAssignmentForm, EnforcementCaseForm
from .pdf import build_enforcement_pdf

def portal_dashboard(request):
    return render(request, 'inspections/portal_dashboard.html', {
        'requests': FacilityPortalRequest.objects.select_related('facility').order_by('-id')[:20],
        'facilities': Facility.objects.order_by('-id')[:10],
    })

def portal_request_create(request):
    form = FacilityPortalRequestForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        form.save(); messages.success(request, 'تم تقديم الطلب عبر بوابة المنشآت.'); return redirect('portal_dashboard')
    return render(request, 'inspections/form.html', {'form': form, 'title': 'بوابة المنشآت - تقديم طلب'})

def inspector_assignments(request):
    rows = InspectorAssignment.objects.select_related('governorate','wilayat').order_by('inspector_name')
    return render(request, 'inspections/inspector_assignments.html', {'rows': rows})

def inspector_assignment_create(request):
    form = InspectorAssignmentForm(request.POST or None)
    if form.is_valid():
        form.save(); messages.success(request, 'تم حفظ صلاحية المفتش.'); return redirect('inspector_assignments')
    return render(request, 'inspections/form.html', {'form': form, 'title': 'إضافة صلاحية مفتش'})

def enforcement_list(request):
    rows = EnforcementCase.objects.select_related('facility','evaluation').order_by('-id')
    return render(request, 'inspections/enforcement_list.html', {'rows': rows})

def enforcement_create(request):
    form = EnforcementCaseForm(request.POST or None)
    if form.is_valid():
        form.save(); messages.success(request, 'تم إنشاء إجراء قانوني/رقابي.'); return redirect('enforcement_list')
    return render(request, 'inspections/form.html', {'form': form, 'title': 'إجراء قانوني جديد'})

def enforcement_generate_from_evaluation(request, pk):
    ev = get_object_or_404(Evaluation, pk=pk)
    created = 0
    for r in ev.responses.select_related('criterion').filter(is_ok=False):
        case, was_created = EnforcementCase.objects.get_or_create(
            facility=ev.facility, evaluation=ev, response=r,
            defaults={
                'severity': r.criterion.risk_level,
                'decision': 'temporary_closure' if r.criterion.risk_level == 'critical' else 'warning' if r.criterion.risk_level == 'major' else 'notice',
                'description': f'{r.criterion.code} - {r.criterion.text}\nالملاحظة: {r.note}\nالإجراء التصحيحي: {r.corrective_action}'
            }
        )
        if was_created: created += 1
    messages.success(request, f'تم توليد {created} إجراء رقابي من البنود غير المستوفية.')
    return redirect('enforcement_list')

def enforcement_pdf(request, pk):
    case = get_object_or_404(EnforcementCase, pk=pk)
    path = build_enforcement_pdf(case)
    return FileResponse(open(path, 'rb'), as_attachment=True, filename=f'enforcement-{case.pk}.pdf')
