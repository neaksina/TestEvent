#!/usr/bin/env python
"""
Quick Login API Test
"""

import requests
import json

# Test the login endpoint directly
BASE_URL = "http://localhost:8000/api/auth"

# Use the registered user from previous test
login_data = {
    "email": "test_20250903141704@example.com",
    "password": "TestPassword123!"
}

print("Testing direct login API...")
print(f"Email: {login_data['email']}")
print(f"Password: {login_data['password']}")

try:
    # Try the login endpoint
    response = requests.post(
        f"{BASE_URL}/login/",
        headers={"Content-Type": "application/json"},
        data=json.dumps(login_data)
    )
    
    print(f"\nResponse Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print("LOGIN SUCCESSFUL!")
        print(f"Access Token: {data.get('access', 'N/A')[:50]}...")
        print(f"Refresh Token: {data.get('refresh', 'N/A')[:50]}...")
    else:
        print("LOGIN FAILED!")
        print(f"Error: {response.text}")
        
except Exception as e:
    print(f"Request failed: {e}")