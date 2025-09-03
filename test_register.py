import requests
import json

# API endpoint
url = "http://localhost:8000/api/auth/register/"

# Registration data
data = {
    "username": "johndoe",
    "email": "john@example.com",
    "password": "SecurePass123!",
    "password_confirm": "SecurePass123!",
    "first_name": "John",
    "last_name": "Doe",
    "phone": "1234567890",
    "date_of_birth": "1990-01-01"
}

# Make the request
response = requests.post(url, json=data)

# Print results
print(f"Status Code: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")

# Save tokens if successful
if response.status_code == 201:
    data = response.json()
    access_token = data.get('access')
    refresh_token = data.get('refresh')
    
    print(f"\n✅ Registration successful!")
    print(f"Access Token: {access_token[:50]}...")
    print(f"Refresh Token: {refresh_token[:50]}...")
    print(f"User ID: {data['user']['id']}")
    print(f"Email: {data['user']['email']}")
else:
    print(f"\n❌ Registration failed!")
    if 'email' in response.json():
        print("Error: Email already exists")
    if 'username' in response.json():
        print("Error: Username already exists")