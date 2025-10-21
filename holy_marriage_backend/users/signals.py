"""
Signal handlers for user-related events
"""

from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings

from .models import User


@receiver(post_save, sender=User)
def create_wagtail_user_profile(sender, instance, created, **kwargs):
    """
    Create a Wagtail user profile when a user is created.
    This ensures that the wagtail_userprofile relationship exists.
    """
    if created:
        try:
            # Import here to avoid circular imports
            from wagtail.users.models import UserProfile
            
            # Create the Wagtail user profile
            UserProfile.objects.get_or_create(
                user=instance,
                defaults={
                    'preferred_language': 'en',
                    'current_time_zone': 'UTC',
                    'keyboard_shortcuts': False,
                }
            )
        except Exception as e:
            # Log the error but don't fail the user creation
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"Failed to create Wagtail user profile for user {instance.id}: {e}")


@receiver(post_save, sender=User)
def save_wagtail_user_profile(sender, instance, **kwargs):
    """
    Save the Wagtail user profile when the user is saved.
    """
    try:
        # Import here to avoid circular imports
        from wagtail.users.models import UserProfile
        
        # Ensure the profile exists and save it
        profile, created = UserProfile.objects.get_or_create(
            user=instance,
            defaults={
                'preferred_language': 'en',
                'current_time_zone': 'UTC',
                'keyboard_shortcuts': False,
            }
        )
        if not created:
            profile.save()
    except Exception as e:
        # Log the error but don't fail the user save
        import logging
        logger = logging.getLogger(__name__)
        logger.warning(f"Failed to save Wagtail user profile for user {instance.id}: {e}")
