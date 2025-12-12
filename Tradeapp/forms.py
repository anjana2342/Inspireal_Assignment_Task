from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import UserProfile, Listing, Request


class SignUpForm(UserCreationForm):
    """Form for user signup with role selection"""
    email = forms.EmailField(required=True)
    ROLE_CHOICES = [
        ('buyer', 'Buyer'),
        ('supplier', 'Supplier'),
    ]
    role = forms.ChoiceField(choices=ROLE_CHOICES, required=True, widget=forms.RadioSelect)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2', 'role')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].widget.attrs.update({'class': 'form-control'})
        self.fields['username'].widget.attrs.update({'class': 'form-control'})
        self.fields['password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control'})
    
    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            # Create UserProfile with selected role
            UserProfile.objects.create(user=user, role=self.cleaned_data['role'])
        return user


class ListingForm(forms.ModelForm):
    """Form for creating and editing listings"""
    class Meta:
        model = Listing
        fields = ('category', 'name', 'description', 'quantity_available', 'unit', 
                  'location_country', 'pricing_mode', 'unit_price')
        widgets = {
            'category': forms.Select(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Product/Service Name'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Detailed description'}),
            'quantity_available': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'unit': forms.Select(attrs={'class': 'form-control'}),
            'location_country': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Country'}),
            'pricing_mode': forms.Select(attrs={'class': 'form-control'}),
            'unit_price': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'step': 0.01, 'placeholder': 'Price (required for fixed pricing)'}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        pricing_mode = cleaned_data.get('pricing_mode')
        unit_price = cleaned_data.get('unit_price')
        
        # Unit price is required for fixed pricing
        if pricing_mode == 'fixed' and not unit_price:
            raise forms.ValidationError(
                "Unit price is required for fixed pricing mode."
            )
        return cleaned_data


class PurchaseRequestForm(forms.ModelForm):
    """Form for fixed-price listing purchase requests"""
    class Meta:
        model = Request
        fields = ('requested_quantity',)
        widgets = {
            'requested_quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1,
                'placeholder': 'Quantity'
            }),
        }


class QuoteRequestForm(forms.ModelForm):
    """Form for RFQ-only listing quote requests"""
    class Meta:
        model = Request
        fields = ('requested_quantity', 'message')
        widgets = {
            'requested_quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1,
                'placeholder': 'Quantity'
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Any additional details? (optional)'
            }),
        }
