import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'partners_site.settings')
django.setup()

from partners.models import PartnerType, Partner, ProductType, MaterialType, Material, Product, Sale
from datetime import date

# Очистка старых данных
Sale.objects.all().delete()
Product.objects.all().delete()
Material.objects.all().delete()
Partner.objects.all().delete()
ProductType.objects.all().delete()
MaterialType.objects.all().delete()
PartnerType.objects.all().delete()

# Типы партнёров
types_data = ['ООО', 'ЗАО', 'ПАО', 'ИП']
partner_types = []
for name in types_data:
    pt, _ = PartnerType.objects.get_or_create(name=name)
    partner_types.append(pt)
print(f"✅ Создано типов партнёров: {len(partner_types)}")

# Типы продукции
product_types_data = [
    ('Паркетная доска', 1.2),
    ('Ламинат', 1.0),
    ('Инженерная доска', 1.5),
    ('Пробковое покрытие', 0.8),
]
product_types = []
for name, coeff in product_types_data:
    pt, _ = ProductType.objects.get_or_create(name=name, coefficient=coeff)
    product_types.append(pt)
print(f"✅ Создано типов продукции: {len(product_types)}")

# Типы материалов
material_types_data = [
    ('Дерево', 5.0),
    ('Ламинированная плита', 3.0),
    ('Пробка', 2.5),
    ('Клей', 1.0),
]
material_types = []
for name, defect in material_types_data:
    mt, _ = MaterialType.objects.get_or_create(name=name, defect_percent=defect)
    material_types.append(mt)
print(f"✅ Создано типов материалов: {len(material_types)}")

# Партнёры
partners_data = [
    (partner_types[0], 'База Строитель', 'г. Москва, ул. Строителей, 15', '7712345678', 'Иванов Иван Иванович', '+7(495)123-45-67', 'info@bazastroitel.ru', 100),
    (partner_types[1], 'Паркет 29', 'г. Санкт-Петербург, Невский пр., 29', '7823456789', 'Петров Петр Петрович', '+7(812)234-56-78', 'contact@parket29.ru', 85),
    (partner_types[0], 'Стройсервис', 'г. Казань, ул. Баумана, 10', '1634567890', 'Сидоров Сидор Сидорович', '+7(843)345-67-89', 'office@stroyservice.ru', 60),
    (partner_types[0], 'Ремонт и отделка', 'г. Екатеринбург, ул. Ленина, 50', '6645678901', 'Козлов Алексей Николаевич', '+7(343)456-78-90', 'remont@otdelka.ru', 45),
    (partner_types[1], 'МонтажПро', 'г. Новосибирск, Красный пр., 100', '5456789012', 'Новиков Дмитрий Сергеевич', '+7(383)567-89-01', 'info@montazhpro.ru', 120),
]
partners = []
for p in partners_data:
    partner, _ = Partner.objects.get_or_create(
        name=p[1],
        defaults={
            'partner_type': p[0], 'legal_address': p[2], 'inn': p[3],
            'director_fio': p[4], 'phone': p[5], 'email': p[6], 'rating': p[7]
        }
    )
    partners.append(partner)
print(f"✅ Создано партнёров: {len(partners)}")

# Продукция
products_data = [
    (product_types[0], 'Паркетная доска Ясень темный 14 мм', 2200, 188),
    (product_types[1], 'Ламинат Дуб дымчато-белый 12 мм', 1380, 193),
    (product_types[1], 'Ламинат Дуб серый 8 мм', 1291, 192),
    (product_types[2], 'Инженерная доска Дуб Французская елка 12 мм', 2200, 188),
    (product_types[3], 'Пробковое напольное клеевое покрытие 4 мм', 915, 185),
]
products = []
for p in products_data:
    prod, _ = Product.objects.get_or_create(
        name=p[1],
        defaults={'product_type': p[0], 'length': p[2], 'width': p[3]}
    )
    products.append(prod)
print(f"✅ Создано продукции: {len(products)}")

# Материалы
materials_data = [
    (material_types[0], 'Доска ясеня', 'ЛесПром', 450, 500),
    (material_types[1], 'Ламинированная плита HDF', 'ПлитТорг', 320, 800),
    (material_types[2], 'Пробковый гранулят', 'ПробкаИмпорт', 180, 300),
    (material_types[3], 'Клей монтажный', 'ХимСнаб', 95, 150),
]
materials = []
for m in materials_data:
    mat, _ = Material.objects.get_or_create(
        name=m[1],
        defaults={'material_type': m[0], 'supplier': m[2], 'cost': m[3], 'stock_quantity': m[4]}
    )
    materials.append(mat)
print(f"✅ Создано материалов: {len(materials)}")

# История продаж (из задания)
sales_data = [
    (partners[0], products[0], 15500, '2023-03-23'),
    (partners[0], products[1], 12350, '2023-12-18'),
    (partners[0], products[2], 37400, '2024-06-07'),
    (partners[1], products[3], 35000, '2022-12-02'),
    (partners[1], products[4], 1250, '2023-05-17'),
    (partners[1], products[1], 1000, '2024-06-07'),
    (partners[1], products[0], 7550, '2024-07-01'),
    (partners[2], products[0], 7250, '2023-01-22'),
    (partners[2], products[3], 2500, '2024-07-05'),
    (partners[3], products[2], 59050, '2023-03-20'),
    (partners[3], products[1], 37200, '2024-03-12'),
    (partners[3], products[4], 4500, '2024-05-14'),
    (partners[4], products[1], 50000, '2023-09-19'),
    (partners[4], products[2], 670000, '2023-11-10'),
    (partners[4], products[0], 35000, '2024-04-15'),
    (partners[4], products[3], 25000, '2024-06-12'),
]
for s in sales_data:
    Sale.objects.get_or_create(
        partner=s[0], product=s[1], sale_date=date.fromisoformat(s[3]),
        defaults={'quantity': s[2]}
    )
print(f"✅ Создано записей продаж: {len(sales_data)}")

print("\n🎉 База данных успешно заполнена!")