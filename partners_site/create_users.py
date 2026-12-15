import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'partners_site.settings')
django.setup()

from django.contrib.auth.models import User

# Создаём менеджера
if not User.objects.filter(username='manager').exists():
    User.objects.create_user(username='manager', password='manager123')
    print("✅ Пользователь 'manager' создан (пароль: manager123)")
else:
    print("⚠️ Пользователь 'manager' уже существует")

# Проверяем admin
if User.objects.filter(username='admin').exists():
    admin = User.objects.get(username='admin')
    admin.is_staff = True
    admin.is_superuser = True
    admin.save()
    print("✅ Пользователь 'admin' подтверждён как суперпользователь")

# Выводим всех пользователей
print("\n👥 Список пользователей:")
for u in User.objects.all():
    print(f"  - {u.username} (суперпользователь: {u.is_superuser})")
    