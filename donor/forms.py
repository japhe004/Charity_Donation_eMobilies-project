from django import forms
from django.contrib.auth.models import User
from . import models


class DonorUserForm(forms.ModelForm):
    class Meta:
        model=User
        fields=['first_name','last_name','username','password']
        widgets = {
        'password': forms.PasswordInput()
        }

class DonorForm(forms.ModelForm):
    ITEM_CHOICES = [
        ('Books', 'Books'),
        ('Food', 'Food'),
        ('Fee Support', 'Fee Support'),
        ('Ladies Requirements', 'Ladies Requirements'),
        ('Ladies Clothing', 'Ladies Clothing'),
        ('Gents Clothing', 'Gents Clothing'),
        ('Counselling', 'Counselling'),
        ('Others', 'Others'),
    ]
    
    bloodgroup = forms.ChoiceField(
        choices=ITEM_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    class Meta:
        model=models.Donor
        fields=['bloodgroup','address','mobile','profile_pic']
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields['bloodgroup'].initial = self.instance.bloodgroup

class DonationForm(forms.ModelForm):
    ITEM_CHOICES = [
        ('Books', 'Books'),
        ('Food', 'Food'),
        ('Fee Support', 'Fee Support'),
        ('Ladies Requirements', 'Ladies Requirements'),
        ('Ladies Clothing', 'Ladies Clothing'),
        ('Gents Clothing', 'Gents Clothing'),
        ('Counselling', 'Counselling'),
        ('Others', 'Others'),
    ]
    
    bloodgroup = forms.ChoiceField(
        choices=ITEM_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    class Meta:
        model=models.BloodDonate
        fields=['age','bloodgroup','disease','unit']
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields['bloodgroup'].initial = self.instance.bloodgroup
