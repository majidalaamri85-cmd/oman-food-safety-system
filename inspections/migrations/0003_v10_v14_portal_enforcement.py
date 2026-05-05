from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone

class Migration(migrations.Migration):
    dependencies = [('inspections', '0002_v8_risk_imports')]
    operations = [
        migrations.CreateModel(
            name='InspectorAssignment',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('inspector_name', models.CharField(max_length=200)),
                ('inspector_email', models.EmailField(blank=True, max_length=254)),
                ('is_active', models.BooleanField(default=True)),
                ('notes', models.TextField(blank=True)),
                ('governorate', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='inspections.governorate')),
                ('wilayat', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='inspections.wilayat')),
            ],
        ),
        migrations.CreateModel(
            name='FacilityPortalRequest',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('request_type', models.CharField(choices=[('new_approval','طلب اعتماد جديد'),('renewal','تجديد اعتماد'),('corrective_evidence','رفع أدلة تصحيحية')], default='new_approval', max_length=50)),
                ('submitted_by', models.CharField(blank=True, max_length=200)),
                ('submitted_email', models.EmailField(blank=True, max_length=254)),
                ('status', models.CharField(choices=[('submitted','مقدم'),('under_review','قيد المراجعة'),('need_info','بحاجة لاستكمال'),('approved','مقبول'),('rejected','مرفوض')], default='submitted', max_length=30)),
                ('description', models.TextField(blank=True)),
                ('document', models.FileField(blank=True, null=True, upload_to='portal_documents/')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('facility', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='portal_requests', to='inspections.facility')),
            ],
        ),
        migrations.CreateModel(
            name='EnforcementCase',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('severity', models.CharField(choices=[('minor','بسيطة'),('major','متوسطة'),('critical','جسيمة')], default='major', max_length=20)),
                ('decision', models.CharField(choices=[('guidance','توجيه شفهي'),('notice','تنبيه كتابي'),('warning','إنذار كتابي'),('fine','غرامة'),('suspend_line','إيقاف خط إنتاج'),('temporary_closure','إغلاق مؤقت'),('withdraw_approval','سحب الاعتماد'),('refer_prosecution','إحالة للادعاء العام')], default='warning', max_length=40)),
                ('status', models.CharField(choices=[('open','مفتوحة'),('under_followup','قيد المتابعة'),('closed','مغلقة'),('escalated','مصعدة')], default='open', max_length=30)),
                ('legal_basis', models.CharField(blank=True, default='قانون سلامة الغذاء واللوائح ذات الصلة', max_length=255)),
                ('corrective_deadline', models.DateField(blank=True, null=True)),
                ('description', models.TextField(blank=True)),
                ('decision_text', models.TextField(blank=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('closed_at', models.DateTimeField(blank=True, null=True)),
                ('evaluation', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='enforcement_cases', to='inspections.evaluation')),
                ('facility', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='enforcement_cases', to='inspections.facility')),
                ('response', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='enforcement_cases', to='inspections.response')),
            ],
        ),
    ]
