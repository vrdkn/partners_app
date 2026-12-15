from django import forms
from .models import Partner, PartnerType
import re

class PartnerForm(forms.ModelForm):
    class Meta:
        model = Partner
        fields = ['partner_type', 'name', 'legal_address', 'inn', 'director_fio', 'phone', 'email', 'rating']
        widgets = {
            'partner_type': forms.Select(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Наименование'}),
            'legal_address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Юридический адрес'}),
            'inn': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ИНН'}),
            'director_fio': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ФИО директора'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+7(XXX)XXX-XX-XX'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@example.com'}),
            'rating': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
        }

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '')
        if phone and not re.match(r'^[\d\+\-\(\)\s]+$', phone):
            raise forms.ValidationError("Телефон может содержать только цифры, +, -, (, )")
        return phone

    def clean_email(self):
        email = self.cleaned_data.get('email', '')
        if email and ('@' not in email or '.' not in email.split('@')[-1]):
            raise forms.ValidationError("Некорректный email: проверьте наличие @ и домена")
        return email

    def clean_rating(self):
        rating = self.cleaned_data.get('rating', 0)
        if rating < 0:
            raise forms.ValidationError("Рейтинг не может быть отрицательным")
        return rating

class SearchForm(forms.Form):
    search = forms.CharField(required=False, widget=forms.TextInput(attrs={
        'class': 'form-control', 'placeholder': 'Поиск по наименованию или ФИО'
    }))
    partner_type = forms.ChoiceField(required=False, choices=[], widget=forms.Select(attrs={
        'class': 'form-control'
    }))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        types = PartnerType.objects.all().values_list('id', 'name')
        self.fields['partner_type'].choices = [('', 'Все типы')] + list(types)

class MaterialCalcForm(forms.Form):
    product_type_id = forms.IntegerField(label='ID типа продукции', widget=forms.NumberInput(attrs={'class': 'form-control'}))
    material_type_id = forms.IntegerField(label='ID типа материала', widget=forms.NumberInput(attrs={'class': 'form-control'})) # Изменено по заданию
    quantity = forms.IntegerField(label='Количество продукции', widget=forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}))
    param1 = forms.FloatField(label='Параметр 1 (например, длина)', widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}))
    param2 = forms.FloatField(label='Параметр 2 (например, ширина)', widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}))