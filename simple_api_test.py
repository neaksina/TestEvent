#!/usr/bin/env python
"""
Simple API Test for Frontend Team
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000/api/auth"

def test_api_flow():
    print("COMPLETE API FLOW TEST FOR FRONTEND")
    print("=" * 50)
    
    # Create unique test user
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S%f")[:-3]
    test_user = {
        "username": f"frontend_test_{timestamp}",
        "email": f"frontend_test_{timestamp}@example.com",
        "password": "FrontendTest123!",
        "password_confirm": "FrontendTest123!",
        "first_name": "Frontend",
        "last_name": "Test"
    }
    
    print(f"\n1. TESTING REGISTRATION")
    print(f"Email: {test_user['email']}")
    
    # Step 1: Register
    reg_response = requests.post(f"{BASE_URL}/register/", json=test_user)
    print(f"Registration Status: {reg_response.status_code}")
    
    if reg_response.status_code == 201:
        print("SUCCESS: Registration works!")
        reg_data = reg_response.json()
        
        # Step 2: Test Login
        print(f"\n2. TESTING LOGIN")
        login_data = {"email": test_user['email'], "password": test_user['password']}
        
        # Test email-login endpoint
        login_response = requests.post(f"{BASE_URL}/email-login/", json=login_data)
        print(f"Login Status: {login_response.status_code}")
        
        if login_response.status_code == 200:
            print("SUCCESS: Login works!")
            login_result = login_response.json()
            access_token = login_result.get('access')
            print(f"Access Token: {access_token[:30]}...")
            
            # Step 3: Test Dashboard
            print(f"\n3. TESTING DASHBOARD")
            headers = {"Authorization": f"Bearer {access_token}"}
            profile_response = requests.get(f"{BASE_URL}/profile/", headers=headers)
            print(f"Profile Status: {profile_response.status_code}")
            
            if profile_response.status_code == 200:
                print("SUCCESS: Dashboard access works!")
                profile = profile_response.json()
                print(f"User Email: {profile.get('email')}")
                
                print(f"\n" + "=" * 50)
                print("COMPLETE FLOW TEST: SUCCESS!")
                print("Registration: WORKS")
                print("Login: WORKS") 
                print("Dashboard: WORKS")
                print("=" * 50)
                
                return True
            else:
                print(f"FAILED: Dashboard - {profile_response.status_code}")
        else:
            print(f"FAILED: Login - {login_response.status_code}")
            print(f"Response: {login_response.text}")
    else:
        print(f"FAILED: Registration - {reg_response.status_code}")
        print(f"Response: {reg_response.text}")
    
    return False

if __name__ == "__main__":
    success = test_api_flow()
    
    print(f"\nFRONTEND INTEGRATION ENDPOINTS:")
    print(f"Registration: POST /api/auth/register/")
    print(f"Login: POST /api/auth/email-login/") 
    print(f"Dashboard: GET /api/auth/profile/")
    
    if success:
        print(f"\nSTATUS: ALL ENDPOINTS READY FOR FRONTEND!")
    else:
        print(f"\nSTATUS: Check server and try again")