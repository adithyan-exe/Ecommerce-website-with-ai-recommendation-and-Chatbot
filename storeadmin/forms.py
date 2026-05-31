from django import forms
from store.models import *
from django.contrib.auth.models import User



class RegisterForm(forms.ModelForm):

    password = forms.CharField(widget=forms.PasswordInput(attrs={'class':'form-control'}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'class':'form-control'}))

    class Meta:
        model = User
        fields = ['first_name','last_name','email']

        widgets = {
            'first_name': forms.TextInput(attrs={'class':'form-control'}),
            'last_name': forms.TextInput(attrs={'class':'form-control'}),
            'email': forms.EmailInput(attrs={'class':'form-control'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password != confirm_password:
            raise forms.ValidationError("Passwords do not match")
        

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['category_name', 'category_image']

        widgets = {
            'category_name': forms.TextInput(
                attrs={'class': 'form-control', 'placeholder': 'Enter category name'}
            ),
            'category_image': forms.ClearableFileInput(
                attrs={'class': 'form-control'}
            ),
        }



class ProductForm(forms.ModelForm):

    class Meta:
        model = Product
        fields = [
            'name',
            'price',
            'description',
            'image',
            'category',
            'stock'
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Product name'
            }),

            'price': forms.NumberInput(attrs={
                'class': 'form-control'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2
            }),

            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            }),

            'category': forms.Select(attrs={
                'class': 'form-select'
            }),

            'stock': forms.NumberInput(attrs={
                'class': 'form-control'
            }),
        }



class ShippingAddressForm(forms.ModelForm):

    class Meta:
        model = ShippingAddress
        fields = [
            "full_name",
            "phone",
            "address_line1",
            "address_line2",
            "city",
            "state",
            "pincode"
        ]
        widgets = {
    'full_name': forms.TextInput(attrs={'class': 'form-control'}),
    'phone': forms.TextInput(attrs={'class': 'form-control'}),
    'address_line1': forms.TextInput(attrs={'class': 'form-control'}),
    'address_line2': forms.TextInput(attrs={'class': 'form-control'}),
    'city': forms.TextInput(attrs={'class': 'form-control'}),
    'state': forms.TextInput(attrs={'class': 'form-control'}),
    'pincode': forms.TextInput(attrs={'class': 'form-control'}),
}