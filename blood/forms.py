from django import forms

from . import models


class BloodForm(forms.ModelForm):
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
    
    bloodgroup = forms.ChoiceField(choices=ITEM_CHOICES)
    
    class Meta:
        model=models.Stock
        fields=['bloodgroup','unit']

class RequestForm(forms.ModelForm):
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
        model=models.BloodRequest
        fields=['patient_name','patient_age','reason','bloodgroup','unit']
