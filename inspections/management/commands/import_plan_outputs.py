from django.core.management.base import BaseCommand
from inspections.importers import import_facilities_excel, import_risk_excel

class Command(BaseCommand):
    help = 'استيراد مخرجات الخطة E: مخرج 1 بيانات المصانع ومخرج 2 تحليل المخاطر'
    def add_arguments(self, parser):
        parser.add_argument('--facilities', help='مسار ملف مخرج 1 Excel')
        parser.add_argument('--risk', help='مسار ملف مخرج 2 Excel')
        parser.add_argument('--no-plans', action='store_true', help='عدم توليد خطة زيارات تلقائية')
    def handle(self, *args, **opts):
        if opts.get('facilities'):
            res = import_facilities_excel(opts['facilities'])
            self.stdout.write(self.style.SUCCESS(f"مخرج 1: {res}"))
        if opts.get('risk'):
            res = import_risk_excel(opts['risk'], create_visit_plans=not opts.get('no_plans'))
            self.stdout.write(self.style.SUCCESS(f"مخرج 2: {res}"))
        if not opts.get('facilities') and not opts.get('risk'):
            self.stdout.write(self.style.WARNING('حدد --facilities أو --risk'))
