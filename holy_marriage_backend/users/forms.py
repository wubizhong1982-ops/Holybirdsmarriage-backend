from allauth.account.forms import SignupForm, LoginForm
from allauth.socialaccount.forms import SignupForm as SocialSignupForm
from django.contrib.auth import forms as admin_forms
from django import forms
from django.forms import EmailField
from django.utils.translation import gettext_lazy as _

from .models import User


class UserAdminChangeForm(admin_forms.UserChangeForm):
    class Meta(admin_forms.UserChangeForm.Meta):  # type: ignore[name-defined]
        model = User
        field_classes = {"email": EmailField}


class UserAdminCreationForm(admin_forms.UserCreationForm):
    """
    Form for User Creation in the Admin Area.
    To change user signup, see UserSignupForm and UserSocialSignupForm.
    """

    class Meta(admin_forms.UserCreationForm.Meta):  # type: ignore[name-defined]
        model = User
        fields = ("email",)
        field_classes = {"email": EmailField}
        error_messages = {
            "email": {"unique": _("This email has already been taken.")},
        }


class UserSignupForm(SignupForm):
    """
    Form that will be rendered on a user sign up section/screen.
    Default fields will be added automatically.
    Check UserSocialSignupForm for accounts created from social.
    """


class UserSocialSignupForm(SocialSignupForm):
    """
    Renders the form when user has signed up using social accounts.
    Default fields will be added automatically.
    See UserSignupForm otherwise.
    """


class CustomLoginForm(LoginForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 自定义字段样式
        self.fields['login'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': _('Enter your email'),
            'autocomplete': 'email'
        })
        self.fields['password'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': _('Enter your password'),
            'autocomplete': 'current-password'
        })
        if 'remember' in self.fields:
            self.fields['remember'].widget.attrs.update({
                'class': 'form-check-input'
            })
    
    def login(self, request, redirect_url=None):
        """
        Override login method to check admin approval before proceeding.
        """
        from .models import User
        from django.contrib import messages
        from django.http import HttpResponseRedirect
        from django.urls import reverse

        redirect_url=reverse('home')
        
        # Get the user from the form data
        email = self.cleaned_data.get('login')
        password = self.cleaned_data.get('password')
        
        if email and password:
            try:
                user = User.objects.get(email=email)
                print(f"User found: {user.email}, is_admin_approved: {user.is_admin_approved}")
                if user.check_password(password) and not user.is_admin_approved:
                    # User exists, password is correct, but not admin approved
                    messages.error(request, 'admin_approval_required')
                    # Redirect back to login page to show the error
                    return HttpResponseRedirect(reverse('account_login'))
                else:
                    print(f"User found: {user.email}, is_admin_approved: {user.is_admin_approved}")
                    return super().login(request, redirect_url)
            except User.DoesNotExist:
                pass

