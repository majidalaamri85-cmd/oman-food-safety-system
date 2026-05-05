# نظام مراقبة أنظمة التصنيع الغذائي V10 + V14

نسخة مطورة من V8 تضيف:

- بوابة المنشآت لتقديم طلب اعتماد / تجديد / رفع أدلة تصحيحية.
- صلاحيات المفتشين حسب المحافظة والولاية.
- محرك الإجراءات القانونية والرقابية Enforcement Engine.
- توليد قرارات PDF للإجراءات القانونية.
- توليد إجراءات قانونية تلقائياً من البنود غير المستوفية في تقرير التقييم.
- استمرار دعم استيراد مخرج 1 ومخرج 2 من Excel.
- Dashboard وواجهات RTL عربية.
- جاهزية Render عبر Procfile و requirements.txt.

## التشغيل المحلي

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py seed_v7
python manage.py runserver
```

## التجهيز للرفع إلى GitHub

- تمت إضافة `.gitignore` لتجاهل ملفات البيئة المحلية وقاعدة البيانات المحلية والملفات المولدة والرفع المحلي.
- انسخ `.env.example` إلى `.env` وعدل القيم محلياً قبل التشغيل.
- راجع `git status` قبل الرفع للتأكد من عدم إدراج ملفات من `media/` أو `data/uploads/` أو `.env`.

## أوامر مهمة

```bash
python manage.py import_plan_outputs
python manage.py createsuperuser
```

## الرفع على Render

- Build Command: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
- Start Command: `gunicorn food_factory_system.wsgi:application`

