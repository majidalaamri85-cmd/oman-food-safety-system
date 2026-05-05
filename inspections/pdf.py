from pathlib import Path
from django.conf import settings
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from bidi.algorithm import get_display
import arabic_reshaper

def ar(txt):
    return get_display(arabic_reshaper.reshape(str(txt or '')))

def build_evaluation_pdf(ev):
    out=Path(settings.MEDIA_ROOT)/f'evaluation_{ev.pk}.pdf'; out.parent.mkdir(exist_ok=True)
    font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    pdfmetrics.registerFont(TTFont('Arabic',font))
    doc=SimpleDocTemplate(str(out),pagesize=A4,rightMargin=30,leftMargin=30,topMargin=30,bottomMargin=30)
    styles=getSampleStyleSheet(); st=ParagraphStyle('ar',fontName='Arabic',fontSize=10,leading=14,alignment=2); title=ParagraphStyle('title',fontName='Arabic',fontSize=16,leading=22,alignment=1)
    story=[Paragraph(ar('تقرير تقييم منشأة غذائية'),title),Spacer(1,12)]
    story.append(Paragraph(ar(f'المنشأة: {ev.facility.name} | تاريخ الزيارة: {ev.visit_date} | النتيجة: {ev.score}% | التصنيف: {ev.get_classification_display()}'),st)); story.append(Spacer(1,10))
    rows=[[ar('الإجراء التصحيحي'),ar('الملاحظات'),ar('البند')]]
    for r in ev.responses.select_related('criterion').filter(is_ok=False):
        rows.append([Paragraph(ar(r.corrective_action),st),Paragraph(ar(r.note),st),Paragraph(ar(f'{r.criterion.code}- {r.criterion.text}'),st)])
    if len(rows)==1: rows.append([ar('لا توجد'),ar('لا توجد'),ar('جميع البنود مستوفية')])
    tbl=Table(rows,colWidths=[170,120,230],repeatRows=1)
    tbl.setStyle(TableStyle([('FONT',(0,0),(-1,-1),'Arabic'),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#0f6b4b')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('GRID',(0,0),(-1,-1),0.4,colors.grey),('VALIGN',(0,0),(-1,-1),'TOP')]))
    story.append(tbl); doc.build(story); return out

def build_enforcement_pdf(case):
    out=Path(settings.MEDIA_ROOT)/f'enforcement_case_{case.pk}.pdf'; out.parent.mkdir(exist_ok=True)
    font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    pdfmetrics.registerFont(TTFont('Arabic',font))
    doc=SimpleDocTemplate(str(out),pagesize=A4,rightMargin=35,leftMargin=35,topMargin=35,bottomMargin=35)
    st=ParagraphStyle('ar2',fontName='Arabic',fontSize=11,leading=17,alignment=2)
    title=ParagraphStyle('title2',fontName='Arabic',fontSize=17,leading=24,alignment=1)
    story=[Paragraph(ar('قرار / إجراء رقابي'),title),Spacer(1,14)]
    lines = [
        f'المنشأة: {case.facility.name}',
        f'نوع المخالفة: {case.get_severity_display()}',
        f'الإجراء: {case.get_decision_display()}',
        f'الحالة: {case.get_status_display()}',
        f'الأساس القانوني: {case.legal_basis}',
        f'المهلة التصحيحية: {case.corrective_deadline}',
        f'الوصف: {case.description}',
        f'نص القرار: {case.decision_text}',
    ]
    for line in lines:
        story.append(Paragraph(ar(line), st)); story.append(Spacer(1,7))
    doc.build(story); return out
