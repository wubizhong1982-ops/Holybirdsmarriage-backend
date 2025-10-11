from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model
from django.contrib import messages

User = get_user_model()


class AdminApprovalBackend(ModelBackend):
    """
    Custom authentication backend that requires admin approval for login.
    """
    
    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None:
            username = kwargs.get(User.USERNAME_FIELD)
        if username is None or password is None:
            return
        
        try:
            user = User._default_manager.get_by_natural_key(username)
        except User.DoesNotExist:
            # Run the default password hasher once to reduce the timing
            # difference between an existing and a nonexistent user (#20760).
            User().set_password(password)
            return None
        
        if user.check_password(password):
            # Check if user is admin approved
            if user.is_admin_approved and user.is_active:
                return user
            else:
                # User exists but is not admin approved or not active
                # The AccountAdapter will handle the error message
                return None
        
        return None
