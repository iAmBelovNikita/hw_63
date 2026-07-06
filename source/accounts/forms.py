from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.password_validation import validate_password

from .models import Profile


class BootstrapMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')


class LoginForm(BootstrapMixin, AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'Username or email'


class RegisterForm(BootstrapMixin, forms.ModelForm):
    email = forms.EmailField(label='Email', required=True)
    avatar = forms.ImageField(label='Avatar')
    password = forms.CharField(label='Password', strip=False, widget=forms.PasswordInput)
    password_confirm = forms.CharField(label='Repeat password', strip=False, widget=forms.PasswordInput)
    name = forms.CharField(label='Name', required=False)
    bio = forms.CharField(label='About', required=False, widget=forms.Textarea(attrs={'rows': 3}))
    phone = forms.CharField(label='Phone number', required=False)
    gender = forms.ChoiceField(
        label='Gender',
        required=False,
        choices=[('', '---------')] + Profile.GENDER_CHOICES,
    )

    field_order = [
        'username', 'email', 'avatar', 'password', 'password_confirm',
        'name', 'bio', 'phone', 'gender',
    ]

    def clean_password(self):
        password = self.cleaned_data.get('password')
        validate_password(password)
        return password

    def clean_password_confirm(self):
        password = self.cleaned_data.get('password')
        password_confirm = self.cleaned_data.get('password_confirm')
        if password and password_confirm and password != password_confirm:
            raise forms.ValidationError('Passwords do not match')
        return password_confirm

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
            Profile.objects.create(
                user=user,
                avatar=self.cleaned_data['avatar'],
                name=self.cleaned_data.get('name', ''),
                bio=self.cleaned_data.get('bio', ''),
                phone=self.cleaned_data.get('phone', ''),
                gender=self.cleaned_data.get('gender', ''),
            )
        return user

    class Meta:
        model = get_user_model()
        fields = ['username', 'email']


class ProfileEditForm(BootstrapMixin, forms.ModelForm):
    username = forms.CharField(label='Username', max_length=150)
    email = forms.EmailField(label='Email')

    field_order = ['username', 'email', 'avatar', 'name', 'bio', 'phone', 'gender']

    class Meta:
        model = Profile
        fields = ['avatar', 'name', 'bio', 'phone', 'gender']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['avatar'].required = False
        if self.instance and self.instance.pk:
            self.fields['username'].initial = self.instance.user.username
            self.fields['email'].initial = self.instance.user.email

    def clean_username(self):
        username = self.cleaned_data['username']
        qs = get_user_model().objects.filter(username__iexact=username)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.user_id)
        if qs.exists():
            raise forms.ValidationError('This username is already taken')
        return username

    def save(self, commit=True):
        profile = super().save(commit=False)
        user = profile.user
        user.username = self.cleaned_data['username']
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            profile.save()
        return profile