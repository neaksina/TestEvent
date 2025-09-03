#!/usr/bin/env python3
"""
Simple API Test Script - No Emojis
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000/api/auth"

def test_health():
    try:
        response = requests.get(f"{BASE_URL}/health/")
        print(f"Health Check: {response.status_code}")
        print(f"Response: {response.json()}")
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_registration():
    url = f"{BASE_URL}/register/"
    data = {
        "username": f"testuser_{int(time.time())}",
        "email": f"test_{int(time.time())}@example.com",
        "password": "SecurePass123!",
        "password_confirm": "SecurePass123!",
        "first_name": "Test",
        "last_name": "User"
    }
    
    try:
        response = requests.post(url, json=data)
        print(f"\nRegistration Test: {response.status_code}")
        result = response.json()
        print(f"Email: {result.get('user', {}).get('email')}")
        print(f"Email Verified: {result.get('user', {}).get('email_verified')}")
        print(f"Message: {result.get('message')}")
        
        if response.status_code == 201:
            return result.get('user', {}).get('email'), result.get('access')
    except Exception as e:
        print(f"Registration Error: {e}")
    
    return None, None

def test_login_with_history(email):
    url = f"{BASE_URL}/login/"
    data = {"email": email, "password": "SecurePass123!"}
    
    try:
        response = requests.post(url, json=data)
        print(f"\nLogin Test: {response.status_code}")
        result = response.json()
        
        if response.status_code == 200:
            print("Login successful!")
            return result.get('access')
        else:
            print(f"Login failed: {result}")
    except Exception as e:
        print(f"Login Error: {e}")
    
    return None

def test_security_features(access_token):
    headers = {"Authorization": f"Bearer {access_token}"}
    
    endpoints = [
        ("Profile", f"{BASE_URL}/profile/"),
        ("Login History", f"{BASE_URL}/login-history/"),
        ("Active Sessions", f"{BASE_URL}/active-sessions/"),
        ("Security Summary", f"{BASE_URL}/security-summary/")
    ]
    
    print("\n=== Testing Security Features ===")
    for name, url in endpoints:
        try:
            response = requests.get(url, headers=headers)
            print(f"{name}: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                if name == "Login History" and isinstance(data, list):
                    print(f"  - Found {len(data)} login records")
                elif name == "Active Sessions" and isinstance(data, list):
                    print(f"  - Found {len(data)} active sessions")
                elif name == "Security Summary":
                    print(f"  - Email verified: {data.get('email_verified')}")
                    print(f"  - Failed attempts today: {data.get('failed_attempts_today')}")
        except Exception as e:
            print(f"{name} Error: {e}")

def test_password_reset(email):
    print(f"\n=== Testing Password Reset ===")
    url = f"{BASE_URL}/forgot-password/"
    data = {"email": email}
    
    try:
        response = requests.post(url, json=data)
        print(f"Password Reset Request: {response.status_code}")
        result = response.json()
        print(f"Message: {result.get('message')}")
    except Exception as e:
        print(f"Password Reset Error: {e}")

def main():
    print("API Testing Script - New Features")
    print("="*40)
    
    # Test health
    if not test_health():
        print("Server not running!")
        return
    
    # Test registration
    email, access_token = test_registration()
    if not email:
        print("Registration failed!")
        return
    
    # Test login
    access_token = test_login_with_history(email)
    if not access_token:
        print("Login failed!")
        return
    
    # Test security features
    test_security_features(access_token)
    
    # Test password reset
    test_password_reset(email)
    
    print("\n=== Test Complete ===")
    print("Check the Django console for email output!")

if __name__ == "__main__":
    main()