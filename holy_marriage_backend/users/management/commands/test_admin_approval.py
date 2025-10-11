from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.contrib.auth import authenticate

User = get_user_model()


class Command(BaseCommand):
    help = 'Test admin approval functionality'

    def handle(self, *args, **options):
        # Create a test user
        import time
        email = f'test{int(time.time())}@example.com'
        password = 'testpassword123'
        
        # Delete existing user if exists
        try:
            User.objects.filter(email=email).delete()
        except Exception as e:
            self.stdout.write(f'Cleanup warning: {e}')
        
        # Create new user
        user = User.objects.create_user(
            email=email,
            password=password,
            name='Test User'
        )
        
        self.stdout.write(f'Created user: {user.email}')
        self.stdout.write(f'is_admin_approved: {user.is_admin_approved}')
        self.stdout.write(f'is_staff: {user.is_staff}')
        
        # Test authentication before approval
        auth_user = authenticate(email=email, password=password)
        if auth_user:
            self.stdout.write(self.style.ERROR('ERROR: User can login before admin approval!'))
        else:
            self.stdout.write(self.style.SUCCESS('SUCCESS: User cannot login before admin approval'))
        
        # Approve user
        user.is_admin_approved = True
        user.is_staff = True
        user.save()
        
        self.stdout.write(f'Approved user: {user.email}')
        self.stdout.write(f'is_admin_approved: {user.is_admin_approved}')
        self.stdout.write(f'is_staff: {user.is_staff}')
        
        # Test authentication after approval
        auth_user = authenticate(email=email, password=password)
        if auth_user:
            self.stdout.write(self.style.SUCCESS('SUCCESS: User can login after admin approval!'))
        else:
            self.stdout.write(self.style.ERROR('ERROR: User cannot login after admin approval!'))
        
        # Clean up
        try:
            user.delete()
        except Exception as e:
            self.stdout.write(f'Cleanup warning: {e}')
        self.stdout.write('Test completed and cleaned up.')
