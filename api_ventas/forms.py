"""
Formularios de la aplicación api_ventas.

Todos los formularios usados por las vistas CRUD (CreateView / UpdateView)
se definen aquí, separados de los modelos y de las vistas.
"""
from django import forms

from .models import Categoria, Producto


class CategoriaForm(forms.ModelForm):
    """Formulario para crear y modificar categorías."""

    class Meta:
        model = Categoria
        fields = ['nombre', 'descripcion']
        labels = {
            'nombre': 'Nombre de la categoría',
            'descripcion': 'Descripción',
        }
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Bebidas',
                'maxlength': 100,
                'autofocus': True,
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Describe brevemente la categoría (opcional)',
                'rows': 4,
            }),
        }

    def clean_nombre(self):
        nombre = self.cleaned_data['nombre'].strip()
        if len(nombre) < 3:
            raise forms.ValidationError('El nombre debe tener al menos 3 caracteres.')
        # Evitar categorías duplicadas (sin distinguir mayúsculas/minúsculas)
        duplicadas = Categoria.objects.filter(nombre__iexact=nombre)
        if self.instance.pk:
            duplicadas = duplicadas.exclude(pk=self.instance.pk)
        if duplicadas.exists():
            raise forms.ValidationError('Ya existe una categoría con ese nombre.')
        return nombre


class ProductoForm(forms.ModelForm):
    """Formulario para crear y modificar productos."""

    class Meta:
        model = Producto
        # fecha_creacion se asigna automáticamente (auto_now_add), por eso no se expone
        fields = ['nombre', 'descripcion', 'precio', 'categoria']
        labels = {
            'nombre': 'Nombre del producto',
            'descripcion': 'Descripción',
            'precio': 'Precio (CLP)',
            'categoria': 'Categoría',
        }
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Jugo de naranja 1L',
                'maxlength': 200,
                'autofocus': True,
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Detalle del producto',
                'rows': 4,
            }),
            'precio': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 1990',
                'min': 0,
                'step': '0.01',
            }),
            'categoria': forms.Select(attrs={
                'class': 'form-select',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['categoria'].queryset = Categoria.objects.order_by('nombre')
        self.fields['categoria'].empty_label = 'Seleccione una categoría'

    def clean_precio(self):
        precio = self.cleaned_data['precio']
        if precio is not None and precio < 0:
            raise forms.ValidationError('El precio no puede ser negativo.')
        return precio
