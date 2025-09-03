#!/usr/bin/env python3
"""
API Testing Script for New Authentication Features
Run this script to test all the new endpoints
"""

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:8000/api/auth"

def print_separator(title=""):
    print("\n" + "="*60)
    if title:
        print(f"  {title}")
        print("="*60)
    print()

def print_response(response, title=""):
    if title:
        print(f"📍 {title}")
    print(f"Status: {response.status_code}")
    try:
        data = response.json()
        print("Response:")
        print(json.dumps(data, indent=2))
    except:
        print("Response text:", response.text)
    print()

def test_health_check():
    """Test if API is running"""
    try:
        response = requests.get(f"{BASE_URL}/health/")
        print_response(response, "Health Check")
        return response.status_code == 200
    except requests.exceptions.ConnectionError:
        print("❌ Server is not running! Please start with: python manage.py runserver")
        return False

def test_registration():
    """Test user registration with email verification"""
    url = f"{BASE_URL}/register/"
    data = {
        "username": f"testuser_{int(time.time())}",
        "email": f"test_{int(time.time())}@example.com",
        "password": "SecurePass123!",
        "password_confirm": "SecurePass123!",
        "first_name": "Test",
        "last_name": "User",
        "phone": "1234567890"
    }
    
    print("📝 Testing User Registration...")
    response = requests.post(url, json=data)
    print_response(response, "Registration Response")
    
    if response.status_code == 201:
        result = response.json()
        return result.get('user', {}).get('email'), result.get('access')
    return None, None

def test_login(email, password="SecurePass123!"):
    """Test user login and session creation"""
    url = f"{BASE_URL}/login/"
    data = {
        "email": email,
        "password": password
    }
    
    print(f"🔐 Testing Login for {email}...")
    response = requests.post(url, json=data)
    print_response(response, "Login Response")
    
    if response.status_code == 200:
        result = response.json()
        return result.get('access'), result.get('refresh')
    return None, None

def test_password_reset_flow(email):
    """Test complete password reset flow"""
    print(f"🔄 Testing Password Reset Flow for {email}...")
    
    # Step 1: Request password reset
    url = f"{BASE_URL}/forgot-password/"
    data = {"email": email}
    
    response = requests.post(url, json=data)
    print_response(response, "Password Reset Request")
    
    if response.status_code == 200:
        print("✅ Password reset email would be sent (check console)")
        print("ℹ️  In real testing, you'd get the token from the email")
        return True
    return False

def test_email_verification_flow(email):
    """Test email verification flow"""
    print(f"📧 Testing Email Verification Flow for {email}...")
    
    # Test resend verification email
    url = f"{BASE_URL}/send-verification/"
    data = {"email": email}
    
    response = requests.post(url, json=data)
    print_response(response, "Resend Verification Email")
    
    if response.status_code == 200:
        print("✅ Verification email would be resent (check console)")
        print("ℹ️  In real testing, you'd use the token from the email to verify")
        return True
    return False

def test_authenticated_endpoints(access_token):
    """Test endpoints that require authentication"""
    headers = {"Authorization": f"Bearer {access_token}"}
    
    print("🔒 Testing Authenticated Endpoints...")
    
    # Test profile
    response = requests.get(f"{BASE_URL}/profile/", headers=headers)
    print_response(response, "Get Profile")
    
    # Test login history
    response = requests.get(f"{BASE_URL}/login-history/", headers=headers)
    print_response(response, "Login History")
    
    # Test active sessions
    response = requests.get(f"{BASE_URL}/active-sessions/", headers=headers)
    print_response(response, "Active Sessions")
    
    # Test security summary
    response = requests.get(f"{BASE_URL}/security-summary/", headers=headers)
    print_response(response, "Security Summary")

def test_session_management(access_token):
    """Test session management features"""
    headers = {"Authorization": f"Bearer {access_token}"}
    
    print("⚡ Testing Session Management...")
    
    # Get active sessions first
    response = requests.get(f"{BASE_URL}/active-sessions/", headers=headers)
    if response.status_code == 200:
        sessions = response.json()
        print(f"Found {len(sessions)} active sessions")
        
        if sessions:
            # Try to revoke all other sessions
            response = requests.post(f"{BASE_URL}/revoke-all-sessions/", headers=headers)
            print_response(response, "Revoke All Other Sessions")
    
def test_error_handling():
    """Test error handling with invalid data"""
    print("❌ Testing Error Handling...")
    
    # Test invalid login
    response = requests.post(f"{BASE_URL}/login/", json={
        "email": "nonexistent@example.com",
        "password": "wrongpassword"
    })
    print_response(response, "Invalid Login")
    
    # Test invalid token verification
    response = requests.post(f"{BASE_URL}/verify-email/", json={
        "token": "invalid_token_12345"
    })
    print_response(response, "Invalid Email Token")
    
    # Test unauthorized access
    response = requests.get(f"{BASE_URL}/profile/")
    print_response(response, "Unauthorized Profile Access")

def run_comprehensive_test():
    """Run comprehensive test suite"""
    print("🧪 COMPREHENSIVE API TESTING SUITE")
    print(f"Testing server at: {BASE_URL}")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Check if server is running
    print_separator("HEALTH CHECK")
    if not test_health_check():
        return
    
    # Test registration
    print_separator("USER REGISTRATION")
    email, access_token = test_registration()
    
    if not email or not access_token:
        print("❌ Registration failed, stopping tests")
        return
    
    # Test login
    print_separator("USER LOGIN")
    new_access_token, refresh_token = test_login(email)
    
    if new_access_token:
        access_token = new_access_token
    
    # Test email verification flow
    print_separator("EMAIL VERIFICATION")
    test_email_verification_flow(email)
    
    # Test password reset flow
    print_separator("PASSWORD RESET")
    test_password_reset_flow(email)
    
    # Test authenticated endpoints
    print_separator("AUTHENTICATED ENDPOINTS")
    test_authenticated_endpoints(access_token)
    
    # Test session management
    print_separator("SESSION MANAGEMENT")
    test_session_management(access_token)
    
    # Test error handling
    print_separator("ERROR HANDLING")
    test_error_handling()
    
    print_separator("TEST COMPLETION")
    print("✅ All tests completed!")
    print("\n📋 WHAT TO CHECK:")
    print("1. Console output for email content")
    print("2. Admin interface at http://localhost:8000/admin/")
    print("3. Database records for new models")
    print("4. Status codes and response formats")
    
    print(f"\n🏁 Testing finished at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

def run_quick_test():
    """Run quick test of core functionality"""
    print("⚡ QUICK API TEST")
    
    if not test_health_check():
        return
    
    # Quick registration and login test
    email, access_token = test_registration()
    if email and access_token:
        print("✅ Registration: PASSED")
        
        # Test one authenticated endpoint
        headers = {"Authorization": f"Bearer {access_token}"}
        response = requests.get(f"{BASE_URL}/profile/", headers=headers)
        if response.status_code == 200:
            print("✅ Authentication: PASSED")
        else:
            print("❌ Authentication: FAILED")
            
        # Test password reset request
        response = requests.post(f"{BASE_URL}/forgot-password/", json={"email": email})
        if response.status_code == 200:
            print("✅ Password Reset: PASSED")
        else:
            print("❌ Password Reset: FAILED")
    else:
        print("❌ Registration: FAILED")

if __name__ == "__main__":
    import sys
    
    print("🚀 API Testing Script")
    print("Choose testing mode:")
    print("1. Quick test (basic functionality)")
    print("2. Comprehensive test (all features)")
    print("3. Exit")
    
    choice = input("\nEnter your choice (1-3): ").strip()
    
    if choice == "1":
        run_quick_test()
    elif choice == "2":
        run_comprehensive_test()
    elif choice == "3":
        print("Exiting...")
        sys.exit(0)
    else:
        print("Invalid choice. Running quick test...")
        run_quick_test()