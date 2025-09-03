import requests
import json

def test_login():
    url = "http://localhost:8000/api/auth/login/"
    data = {
        "email": "john@example.com",
        "password": "SecurePass123!"
    }
    
    try:
        print("Testing login endpoint...")
        print(f"URL: {url}")
        print(f"Data: {json.dumps(data, indent=2)}")
        
        response = requests.post(url, json=data, timeout=10)
        
        print(f"\nStatus Code: {response.status_code}")
        
        try:
            response_data = response.json()
            print(f"Response Body: {json.dumps(response_data, indent=2)}")
            
            if response.status_code == 200:
                print("\n✅ Login successful!")
                return response_data.get('access'), response_data.get('refresh')
            else:
                print("\n❌ Login failed!")
                return None, None
        except:
            print(f"Response Text: {response.text}")
            return None, None
            
    except requests.exceptions.ConnectionError:
        print("❌ ERROR: Cannot connect to server. Is Django running?")
        return None, None
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return None, None

if __name__ == "__main__":
    access_token, refresh_token = test_login()
    if access_token:
        print(f"\nAccess Token: {access_token[:50]}...")
        print(f"Refresh Token: {refresh_token[:50]}...")