import requests
import json
import time
from datetime import datetime

# Base URL for the API
BASE_URL = "http://localhost:8000/api/auth"

# Test data
test_user = {
    "username": f"testuser_{int(time.time())}",
    "email": f"test_{int(time.time())}@example.com",
    "password": "TestPass123!",
    "password_confirm": "TestPass123!",
    "first_name": "Test",
    "last_name": "User",
    "phone": "1234567890",
    "date_of_birth": "1990-01-01"
}

def print_response(response, title):
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(f"Status Code: {response.status_code}")
    try:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except:
        print(f"Response: {response.text}")

def test_health_check():
    """Test the health check endpoint"""
    response = requests.get(f"{BASE_URL}/health/")
    print_response(response, "1. HEALTH CHECK")
    return response.status_code == 200

def test_register():
    """Test user registration"""
    response = requests.post(
        f"{BASE_URL}/register/",
        json=test_user,
        headers={"Content-Type": "application/json"}
    )
    print_response(response, "2. USER REGISTRATION")
    
    if response.status_code == 201:
        data = response.json()
        return data.get("access"), data.get("refresh")
    return None, None

def test_login():
    """Test user login"""
    login_data = {
        "email": test_user["email"],
        "password": test_user["password"]
    }
    response = requests.post(
        f"{BASE_URL}/login/",
        json=login_data,
        headers={"Content-Type": "application/json"}
    )
    print_response(response, "3. USER LOGIN")
    
    if response.status_code == 200:
        data = response.json()
        return data.get("access"), data.get("refresh")
    return None, None

def test_get_profile(access_token):
    """Test getting user profile"""
    response = requests.get(
        f"{BASE_URL}/profile/",
        headers={"Authorization": f"Bearer {access_token}"}
    )
    print_response(response, "4. GET USER PROFILE")
    return response.status_code == 200

def test_update_profile(access_token):
    """Test updating user profile without image"""
    update_data = {
        "first_name": "Updated",
        "last_name": "Name",
        "phone": "9876543210",
        "bio": "This is my updated bio"
    }
    response = requests.patch(
        f"{BASE_URL}/profile/update/",
        json=update_data,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
    )
    print_response(response, "5. UPDATE PROFILE (JSON)")
    return response.status_code == 200

def test_update_profile_with_image(access_token):
    """Test updating profile with image"""
    # Create a simple test image file
    import io
    from PIL import Image
    
    # Create a simple test image
    img = Image.new('RGB', (100, 100), color='red')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG')
    img_bytes.seek(0)
    
    files = {
        'profile_picture': ('test_profile.jpg', img_bytes, 'image/jpeg')
    }
    data = {
        'first_name': 'John',
        'last_name': 'WithImage',
        'bio': 'Profile with image'
    }
    
    response = requests.patch(
        f"{BASE_URL}/profile/update/",
        data=data,
        files=files,
        headers={"Authorization": f"Bearer {access_token}"}
    )
    print_response(response, "6. UPDATE PROFILE WITH IMAGE")
    return response.status_code == 200

def test_change_password(access_token):
    """Test changing password"""
    password_data = {
        "old_password": test_user["password"],
        "new_password": "NewTestPass456!",
        "new_password_confirm": "NewTestPass456!"
    }
    response = requests.patch(
        f"{BASE_URL}/change-password/",
        json=password_data,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
    )
    print_response(response, "7. CHANGE PASSWORD")
    return response.status_code == 200

def test_token_refresh(refresh_token):
    """Test token refresh"""
    response = requests.post(
        f"{BASE_URL}/token/refresh/",
        json={"refresh": refresh_token},
        headers={"Content-Type": "application/json"}
    )
    print_response(response, "8. TOKEN REFRESH")
    
    if response.status_code == 200:
        data = response.json()
        return data.get("access")
    return None

def test_logout(access_token, refresh_token):
    """Test user logout"""
    response = requests.post(
        f"{BASE_URL}/logout/",
        json={"refresh": refresh_token},
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
    )
    print_response(response, "9. USER LOGOUT")
    return response.status_code == 200

def run_all_tests():
    """Run all API tests"""
    print("\n" + "="*60)
    print("DJANGO AUTHENTICATION API TEST SUITE")
    print("="*60)
    print(f"Testing API at: {BASE_URL}")
    print(f"Test started at: {datetime.now()}")
    
    results = []
    
    # Test 1: Health Check
    results.append(("Health Check", test_health_check()))
    
    # Test 2: Register
    access_token, refresh_token = test_register()
    results.append(("Registration", access_token is not None))
    
    if not access_token:
        # If registration failed, try login with existing user
        print("\nRegistration failed, trying login...")
        access_token, refresh_token = test_login()
        results.append(("Login (fallback)", access_token is not None))
    else:
        # Test 3: Login
        access_token_login, refresh_token_login = test_login()
        results.append(("Login", access_token_login is not None))
        
        # Use the login tokens for further tests
        if access_token_login:
            access_token = access_token_login
            refresh_token = refresh_token_login
    
    if access_token:
        # Test 4: Get Profile
        results.append(("Get Profile", test_get_profile(access_token)))
        
        # Test 5: Update Profile
        results.append(("Update Profile", test_update_profile(access_token)))
        
        # Test 6: Update Profile with Image
        try:
            results.append(("Update Profile with Image", test_update_profile_with_image(access_token)))
        except ImportError:
            print("\n⚠️  Pillow not installed for image test, skipping...")
            results.append(("Update Profile with Image", "SKIPPED"))
        
        # Test 7: Change Password
        results.append(("Change Password", test_change_password(access_token)))
        
        # Test 8: Token Refresh
        new_access_token = test_token_refresh(refresh_token)
        results.append(("Token Refresh", new_access_token is not None))
        
        # Test 9: Logout
        if new_access_token:
            results.append(("Logout", test_logout(new_access_token, refresh_token)))
        else:
            results.append(("Logout", test_logout(access_token, refresh_token)))
    
    # Print summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = 0
    failed = 0
    skipped = 0
    
    for test_name, result in results:
        if result == "SKIPPED":
            status = "⚠️  SKIPPED"
            skipped += 1
        elif result:
            status = "✅ PASSED"
            passed += 1
        else:
            status = "❌ FAILED"
            failed += 1
        print(f"{test_name:30} {status}")
    
    print(f"\nTotal: {len(results)} tests")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Skipped: {skipped}")
    print(f"\nTest completed at: {datetime.now()}")

if __name__ == "__main__":
    try:
        run_all_tests()
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Could not connect to the server.")
        print("Make sure the Django development server is running:")
        print("  python manage.py runserver")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")