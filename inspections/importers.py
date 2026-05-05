import re
from pathlib import Path
from openpyxl import load_workbook
from django.utils import timezone
from .models import Facility, Governorate, Wilayat, RiskAssessment, VisitPlan

GOVERNORATES = ['مسقط','ظفار','مسندم','البريمي','الداخلية','شمال الباطنة','جنوب الباطنة','شمال الشرقية','جنوب الشرقية','الظاهرة','الوسطى']

def norm(value):
    if value is None:
        return ''
    return re.sub(r'\s+', ' ', str(value).strip())

def find_col(headers, keys):
    keys = [k.lower() for k in keys]
    for idx, h in enumerate(headers):
        hh = norm(h).lower()
        if any(k in hh for k in keys):
            return idx
    return None

def sheet_rows(path):
    wb = load_workbook(path, data_only=True, read_only=True)
    ws = wb.active
    rows = [[norm(c) for c in row] for row in ws.iter_rows(values_only=True)]
    header_i = 0
    best_hits = -1
    for i, row in enumerate(rows[:30]):
        text = ' '.join(row)
        hits = sum(1 for k in ['المنشأة','المصنع','المحافظة','الولاية','النشاط','السجل','مخاطر','خطورة'] if k in text)
        if hits > best_hits:
            best_hits, header_i = hits, i
    headers = rows[header_i]
    for row in rows[header_i+1:]:
        if any(row):
            yield headers, row

def get_or_none(row, idx):
    return row[idx] if idx is not None and idx < len(row) else ''

def get_gov_wil(gov_name, wil_name):
    gov = None
    wil = None
    if gov_name:
        gov, _ = Governorate.objects.get_or_create(name=gov_name)
    if gov and wil_name:
        wil, _ = Wilayat.objects.get_or_create(governorate=gov, name=wil_name)
    return gov, wil

def import_facilities_excel(path):
    created = updated = skipped = 0
    source = Path(path).name
    for headers, row in sheet_rows(path):
        cols = {
            'name': find_col(headers, ['الاسم التجاري','اسم المنشأة','اسم المصنع','المصنع','المنشأة','name']),
            'activity': find_col(headers, ['نوع النشاط','النشاط','activity']),
            'license_no': find_col(headers, ['رخصة','الترخيص','license']),
            'cr_no': find_col(headers, ['السجل التجاري','cr','commercial']),
            'gov': find_col(headers, ['المحافظة','governorate']),
            'wilayat': find_col(headers, ['الولاية','wilayat']),
            'phone': find_col(headers, ['رقم التواصل','الهاتف','phone','mobile']),
            'email': find_col(headers, ['البريد','email']),
            'products': find_col(headers, ['المنتجات','أنواع المنتجات','products']),
            'distribution': find_col(headers, ['التوزيع','محلي','تصدير']),
            'water_source': find_col(headers, ['مصدر الماء','مصدر المياه']),
        }
        name = get_or_none(row, cols['name'])
        if not name or len(name) < 2:
            skipped += 1
            continue
        gov, wil = get_gov_wil(get_or_none(row, cols['gov']), get_or_none(row, cols['wilayat']))
        defaults = {
            'activity': get_or_none(row, cols['activity']),
            'license_no': get_or_none(row, cols['license_no']),
            'cr_no': get_or_none(row, cols['cr_no']),
            'governorate': gov,
            'wilayat': wil,
            'phone': get_or_none(row, cols['phone']),
            'email': get_or_none(row, cols['email']),
            'products': get_or_none(row, cols['products']),
            'distribution': get_or_none(row, cols['distribution']),
            'water_source': get_or_none(row, cols['water_source']),
            'source_file': source,
        }
        lookup = {'cr_no': defaults['cr_no']} if defaults['cr_no'] else {'name': name}
        obj, is_created = Facility.objects.update_or_create(defaults={'name': name, **defaults}, **lookup)
        created += int(is_created); updated += int(not is_created)
    return {'created': created, 'updated': updated, 'skipped': skipped}

def to_score(value, default=1):
    txt = norm(value)
    if not txt: return default
    try: return float(txt)
    except Exception: pass
    if any(k in txt for k in ['عالي','سيء','غير فعال','لا يوجد','كبير','متعددة','متكرر']): return 10
    if any(k in txt for k in ['متوسط','جزئي','متقطعة']): return 5
    if any(k in txt for k in ['منخفض','جيد','فعال','معتمد','صغير','لا توجد']): return 1
    return default

def import_risk_excel(path, create_visit_plans=True):
    created = updated = skipped = plans = 0
    source = Path(path).name
    for headers, row in sheet_rows(path):
        cols = {
            'name': find_col(headers, ['الاسم التجاري','اسم المنشأة','اسم المصنع','المصنع','المنشأة','name']),
            'cr_no': find_col(headers, ['السجل التجاري','cr']),
            'product': find_col(headers, ['نوع المنتج','المنتج الغذائي','product']),
            'compliance': find_col(headers, ['سجل الامتثال','الامتثال','compliance']),
            'fsms': find_col(headers, ['haccp','هاسب','iso','نظام الإدارة','إدارة سلامة']),
            'volume': find_col(headers, ['حجم الإنتاج','الفئة المستهدفة','production']),
            'other': find_col(headers, ['عوامل أخرى','الشكاوى','العينات','التتبع','other']),
        }
        name = get_or_none(row, cols['name'])
        cr_no = get_or_none(row, cols['cr_no'])
        if not name and not cr_no:
            skipped += 1
            continue
        fac = Facility.objects.filter(cr_no=cr_no).first() if cr_no else None
        if not fac:
            fac, _ = Facility.objects.get_or_create(name=name or cr_no, defaults={'cr_no': cr_no, 'source_file': source})
        ra, is_created = RiskAssessment.objects.update_or_create(
            facility=fac,
            assessment_date=timezone.now().date(),
            defaults={
                'product_risk': to_score(get_or_none(row, cols['product'])),
                'compliance_history': to_score(get_or_none(row, cols['compliance'])),
                'fsms_haccp': to_score(get_or_none(row, cols['fsms'])),
                'production_volume': to_score(get_or_none(row, cols['volume'])),
                'other_indicators': to_score(get_or_none(row, cols['other'])),
                'source_file': source,
            }
        )
        created += int(is_created); updated += int(not is_created)
        if create_visit_plans:
            planned_date = VisitPlan.suggested_next_date(ra.risk_classification)
            _, plan_created = VisitPlan.objects.get_or_create(facility=fac, risk_assessment=ra, visit_type='routine', defaults={'planned_date': planned_date})
            plans += int(plan_created)
    return {'created': created, 'updated': updated, 'skipped': skipped, 'plans_created': plans}
