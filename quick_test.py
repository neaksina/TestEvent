import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000/api/auth"
timestamp = datetime.now().strftime("%Y%m%d%H%M%S%f")[:-3]

TEST_USER = {
    "username": f"test_{timestamp}",
    "email": f"test_{timestamp}@example.com", 
    "password": "Test123!",
    "password_confirm": "Test123!",
    "first_name": "Test",
    "last_name": "User"
}

print("=== TESTING API FLOW ===")
print(f"Email: {TEST_USER[\"email\"]}")

# Step 1: Register
print("\n1. REGISTERING...")
reg_response = requests.post(f"{BASE_URL}/register/", 
                           headers={"Content-Type": "application/json"}, 
                           data=json.dumps(TEST_USER))

print(f"Registration Status: {reg_response.status_code}")
if reg_response.status_code == 201:
    print("REGISTRATION SUCCESS!")
    
    # Step 2: Login
    print("\n2. LOGGING IN...")
    login_data = {"email": TEST_USER[\"email\"], "password": TEST_USER[\"password\"]}
    
    login_response = requests.post(f"{BASE_URL}/login/", 
                                 headers={"Content-Type": "application/json"}, 
                                 data=json.dumps(login_data))
    
    print(f"Login Status: {login_response.status_code}")
    if login_response.status_code == 200:
        print("LOGIN SUCCESS!")
        login_result = login_response.json()
        access_token = login_result.get(\"access\")
        print(f"Got token: {access_token[:20]}...")
        
        # Step 3: Dashboard  
        print("\n3. ACCESSING DASHBOARD...")
        dashboard_response = requests.get(f"{BASE_URL}/profile/", 
                                        headers={"Authorization": f"Bearer {access_token}"})
        
        print(f"Dashboard Status: {dashboard_response.status_code}")
        if dashboard_response.status_code == 200:
            print("DASHBOARD SUCCESS! *** COMPLETE FLOW WORKS! ***")
        else:
            print(f"Dashboard failed: {dashboard_response.text}")
    else:
        print(f"Login failed: {login_response.text}")
else:
    print(f"Registration failed: {reg_response.text}")
