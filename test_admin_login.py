import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'auth_project.settings')
django.setup()

from django.contrib.auth import authenticate, get_user_model

User = get_user_model()

# Test authentication with email
print("Testing authentication with email...")
user = authenticate(username='sina@gmail.com', password='1234567890')
if user:
    print(f"✓ Authentication successful with email: {user.email}")
else:
    print("✗ Authentication failed with email")

# Test authentication with username
print("\nTesting authentication with username...")
user = authenticate(username='sina', password='1234567890')
if user:
    print(f"✓ Authentication successful with username: {user.username}")
else:
    print("✗ Authentication failed with username")

# Test Django admin login capability
print("\nVerifying admin access...")
user = User.objects.get(email='sina@gmail.com')
print(f"User can access admin: {user.is_staff and user.is_active}")
print(f"User has all permissions: {user.is_superuser}")