
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = [
            'avatar',
            'bio',
            'github_url',
            'website',
            'location',
        ]

        widgets = {
            'bio': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'O‘zingiz haqingizda yozing...'
            }),
            'github_url': forms.URLInput(attrs={
                'placeholder': 'https://github.com/username'
            }),
            'website': forms.URLInput(attrs={
                'placeholder': 'https://example.com'
            }),
            'location': forms.TextInput(attrs={
                'placeholder': 'Masalan: Toshkent, Uzbekistan'
            }),
        }
