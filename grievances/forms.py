from django import forms
from django.contrib.auth.models import User
from .models import UserProfile, Grievance, Department, GrievanceHistory

class CitizenRegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'placeholder': 'Enter your password',
        'class': 'form-input'
    }))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={
        'placeholder': 'Confirm your password',
        'class': 'form-input'
    }))
    phone_number = forms.CharField(max_length=15, required=True, widget=forms.TextInput(attrs={
        'placeholder': 'Enter mobile number',
        'class': 'form-input'
    }))
    address = forms.CharField(required=True, widget=forms.Textarea(attrs={
        'placeholder': 'Enter your address',
        'rows': 3,
        'class': 'form-input'
    }))

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'Enter username', 'class': 'form-input'}),
            'first_name': forms.TextInput(attrs={'placeholder': 'Enter first name', 'class': 'form-input'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'Enter last name', 'class': 'form-input'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Enter email address', 'class': 'form-input'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned_data

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("A user with this email already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
            # Create UserProfile
            UserProfile.objects.create(
                user=user,
                role='CITIZEN',
                phone_number=self.cleaned_data['phone_number'],
                address=self.cleaned_data['address']
            )
        return user

class GrievanceForm(forms.ModelForm):
    CATEGORY_CHOICES = (
        ('', 'Select a Category'),
        ('Road Infrastructure', 'Road Infrastructure (Potholes, broken street lights)'),
        ('Water & Sanitation', 'Water & Sanitation (Leakage, contaminated water)'),
        ('Electricity & Power', 'Electricity & Power (Frequent outages, high voltage)'),
        ('Public Health & Waste', 'Public Health & Waste (Uncollected garbage, sewage blockage)'),
        ('Telecom & Internet', 'Telecom & Internet (No network, broadband issues)'),
        ('Administrative/Other', 'Administrative or General Complaint'),
    )

    category = forms.ChoiceField(choices=CATEGORY_CHOICES, widget=forms.Select(attrs={
        'class': 'form-input select-field'
    }))

    class Meta:
        model = Grievance
        fields = ['department', 'category', 'title', 'description', 'attachment']
        widgets = {
            'department': forms.Select(attrs={'class': 'form-input select-field'}),
            'title': forms.TextInput(attrs={'placeholder': 'Enter a concise title', 'class': 'form-input'}),
            'description': forms.Textarea(attrs={'placeholder': 'Describe your grievance in detail...', 'rows': 5, 'class': 'form-input'}),
            'attachment': forms.ClearableFileInput(attrs={'class': 'file-input'}),
        }

class OfficerActionForm(forms.ModelForm):
    remarks = forms.CharField(widget=forms.Textarea(attrs={
        'placeholder': 'Add resolution remarks or progress notes...',
        'rows': 4,
        'class': 'form-input'
    }), required=True)

    class Meta:
        model = Grievance
        fields = ['status', 'priority']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-input select-field'}),
            'priority': forms.Select(attrs={'class': 'form-input select-field'}),
        }
