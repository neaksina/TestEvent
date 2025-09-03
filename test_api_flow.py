#!/usr/bin/env python
"""
Complete API Test: Register → Login → Dashboard
Tests the exact flow the user wants to work
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000/api/auth"

# Create unique test user
timestamp = datetime.now().strftime("%Y%m%d%H%M%S%f")[:-3]
TEST_USER = {
    "username": f"apitest_{timestamp}",
    "email": f"apitest_{timestamp}@example.com",
    "password": "ApiTest123!",
    "password_confirm": "ApiTest123!",
    "first_name": "API",
    "last_name": "Test"
}

print("=" * 60)
print("TESTING: COMPLETE API FLOW")
print("=" * 60)

print(f"\n1. REGISTERING USER:")
print(f"   Email: {TEST_USER['email']}")
print(f"   Password: {TEST_USER['password']}")

# Step 1: Register
try:
    reg_response = requests.post(
        f"{BASE_URL}/register/",
        headers={"Content-Type": "application/json"},
        data=json.dumps(TEST_USER),
        timeout=10
    )
    
    print(f"   Registration Status: {reg_response.status_code}")
    
    if reg_response.status_code == 201:
        reg_data = reg_response.json()
        print("   ✅ REGISTRATION SUCCESS!")
        print(f"   User ID: {reg_data.get('user', {}).get('id')}")
        
        # Step 2: Now test LOGIN with same credentials
        print(f"\n2. TESTING LOGIN WITH SAME CREDENTIALS:")
        
        login_data = {
            "email": TEST_USER['email'],
            "password": TEST_USER['password']
        }
        
        # Test main login endpoint
        print(f"   Trying: /login/")
        login_response = requests.post(
            f"{BASE_URL}/login/",
            headers={"Content-Type": "application/json"},
            data=json.dumps(login_data),
            timeout=10
        )
        
        print(f"   Login Status: {login_response.status_code}")
        
        if login_response.status_code == 200:
            login_result = login_response.json()
            print("   ✅ LOGIN SUCCESS!")
            
            access_token = login_result.get('access')
            if access_token:
                print(f"   Access Token: {access_token[:30]}...")
                
                # Step 3: Test DASHBOARD ACCESS
                print(f"\n3. TESTING DASHBOARD ACCESS:")
                
                dashboard_response = requests.get(
                    f"{BASE_URL}/profile/",
                    headers={"Authorization": f"Bearer {access_token}"},
                    timeout=10
                )
                
                print(f"   Dashboard Status: {dashboard_response.status_code}")
                
                if dashboard_response.status_code == 200:
                    profile = dashboard_response.json()
                    print("   ✅ DASHBOARD ACCESS SUCCESS!")
                    print(f"   Profile Email: {profile.get('email')}")
                    print(f"   Profile Username: {profile.get('username')}")
                    
                    print(f"\n" + "=" * 60)
                    print("🎉 API FLOW TEST RESULT: ✅ SUCCESS!")
                    print("✅ Register → Success")
                    print("✅ Login → Success")
                    print("✅ Dashboard → Success")
                    print("=" * 60)
                    
                else:
                    print(f"   ❌ Dashboard access failed: {dashboard_response.text}")
            else:
                print("   ❌ No access token in login response")
        else:
            print(f"   ❌ Login failed: {login_response.text}")
            
            # Try alternative endpoints
            alt_endpoints = ["/email-login/", "/simple-login/", "/working-login/"]
            for endpoint in alt_endpoints:
                print(f"\n   Trying alternative: {endpoint}")
                try:
                    alt_response = requests.post(
                        f"{BASE_URL}{endpoint}",
                        headers={"Content-Type": "application/json"},
                        data=json.dumps(login_data),
                        timeout=10
                    )
                    print(f"   Status: {alt_response.status_code}")
                    if alt_response.status_code == 200:
                        print("   ✅ Alternative endpoint works!")
                        alt_data = alt_response.json()
                        alt_token = alt_data.get('access')
                        if alt_token:
                            print(f"   Token: {alt_token[:30]}...")
                        break
                    else:
                        print(f"   Response: {alt_response.text}")
                except Exception as e:
                    print(f"   Error: {e}")
    else:
        print(f"   ❌ REGISTRATION FAILED: {reg_response.text}")

except Exception as e:
    print(f"   ❌ Registration error: {e}")

print(f"\n" + "=" * 60)
print("TEST COMPLETE")
print("=" * 60)