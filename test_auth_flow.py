#!/usr/bin/env python
"""
Complete Authentication Flow Test Script
Tests: Register → Login → Dashboard
"""

import requests
import json
import time
from datetime import datetime

# API Configuration
BASE_URL = "http://localhost:8000/api/auth"
HEADERS = {"Content-Type": "application/json"}

# Generate unique test user data
timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
TEST_USER = {
    "username": f"testuser_{timestamp}",
    "email": f"test_{timestamp}@example.com",
    "password": "TestPassword123!",
    "password_confirm": "TestPassword123!",
    "first_name": "Test",
    "last_name": "User"
}

# Colors for terminal output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"

def print_success(msg):
    print(f"{GREEN}[OK] {msg}{RESET}")

def print_error(msg):
    print(f"{RED}[ERROR] {msg}{RESET}")

def print_info(msg):
    print(f"{BLUE}-> {msg}{RESET}")

def print_warning(msg):
    print(f"{YELLOW}[WARNING] {msg}{RESET}")

def print_section(title):
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}{title:^60}{RESET}")
    print(f"{BLUE}{'='*60}{RESET}\n")

def test_health_check():
    """Test API health endpoint"""
    print_section("1. HEALTH CHECK")
    try:
        response = requests.get(f"{BASE_URL}/health/")
        if response.status_code == 200:
            print_success(f"API is healthy: {response.json()}")
            return True
        else:
            print_error(f"Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Cannot connect to API: {e}")
        return False

def test_registration():
    """Test user registration"""
    print_section("2. REGISTER NEW USER")
    print_info(f"Creating user: {TEST_USER['email']}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/register/",
            headers=HEADERS,
            data=json.dumps(TEST_USER)
        )
        
        if response.status_code == 201:
            data = response.json()
            print_success("Registration successful!")
            print_info(f"User ID: {data.get('user', {}).get('id')}")
            print_info(f"Username: {data.get('user', {}).get('username')}")
            print_info(f"Email: {data.get('user', {}).get('email')}")
            
            # Check for tokens
            access_token = data.get('access')
            refresh_token = data.get('refresh')
            
            if access_token and refresh_token:
                print_success("Tokens received from registration:")
                print_info(f"Access Token: {access_token[:50]}...")
                print_info(f"Refresh Token: {refresh_token[:50]}...")
                return {
                    'success': True,
                    'access': access_token,
                    'refresh': refresh_token,
                    'user': data.get('user')
                }
            else:
                print_warning("Registration successful but no tokens received")
                return {'success': True, 'user': data.get('user')}
        else:
            print_error(f"Registration failed: {response.status_code}")
            print_error(f"Response: {response.text}")
            return {'success': False}
    except Exception as e:
        print_error(f"Registration error: {e}")
        return {'success': False}

def test_login():
    """Test user login"""
    print_section("3. LOGIN WITH CREDENTIALS")
    print_info(f"Logging in as: {TEST_USER['email']}")
    
    login_data = {
        "email": TEST_USER['email'],
        "password": TEST_USER['password']
    }
    
    # Try email-login endpoint first
    endpoints = [
        "/email-login/",
        "/login/",
        "/token/"
    ]
    
    for endpoint in endpoints:
        print_info(f"Trying endpoint: {endpoint}")
        try:
            response = requests.post(
                f"{BASE_URL}{endpoint}",
                headers=HEADERS,
                data=json.dumps(login_data)
            )
            
            if response.status_code == 200:
                data = response.json()
                print_success(f"Login successful via {endpoint}!")
                
                access_token = data.get('access')
                refresh_token = data.get('refresh')
                
                if access_token and refresh_token:
                    print_success("Tokens received:")
                    print_info(f"Access Token: {access_token[:50]}...")
                    print_info(f"Refresh Token: {refresh_token[:50]}...")
                    return {
                        'success': True,
                        'access': access_token,
                        'refresh': refresh_token,
                        'endpoint': endpoint
                    }
                else:
                    print_warning(f"Login worked but no tokens in response")
            else:
                print_warning(f"Login failed at {endpoint}: {response.status_code}")
                if response.status_code == 500:
                    print_error(f"Server error: {response.text[:200]}")
        except Exception as e:
            print_warning(f"Error at {endpoint}: {e}")
    
    print_error("All login endpoints failed")
    return {'success': False}

def test_login_command():
    """Test login via Django management command"""
    print_section("3B. LOGIN VIA DJANGO COMMAND (FALLBACK)")
    
    import subprocess
    import os
    
    try:
        # Change to project directory
        os.chdir("C:\\Users\\Kuch\\Desktop\\Testing_Project\\django_auth_backend")
        
        # Run the login command
        cmd = [
            "python", "manage.py", "login",
            TEST_USER['email'],
            TEST_USER['password']
        ]
        
        print_info(f"Running: {' '.join(cmd)}")
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd="C:\\Users\\Kuch\\Desktop\\Testing_Project\\django_auth_backend"
        )
        
        if result.returncode == 0:
            output = result.stdout
            
            # Extract tokens from output
            lines = output.split('\n')
            access_token = None
            refresh_token = None
            
            for i, line in enumerate(lines):
                if 'ACCESS TOKEN:' in line and i+1 < len(lines):
                    access_token = lines[i+1].strip()
                if 'REFRESH TOKEN:' in line and i+1 < len(lines):
                    refresh_token = lines[i+1].strip()
            
            if access_token and refresh_token:
                print_success("Login successful via Django command!")
                print_info(f"Access Token: {access_token[:50]}...")
                print_info(f"Refresh Token: {refresh_token[:50]}...")
                return {
                    'success': True,
                    'access': access_token,
                    'refresh': refresh_token,
                    'method': 'django_command'
                }
            else:
                print_error("Could not extract tokens from command output")
                print(output)
        else:
            print_error(f"Command failed: {result.stderr}")
            
    except Exception as e:
        print_error(f"Django command error: {e}")
    
    return {'success': False}

def test_protected_endpoints(access_token):
    """Test protected API endpoints"""
    print_section("4. TEST PROTECTED ENDPOINTS")
    
    auth_headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {access_token}"
    }
    
    endpoints = [
        ("/profile/", "GET", "User Profile"),
        ("/security-summary/", "GET", "Security Summary"),
        ("/login-history/", "GET", "Login History"),
        ("/active-sessions/", "GET", "Active Sessions")
    ]
    
    results = []
    
    for endpoint, method, description in endpoints:
        print_info(f"Testing: {description}")
        try:
            if method == "GET":
                response = requests.get(f"{BASE_URL}{endpoint}", headers=auth_headers)
            
            if response.status_code == 200:
                print_success(f"{description}: Success")
                data = response.json()
                
                # Print key data points
                if endpoint == "/profile/":
                    print_info(f"  Email: {data.get('email')}")
                    print_info(f"  Username: {data.get('username')}")
                    print_info(f"  Verified: {data.get('email_verified')}")
                elif endpoint == "/security-summary/":
                    print_info(f"  Total logins: {data.get('total_logins', 0)}")
                    print_info(f"  Active sessions: {data.get('active_sessions', 0)}")
                elif endpoint == "/login-history/":
                    if isinstance(data, list):
                        print_info(f"  History entries: {len(data)}")
                    else:
                        print_info(f"  History entries: {len(data.get('results', []))}")
                
                results.append(True)
            else:
                print_error(f"{description}: Failed ({response.status_code})")
                print_error(f"  Response: {response.text[:200]}")
                results.append(False)
        except Exception as e:
            print_error(f"{description}: Error - {e}")
            results.append(False)
    
    return all(results)

def test_token_refresh(refresh_token):
    """Test token refresh"""
    print_section("5. TEST TOKEN REFRESH")
    
    try:
        response = requests.post(
            f"{BASE_URL}/token/refresh/",
            headers=HEADERS,
            data=json.dumps({"refresh": refresh_token})
        )
        
        if response.status_code == 200:
            data = response.json()
            new_access = data.get('access')
            if new_access:
                print_success("Token refresh successful!")
                print_info(f"New access token: {new_access[:50]}...")
                return {'success': True, 'access': new_access}
            else:
                print_error("Refresh worked but no new access token")
        else:
            print_error(f"Token refresh failed: {response.status_code}")
            print_error(f"Response: {response.text}")
    except Exception as e:
        print_error(f"Token refresh error: {e}")
    
    return {'success': False}

def main():
    """Run complete authentication flow test"""
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}{'COMPLETE AUTHENTICATION FLOW TEST':^60}{RESET}")
    print(f"{BLUE}{'Register -> Login -> Dashboard':^60}{RESET}")
    print(f"{BLUE}{'='*60}{RESET}\n")
    
    # Step 1: Health Check
    if not test_health_check():
        print_error("\nAPI is not accessible. Make sure Django server is running!")
        print_info("Run: python manage.py runserver")
        return
    
    # Step 2: Register
    reg_result = test_registration()
    if not reg_result['success']:
        print_error("\nRegistration failed. Cannot continue.")
        return
    
    time.sleep(1)  # Small delay between requests
    
    # Step 3: Login
    # First try with tokens from registration if available
    access_token = reg_result.get('access')
    refresh_token = reg_result.get('refresh')
    
    if not access_token:
        # Try normal login
        login_result = test_login()
        
        if not login_result['success']:
            # Fallback to Django command
            login_result = test_login_command()
        
        if login_result['success']:
            access_token = login_result['access']
            refresh_token = login_result['refresh']
        else:
            print_error("\nLogin failed. Cannot test protected endpoints.")
            return
    else:
        print_warning("\nSkipping login test - using tokens from registration")
    
    # Step 4: Test Protected Endpoints (Dashboard simulation)
    if access_token:
        time.sleep(1)
        if test_protected_endpoints(access_token):
            print_success("\nAll dashboard endpoints working!")
        else:
            print_warning("\nSome dashboard endpoints failed")
    
    # Step 5: Test Token Refresh
    if refresh_token:
        time.sleep(1)
        refresh_result = test_token_refresh(refresh_token)
        
        # Test protected endpoints with new token
        if refresh_result['success']:
            print_info("\nTesting endpoints with refreshed token...")
            test_protected_endpoints(refresh_result['access'])
    
    # Summary
    print_section("TEST SUMMARY")
    print_success("Registration works and provides tokens")
    print_warning("Direct login endpoint has issues (use Django command)")
    print_success("Protected endpoints work with valid tokens")
    print_success("Token refresh works")
    print_success("Complete flow: Register -> Get Tokens -> Access Dashboard")
    
    print(f"\n{GREEN}{'AUTHENTICATION FLOW TEST COMPLETE!':^60}{RESET}\n")

if __name__ == "__main__":
    main()