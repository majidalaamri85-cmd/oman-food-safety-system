from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone

class Migration(migrations.Migration):
    dependencies = [('inspections', '0001_initial')]
    operations = [
        migrations.AddField('facility', 'contact_title', models.CharField(blank=True, max_length=200)),
        migrations.AddField('facility', 'quality_manager_phone', models.CharField(blank=True, max_length=50)),
        migrations.AddField('facility', 'daily_production_actual', models.CharField(blank=True, max_length=200)),
        migrations.AddField('facility', 'daily_production_allowed', models.CharField(blank=True, max_length=200)),
        migrations.AddField('facility', 'final_store_area', models.CharField(blank=True, max_length=200)),
        migrations.AddField('facility', 'approval_status', models.CharField(choices=[('new','جديد'),('approved','معتمد'),('conditional','اعتماد مشروط'),('suspended','معلق'),('withdrawn','مسحوب')], default='new', max_length=30)),
        migrations.AddField('facility', 'source_file', models.CharField(blank=True, max_length=255)),
        migrations.AddField('facility', 'updated_at', models.DateTimeField(auto_now=True)),
        migrations.AddField('labsample', 'sample_date', models.DateField(default=django.utils.timezone.now)),
        migrations.CreateModel(
            name='RiskAssessment',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('assessment_date', models.DateField(default=django.utils.timezone.now)),
                ('product_risk', models.FloatField(default=1, help_text='نوع المنتج الغذائي: 1/5/10')),
                ('compliance_history', models.FloatField(default=1, help_text='سجل الامتثال: 1/5/10')),
                ('fsms_haccp', models.FloatField(default=1, help_text='تطبيق HACCP/ISO: 1/5/10')),
                ('production_volume', models.FloatField(default=1, help_text='حجم الإنتاج والفئة المستهدفة: 1/5/10')),
                ('other_indicators', models.FloatField(default=1, help_text='شكاوى/عينات/تتبع: 1/5/10')),
                ('total_score', models.FloatField(default=0)),
                ('risk_classification', models.CharField(choices=[('high','عالي الخطورة'),('medium','متوسط الخطورة'),('low','منخفض الخطورة')], default='low', max_length=20)),
                ('source_file', models.CharField(blank=True, max_length=255)),
                ('notes', models.TextField(blank=True)),
                ('facility', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='risk_assessments', to='inspections.facility')),
            ],
        ),
        migrations.CreateModel(
            name='VisitPlan',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('planned_date', models.DateField()),
                ('visit_type', models.CharField(choices=[('routine','دورية'),('complaint','شكوى/بلاغ'),('followup','متابعة'),('approval','اعتماد')], default='routine', max_length=50)),
                ('status', models.CharField(choices=[('planned','مخططة'),('done','منفذة'),('delayed','متأخرة'),('cancelled','ملغاة')], default='planned', max_length=20)),
                ('notes', models.TextField(blank=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('facility', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='visit_plans', to='inspections.facility')),
                ('risk_assessment', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='inspections.riskassessment')),
            ],
        ),
    ]
