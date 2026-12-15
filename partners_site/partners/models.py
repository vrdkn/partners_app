from django.db import models

class PartnerType(models.Model):
    name = models.CharField(max_length=50, verbose_name="Тип партнёра")

    class Meta:
        verbose_name_plural = "Типы партнёров"

    def __str__(self):
        return self.name

class Partner(models.Model):
    partner_type = models.ForeignKey(PartnerType, on_delete=models.SET_NULL, null=True, verbose_name="Тип")
    name = models.CharField(max_length=200, verbose_name="Наименование")
    legal_address = models.CharField(max_length=300, blank=True, verbose_name="Юридический адрес")
    inn = models.CharField(max_length=12, blank=True, verbose_name="ИНН")
    director_fio = models.CharField(max_length=200, blank=True, verbose_name="ФИО директора")
    phone = models.CharField(max_length=20, blank=True, verbose_name="Телефон")
    email = models.EmailField(blank=True, verbose_name="Email")
    rating = models.IntegerField(default=0, verbose_name="Рейтинг")

    def __str__(self):
        return self.name

class ProductType(models.Model):
    name = models.CharField(max_length=100, verbose_name="Тип продукции")
    coefficient = models.FloatField(verbose_name="Коэффициент")

    def __str__(self):
        return self.name

class MaterialType(models.Model):
    name = models.CharField(max_length=100, verbose_name="Тип материала")
    defect_percent = models.FloatField(verbose_name="Процент брака")

    def __str__(self):
        return self.name

class Material(models.Model):
    material_type = models.ForeignKey(MaterialType, on_delete=models.SET_NULL, null=True, verbose_name="Тип материала")
    name = models.CharField(max_length=200, verbose_name="Наименование")
    supplier = models.CharField(max_length=200, blank=True, verbose_name="Поставщик")
    cost = models.FloatField(default=0, verbose_name="Стоимость")
    stock_quantity = models.IntegerField(default=0, verbose_name="Количество на складе")

    def __str__(self):
        return self.name

class Product(models.Model):
    product_type = models.ForeignKey(ProductType, on_delete=models.SET_NULL, null=True, verbose_name="Тип продукции")
    name = models.CharField(max_length=200, verbose_name="Наименование")
    length = models.FloatField(default=0, verbose_name="Длина")
    width = models.FloatField(default=0, verbose_name="Ширина")

    def __str__(self):
        return self.name

class Sale(models.Model):
    partner = models.ForeignKey(Partner, on_delete=models.CASCADE, verbose_name="Партнёр")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="Продукция")
    quantity = models.IntegerField(verbose_name="Количество")
    sale_date = models.DateField(verbose_name="Дата продажи")

    def __str__(self):
        return f"{self.partner.name} - {self.product.name}"

class AppLog(models.Model):
    """Таблица логов входов в админку"""
    user_id = models.IntegerField(null=True, blank=True)
    login = models.CharField(max_length=150)
    action = models.CharField(max_length=100, default='Вход в систему')
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.login} - {self.timestamp}"

    class Meta:
        ordering = ['-timestamp']