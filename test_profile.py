import requests
import json

def test_profile():
    # Use the access token from login
    access_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzU2ODA5MzQ3LCJpYXQiOjE3NTY4MDU3NDcsImp0aSI6IjkzMzhmMDY2MzEyNDQ0OTg5YTY4OTczZDI3NmY2MjgwIiwidXNlcl9pZCI6M30.c1bcysiFPSz2vsqOXiT_Y7jp1R5KltDlRaPF74KvLvg"
    
    url = "http://localhost:8000/api/auth/profile/"
    
    try:
        print("Testing profile endpoint...")
        print(f"URL: {url}")
        
        response = requests.get(url, headers={
            "Authorization": f"Bearer {access_token}"
        }, timeout=10)
        
        print(f"\nStatus Code: {response.status_code}")
        
        try:
            response_data = response.json()
            print(f"Response Body: {json.dumps(response_data, indent=2)}")
            
            if response.status_code == 200:
                print("\n✅ Profile retrieval successful!")
                return True
            else:
                print("\n❌ Profile retrieval failed!")
                return False
        except:
            print(f"Response Text: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False

if __name__ == "__main__":
    test_profile()