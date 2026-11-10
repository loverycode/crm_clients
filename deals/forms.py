from django import forms
from clients.models import Client, Manager
from .models import Deal


class DealFilterForm(forms.Form):
    """Форма фильтрации сделок."""

    stage = forms.ChoiceField(
        required=False,
        label="Стадия",
        choices=[],
    )
    client = forms.ModelChoiceField(
        queryset=Client.objects.order_by('name'),
        required=False,
        label="Клиент",
        empty_label="Все клиенты",
    )
    manager = forms.ModelChoiceField(
        queryset=Manager.objects.order_by('name'),
        required=False,
        label="Менеджер",
        empty_label="Все менеджеры",
    )
    sort = forms.ChoiceField(
        required=False,
        label="Сортировка",
        choices=[
            ('id', 'По ID'),
            ('-amount', 'По сумме (убыв)'),
            ('amount', 'По сумме (возр)'),
        ],
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['stage'].choices = [
            ('', 'Все стадии')] + list(Deal.Stage.choices)


class DealForm(forms.ModelForm):
    """Форма создания и редактирования сделки."""

    class Meta:
        model = Deal
        fields = ['title', 'client', 'manager', 'contact', 'amount', 'stage']
        labels = {
            'title': 'Тема сделки',
            'client': 'Клиент',
            'manager': 'Менеджер',
            'contact': 'Контакт',
            'amount': 'Сумма',
            'stage': 'Стадия',
        }
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'stage': forms.Select(attrs={'class': 'form-select'}),
        }
