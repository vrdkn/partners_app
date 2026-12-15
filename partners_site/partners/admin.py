from django.contrib import admin
from .models import PartnerType, Partner, ProductType, MaterialType, Material, Product, Sale

@admin.register(PartnerType)
class PartnerTypeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')

@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'partner_type', 'rating', 'phone', 'email')
    list_filter = ('partner_type',)
    search_fields = ('name', 'director_fio')

@admin.register(ProductType)
class ProductTypeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'coefficient')

@admin.register(MaterialType)
class MaterialTypeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'defect_percent')

@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'material_type', 'stock_quantity')

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'product_type', 'length', 'width')

@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ('id', 'partner', 'product', 'quantity', 'sale_date')