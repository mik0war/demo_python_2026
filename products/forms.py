from django import forms
from .models import Product

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['articul', 'name', 'measures', 'price', 'supplier',
                  'producer', 'category', 'discount', 'quantity',
                  'description', 'photo']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'price': forms.NumberInput(attrs={'step': '0.01'}),
        }