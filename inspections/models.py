from django.db import models
from django.utils import timezone
from datetime import timedelta

class Governorate(models.Model):
    name = models.CharField(max_length=100, unique=True)
    def __str__(self): return self.name

class Wilayat(models.Model):
    governorate = models.ForeignKey(Governorate, on_delete=models.CASCADE, related_name='wilayats')
    name = models.CharField(max_length=100)
    class Meta: unique_together = ('governorate', 'name')
    def __str__(self): return self.name

class Facility(models.Model):
    name = models.CharField('الاسم التجاري', max_length=255)
    activity = models.CharField('نوع النشاط', max_length=255, blank=True)
    license_no = models.CharField('رقم رخصة مزاولة النشاط', max_length=100, blank=True)
    cr_no = models.CharField('رقم السجل التجاري', max_length=100, blank=True)
    governorate = models.ForeignKey(Governorate, on_delete=models.SET_NULL, null=True, blank=True)
    wilayat = models.ForeignKey(Wilayat, on_delete=models.SET_NULL, null=True, blank=True)
    contact_name = models.CharField(max_length=200, blank=True)
    contact_title = models.CharField(max_length=200, blank=True)
    phone = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)
    quality_manager = models.CharField(max_length=200, blank=True)
    quality_manager_phone = models.CharField(max_length=50, blank=True)
    products = models.TextField(blank=True)
    distribution = models.CharField(max_length=200, blank=True)
    water_source = models.CharField(max_length=200, blank=True)
    daily_production_actual = models.CharField(max_length=200, blank=True)
    daily_production_allowed = models.CharField(max_length=200, blank=True)
    final_store_area = models.CharField(max_length=200, blank=True)
    approval_status = models.CharField(max_length=30, choices=[('new','جديد'),('approved','معتمد'),('conditional','اعتماد مشروط'),('suspended','معلق'),('withdrawn','مسحوب')], default='new')
    source_file = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self): return self.name
    @property
    def latest_risk(self):
        return self.risk_assessments.order_by('-assessment_date','-id').first()

class Section(models.Model):
    name = models.CharField(max_length=200, unique=True)
    sort_order = models.PositiveIntegerField(default=1)
    class Meta: ordering = ['sort_order']
    def __str__(self): return self.name

class Criterion(models.Model):
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='criteria')
    code = models.CharField(max_length=10, unique=True)
    text = models.TextField()
    default_corrective_action = models.TextField(blank=True)
    risk_level = models.CharField(max_length=20, choices=[('minor','بسيطة'),('major','متوسطة'),('critical','جسيمة')], default='major')
    sort_order = models.PositiveIntegerField(default=1)
    class Meta: ordering = ['section__sort_order', 'sort_order']
    def __str__(self): return f'{self.code} - {self.text[:40]}'

class RiskAssessment(models.Model):
    RISK_CLASS = [('high','عالي الخطورة'),('medium','متوسط الخطورة'),('low','منخفض الخطورة')]
    facility = models.ForeignKey(Facility, on_delete=models.CASCADE, related_name='risk_assessments')
    assessment_date = models.DateField(default=timezone.now)
    product_risk = models.FloatField(default=1, help_text='نوع المنتج الغذائي: 1/5/10')
    compliance_history = models.FloatField(default=1, help_text='سجل الامتثال: 1/5/10')
    fsms_haccp = models.FloatField(default=1, help_text='تطبيق HACCP/ISO: 1/5/10')
    production_volume = models.FloatField(default=1, help_text='حجم الإنتاج والفئة المستهدفة: 1/5/10')
    other_indicators = models.FloatField(default=1, help_text='شكاوى/عينات/تتبع: 1/5/10')
    total_score = models.FloatField(default=0)
    risk_classification = models.CharField(max_length=20, choices=RISK_CLASS, default='low')
    source_file = models.CharField(max_length=255, blank=True)
    notes = models.TextField(blank=True)
    def calculate(self):
        self.total_score = round((self.product_risk*0.30)+(self.compliance_history*0.25)+(self.fsms_haccp*0.20)+(self.production_volume*0.15)+(self.other_indicators*0.10), 2)
        self.risk_classification = 'high' if self.total_score >= 7.5 else 'medium' if self.total_score >= 4 else 'low'
        return self.total_score
    def save(self, *args, **kwargs):
        self.calculate()
        super().save(*args, **kwargs)
    def __str__(self): return f'{self.facility} - {self.total_score} ({self.get_risk_classification_display()})'

class VisitPlan(models.Model):
    STATUS = [('planned','مخططة'),('done','منفذة'),('delayed','متأخرة'),('cancelled','ملغاة')]
    facility = models.ForeignKey(Facility, on_delete=models.CASCADE, related_name='visit_plans')
    risk_assessment = models.ForeignKey(RiskAssessment, on_delete=models.SET_NULL, null=True, blank=True)
    planned_date = models.DateField()
    visit_type = models.CharField(max_length=50, choices=[('routine','دورية'),('complaint','شكوى/بلاغ'),('followup','متابعة'),('approval','اعتماد')], default='routine')
    status = models.CharField(max_length=20, choices=STATUS, default='planned')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    @staticmethod
    def suggested_next_date(risk_classification):
        today = timezone.now().date()
        if risk_classification == 'high': return today + timedelta(days=180)
        if risk_classification == 'medium': return today + timedelta(days=365)
        return today + timedelta(days=730)
    def __str__(self): return f'{self.facility} - {self.planned_date}'

class Evaluation(models.Model):
    STATUS = [('draft','مسودة'),('approved','معتمد')]
    CLASS = [('excellent','ممتاز'),('good','جيد'),('acceptable','مقبول'),('weak','ضعيف')]
    facility = models.ForeignKey(Facility, on_delete=models.CASCADE, related_name='evaluations')
    visit_date = models.DateField(default=timezone.now)
    inspector_name = models.CharField(max_length=200, blank=True)
    visit_type = models.CharField(max_length=50, choices=[('routine','دورية'),('complaint','شكوى/بلاغ'),('followup','متابعة'),('approval','اعتماد')], default='routine')
    status = models.CharField(max_length=20, choices=STATUS, default='draft')
    score = models.FloatField(default=100)
    classification = models.CharField(max_length=20, choices=CLASS, default='excellent')
    approved_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    def calculate(self):
        total = self.responses.count() or Criterion.objects.count()
        ok = self.responses.filter(is_ok=True).count()
        self.score = round((ok / total) * 100, 2) if total else 0
        self.classification = 'excellent' if self.score >= 86 else 'good' if self.score >= 70 else 'acceptable' if self.score >= 41 else 'weak'
        return self.score
    def __str__(self): return f'{self.facility} - {self.visit_date}'

class Response(models.Model):
    evaluation = models.ForeignKey(Evaluation, on_delete=models.CASCADE, related_name='responses')
    criterion = models.ForeignKey(Criterion, on_delete=models.CASCADE)
    is_ok = models.BooleanField(default=True)
    note = models.TextField(blank=True)
    corrective_action = models.TextField(blank=True)
    class Meta: unique_together = ('evaluation', 'criterion')

class ResponseImage(models.Model):
    response = models.ForeignKey(Response, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='violations/')
    caption = models.CharField(max_length=255, blank=True)

class LabSample(models.Model):
    facility = models.ForeignKey(Facility, on_delete=models.CASCADE)
    evaluation = models.ForeignKey(Evaluation, on_delete=models.SET_NULL, null=True, blank=True)
    sample_no = models.CharField(max_length=100)
    sample_type = models.CharField(max_length=200, blank=True)
    sample_date = models.DateField(default=timezone.now)
    result = models.CharField(max_length=50, choices=[('pending','قيد الفحص'),('pass','مطابق'),('fail','غير مطابق')], default='pending')
    notes = models.TextField(blank=True)

class FacilityPortalRequest(models.Model):
    REQUEST_STATUS = [
        ('submitted','مقدم'),('under_review','قيد المراجعة'),('need_info','بحاجة لاستكمال'),
        ('approved','مقبول'),('rejected','مرفوض')
    ]
    facility = models.ForeignKey(Facility, on_delete=models.CASCADE, related_name='portal_requests')
    request_type = models.CharField(max_length=50, choices=[('new_approval','طلب اعتماد جديد'),('renewal','تجديد اعتماد'),('corrective_evidence','رفع أدلة تصحيحية')], default='new_approval')
    submitted_by = models.CharField(max_length=200, blank=True)
    submitted_email = models.EmailField(blank=True)
    status = models.CharField(max_length=30, choices=REQUEST_STATUS, default='submitted')
    description = models.TextField(blank=True)
    document = models.FileField(upload_to='portal_documents/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self): return f'{self.facility} - {self.get_request_type_display()}'

class InspectorAssignment(models.Model):
    inspector_name = models.CharField(max_length=200)
    inspector_email = models.EmailField(blank=True)
    governorate = models.ForeignKey(Governorate, on_delete=models.SET_NULL, null=True, blank=True)
    wilayat = models.ForeignKey(Wilayat, on_delete=models.SET_NULL, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    def __str__(self): return self.inspector_name

class EnforcementCase(models.Model):
    SEVERITY = [('minor','بسيطة'),('major','متوسطة'),('critical','جسيمة')]
    DECISION = [('guidance','توجيه شفهي'),('notice','تنبيه كتابي'),('warning','إنذار كتابي'),('fine','غرامة'),('suspend_line','إيقاف خط إنتاج'),('temporary_closure','إغلاق مؤقت'),('withdraw_approval','سحب الاعتماد'),('refer_prosecution','إحالة للادعاء العام')]
    STATUS = [('open','مفتوحة'),('under_followup','قيد المتابعة'),('closed','مغلقة'),('escalated','مصعدة')]
    facility = models.ForeignKey(Facility, on_delete=models.CASCADE, related_name='enforcement_cases')
    evaluation = models.ForeignKey(Evaluation, on_delete=models.SET_NULL, null=True, blank=True, related_name='enforcement_cases')
    response = models.ForeignKey(Response, on_delete=models.SET_NULL, null=True, blank=True, related_name='enforcement_cases')
    severity = models.CharField(max_length=20, choices=SEVERITY, default='major')
    decision = models.CharField(max_length=40, choices=DECISION, default='warning')
    status = models.CharField(max_length=30, choices=STATUS, default='open')
    legal_basis = models.CharField(max_length=255, blank=True, default='قانون سلامة الغذاء واللوائح ذات الصلة')
    corrective_deadline = models.DateField(null=True, blank=True)
    description = models.TextField(blank=True)
    decision_text = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    def suggest_decision(self):
        if self.severity == 'critical':
            return 'temporary_closure'
        if self.severity == 'major':
            return 'warning'
        return 'notice'
    def save(self, *args, **kwargs):
        if not self.decision:
            self.decision = self.suggest_decision()
        if not self.corrective_deadline:
            today = timezone.now().date()
            self.corrective_deadline = today + timedelta(days=2 if self.severity=='critical' else 14 if self.severity=='major' else 30)
        if not self.decision_text:
            self.decision_text = f'بناءً على نتائج الزيارة الرقابية، تقرر اتخاذ إجراء: {self.get_decision_display()}، وعلى المنشأة تنفيذ الإجراءات التصحيحية قبل تاريخ {self.corrective_deadline}.'
        super().save(*args, **kwargs)
    def __str__(self): return f'{self.facility} - {self.get_decision_display()}'
