
from typing import ClassVar

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import CharField
from django.db.models import EmailField
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from .managers import UserManager


class User(AbstractUser):
    """
    Default custom user model for Holy Marriage Backend.
    If adding fields that need to be filled at user signup,
    check forms.SignupForm and forms.SocialSignupForms accordingly.
    """

    # First and last name do not cover name patterns around the globe
    name = CharField(_("Name of User"), blank=True, max_length=255)
    first_name = None  # type: ignore[assignment]
    last_name = None  # type: ignore[assignment]
    email = EmailField(_("email address"), unique=True)
    username = None  # type: ignore[assignment]
    
    # Custom fields from our users table
    created_at = models.DateTimeField(_("Created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Updated at"), auto_now=True)
    
    # Admin approval field - users need admin approval to login
    is_admin_approved = models.BooleanField(
        _("Admin Approved"), 
        default=False,
        help_text=_("Designates whether this user has been approved by an admin to login.")
    )
    
    # Keep is_staff field for Django admin access
    # is_staff = None  # type: ignore[assignment]
    
    # Override the many-to-many fields to use the correct table names
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name=_('groups'),
        blank=True,
        help_text=_('The groups this user belongs to. A user will get all permissions granted to each of their groups.'),
        related_name="user_set",
        related_query_name="user",
        db_table='users_groups'
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name=_('user permissions'),
        blank=True,
        help_text=_('Specific permissions for this user.'),
        related_name="user_set",
        related_query_name="user",
        db_table='users_permissions'
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects: ClassVar[UserManager] = UserManager()
    
    class Meta:
        db_table = 'users'
        # Override the default table names for many-to-many relationships
        # to match what was actually created in the database
        db_table_comment = 'Custom user model with admin approval workflow'

    def get_absolute_url(self) -> str:
        """Get URL for user's detail view.

        Returns:
            str: URL for user detail.

        """
        return reverse("users:detail", kwargs={"pk": self.id})
    
    def get_full_name(self) -> str:
        """Return the name for the user."""
        return self.name or self.email
    
    def get_short_name(self) -> str:
        """Return the short name for the user."""
        return self.name or self.email.split('@')[0]