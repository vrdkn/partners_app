import math
import csv
from datetime import datetime
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from .models import Partner, PartnerType, ProductType, MaterialType, Material, Sale, AppLog
from .forms import PartnerForm, SearchForm, MaterialCalcForm
from .decorators import admin_required

def log_user_action(user, action):
    try:
        AppLog.objects.create(
            user_id=user.id if user.is_authenticated else None,
            login=user.username if user.is_authenticated else 'anonymous',
            action=action
        )
    except Exception:
        pass

def calculate_material(product_type_id, material_type_id, quantity, param1, param2):
    """
    Критерий 15: Метод расчёта материала.
    Возвращает целое число или -1 при ошибке/несуществующих типах.
    """
    try:
        product_type = ProductType.objects.get(id=product_type_id)
        material_type = MaterialType.objects.get(id=material_type_id)
    except (ProductType.DoesNotExist, MaterialType.DoesNotExist):
        return -1

    try:
        if quantity <= 0 or param1 <= 0 or param2 <= 0:
            return -1
            
        # Расчёт по заданию: произведение параметров * коэффициент * количество
        material_per_unit = param1 * param2 * product_type.coefficient
        total_material = material_per_unit * quantity
        
        # Учёт брака
        defect = material_type.defect_percent / 100
        total_with_defect = total_material * (1 + defect)
        
        return int(math.ceil(total_with_defect))
    except Exception:
        return -1

def calculate_discount(total_quantity):
    """Критерий 11: Расчёт индивидуальной скидки"""
    if total_quantity > 300000:
        return 15
    elif total_quantity >= 50000:
        return 10
    elif total_quantity >= 10000:
        return 5
    return 0

def partner_list(request):
    search_form = SearchForm(request.GET or None)
    partners = Partner.objects.select_related('partner_type').all()
    search, type_id = '', ''

    if search_form.is_valid():
        search = search_form.cleaned_data.get('search', '').strip()
        type_id = search_form.cleaned_data.get('partner_type')
        if search:
            partners = partners.filter(Q(name__icontains=search) | Q(director_fio__icontains=search))
        if type_id:
            partners = partners.filter(partner_type_id=type_id)

    if not partners.exists() and (search or type_id):
        messages.info(request, "Партнёры по заданным критериям не найдены")

    return render(request, 'partners/partner_list.html', {'partners': partners, 'search_form': search_form})

@login_required
@admin_required
def partner_add(request):
    if request.method == 'POST':
        form = PartnerForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Партнёр успешно добавлен")
            log_user_action(request.user, f"Добавлен партнёр: {form.instance.name}")
            return redirect('partner_list')
    else:
        form = PartnerForm()
    return render(request, 'partners/partner_form.html', {'form': form, 'title': 'Добавление партнёра'})

@login_required
@admin_required
def partner_edit(request, pk):
    partner = get_object_or_404(Partner, pk=pk)
    if request.method == 'POST':
        form = PartnerForm(request.POST, instance=partner)
        if form.is_valid():
            form.save()
            messages.success(request, "Данные партнёра обновлены")
            log_user_action(request.user, f"Отредактирован партнёр: {partner.name}")
            return redirect('partner_list')
    else:
        form = PartnerForm(instance=partner)
    return render(request, 'partners/partner_form.html', {'form': form, 'title': 'Редактирование партнёра'})

@login_required
@admin_required
def partner_delete(request, pk):
    partner = get_object_or_404(Partner, pk=pk)
    if request.method == 'POST':
        name = partner.name
        partner.delete()
        messages.success(request, "Партнёр удалён")
        log_user_action(request.user, f"Удалён партнёр: {name}")
        return redirect('partner_list')
    return render(request, 'partners/partner_confirm_delete.html', {'partner': partner})

@login_required
def export_csv(request):
    log_user_action(request.user, "Экспорт данных в CSV")
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="partners.csv"'
    writer = csv.writer(response)
    writer.writerow(['ID', 'Наименование', 'Тип', 'Адрес', 'Телефон', 'Email', 'Рейтинг'])
    for p in Partner.objects.select_related('partner_type').all():
        writer.writerow([p.id, p.name, p.partner_type, p.legal_address, p.phone, p.email, p.rating])
    return response

@login_required
def material_calc(request):
    result = None
    error = None
    if request.method == 'POST':
        form = MaterialCalcForm(request.POST)
        if form.is_valid():
            pt_id = form.cleaned_data['product_type_id']
            mt_id = form.cleaned_data['material_type_id']
            qty = form.cleaned_data['quantity']
            p1 = form.cleaned_data['param1']
            p2 = form.cleaned_data['param2']
            
            total = calculate_material(pt_id, mt_id, qty, p1, p2)
            
            if total == -1:
                error = "Ошибка расчёта: проверьте корректность ID типов и параметров (они должны быть положительными)."
            else:
                result = {'total': total, 'quantity': qty}
    else:
        form = MaterialCalcForm()
    return render(request, 'partners/material_calc.html', {'form': form, 'result': result, 'error': error})

@login_required
@admin_required
def activity_log(request):
    logs = AppLog.objects.all().order_by('-timestamp')
    return render(request, 'partners/activity_log.html', {'logs': logs})

@login_required
def partner_history(request, pk):
    """Критерий 14: История реализации + Критерий 11: Расчёт скидки"""
    partner = get_object_or_404(Partner, pk=pk)
    sales = Sale.objects.filter(partner=partner).select_related('product', 'product__product_type').order_by('-sale_date')
    
    total_quantity = sum(s.quantity for s in sales)
    discount = calculate_discount(total_quantity)
    
    log_user_action(request.user, f"Просмотр истории: {partner.name}")
    
    return render(request, 'partners/partner_history.html', {
        'partner': partner,
        'sales': sales,
        'total_quantity': total_quantity,
        'discount': discount,
    })