#!/usr/bin/env python3

import requests
import json
from datetime import datetime, timedelta

# Configuration
BASE_URL = 'http://localhost:8001/api/auth'
HEADERS = {'Content-Type': 'application/json'}

class EventAPITester:
    def __init__(self):
        self.access_token = None
        self.refresh_token = None
        self.user_id = None
        self.category_id = None
        self.event_slug = None
        self.registration_id = None

    def print_response(self, response, title):
        print(f"\n{'='*50}")
        print(f"{title}")
        print(f"{'='*50}")
        print(f"Status: {response.status_code}")
        try:
            data = response.json()
            print(f"Response: {json.dumps(data, indent=2)}")
        except:
            print(f"Response: {response.text}")
        print()

    def test_user_registration(self):
        """Test user registration to get authentication token"""
        print("TESTING USER REGISTRATION")
        
        test_data = {
            "username": f"eventuser_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "email": f"eventuser_{datetime.now().strftime('%Y%m%d%H%M%S')}@example.com",
            "password": "TestPass123!",
            "password_confirm": "TestPass123!",
            "first_name": "Event",
            "last_name": "User"
        }
        
        try:
            response = requests.post(f'{BASE_URL}/register/', json=test_data, headers=HEADERS)
            self.print_response(response, "USER REGISTRATION")
            
            if response.status_code == 201:
                data = response.json()
                self.access_token = data.get('access')
                self.refresh_token = data.get('refresh')
                self.user_id = data.get('user', {}).get('id')
                print(f"Registration successful! User ID: {self.user_id}")
                return True
            else:
                print("Registration failed!")
                return False
        except Exception as e:
            print(f"Registration error: {e}")
            return False

    def get_auth_headers(self):
        """Get headers with authentication token"""
        if self.access_token:
            return {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {self.access_token}'
            }
        return HEADERS

    def test_event_categories(self):
        """Test event category creation and listing"""
        print("TESTING EVENT CATEGORIES")
        
        # Test listing categories (should be empty initially)
        try:
            response = requests.get(f'{BASE_URL}/event-categories/', headers=HEADERS)
            self.print_response(response, "LIST EVENT CATEGORIES (Initial)")
        except Exception as e:
            print(f"Error listing categories: {e}")

        # Test creating a category
        category_data = {
            "name": "Technology Conference",
            "description": "Tech events and conferences",
            "color": "#007bff"
        }
        
        try:
            response = requests.post(f'{BASE_URL}/event-categories/', 
                                   json=category_data, headers=self.get_auth_headers())
            self.print_response(response, "CREATE EVENT CATEGORY")
            
            if response.status_code == 201:
                data = response.json()
                self.category_id = data.get('id')
                print(f"Category created successfully! ID: {self.category_id}")
                return True
            else:
                print("Category creation failed!")
                return False
        except Exception as e:
            print(f"Category creation error: {e}")
            return False

    def test_event_creation(self):
        """Test event creation"""
        print("TESTING EVENT CREATION")
        
        if not self.category_id:
            print("No category available for event creation")
            return False
        
        # Create event data
        start_date = (datetime.now() + timedelta(days=30)).isoformat()
        end_date = (datetime.now() + timedelta(days=30, hours=3)).isoformat()
        registration_deadline = (datetime.now() + timedelta(days=25)).isoformat()
        
        event_data = {
            "title": "Django Event Management Workshop",
            "description": "Learn how to build event management systems with Django",
            "short_description": "Django workshop for beginners and intermediates",
            "category": self.category_id,
            "event_type": "free",
            "start_date": start_date,
            "end_date": end_date,
            "registration_deadline": registration_deadline,
            "location": "New York, NY",
            "venue": "Tech Conference Center",
            "address": "123 Tech Street, New York, NY 10001",
            "max_attendees": 50,
            "min_attendees": 5,
            "requirements": "Bring your laptop",
            "what_to_bring": "Laptop, notebook, pen",
            "is_online": False,
            "status": "published",
            "is_featured": True,
            "allow_waitlist": True,
            "tags_list": ["django", "python", "workshop", "technology"]
        }
        
        try:
            response = requests.post(f'{BASE_URL}/events/', 
                                   json=event_data, headers=self.get_auth_headers())
            self.print_response(response, "CREATE EVENT")
            
            if response.status_code == 201:
                data = response.json()
                self.event_slug = data.get('slug')
                print(f"Event created successfully! Slug: {self.event_slug}")
                return True
            else:
                print("Event creation failed!")
                return False
        except Exception as e:
            print(f"Event creation error: {e}")
            return False

    def test_event_listing_and_filtering(self):
        """Test event listing and filtering"""
        print("TESTING EVENT LISTING AND FILTERING")
        
        # Test basic listing
        try:
            response = requests.get(f'{BASE_URL}/events/', headers=HEADERS)
            self.print_response(response, "LIST ALL EVENTS")
        except Exception as e:
            print(f"Error listing events: {e}")

        # Test filtering by category
        if self.category_id:
            try:
                response = requests.get(f'{BASE_URL}/events/?category={self.category_id}', headers=HEADERS)
                self.print_response(response, "FILTER EVENTS BY CATEGORY")
            except Exception as e:
                print(f"Error filtering by category: {e}")

        # Test filtering by type
        try:
            response = requests.get(f'{BASE_URL}/events/?type=free', headers=HEADERS)
            self.print_response(response, "FILTER EVENTS BY TYPE")
        except Exception as e:
            print(f"Error filtering by type: {e}")

        # Test search
        try:
            response = requests.get(f'{BASE_URL}/events/?search=Django', headers=HEADERS)
            self.print_response(response, "SEARCH EVENTS")
        except Exception as e:
            print(f"Error searching events: {e}")

    def test_event_detail(self):
        """Test event detail view"""
        print("TESTING EVENT DETAIL")
        
        if not self.event_slug:
            print("No event available for detail test")
            return False
        
        try:
            response = requests.get(f'{BASE_URL}/events/{self.event_slug}/', headers=HEADERS)
            self.print_response(response, "EVENT DETAIL")
            
            if response.status_code == 200:
                print("Event detail retrieved successfully!")
                return True
            else:
                print("Event detail retrieval failed!")
                return False
        except Exception as e:
            print(f"Event detail error: {e}")
            return False

    def test_event_registration(self):
        """Test event registration"""
        print("TESTING EVENT REGISTRATION")
        
        if not self.event_slug:
            print("No event available for registration")
            return False
        
        registration_data = {
            "notes": "Looking forward to this workshop!",
            "special_requirements": "Vegetarian meal preference"
        }
        
        try:
            response = requests.post(f'{BASE_URL}/events/{self.event_slug}/register/', 
                                   json=registration_data, headers=self.get_auth_headers())
            self.print_response(response, "EVENT REGISTRATION")
            
            if response.status_code == 201:
                data = response.json()
                self.registration_id = data.get('registration', {}).get('id')
                print(f"Event registration successful! ID: {self.registration_id}")
                return True
            else:
                print("Event registration failed!")
                return False
        except Exception as e:
            print(f"Event registration error: {e}")
            return False

    def test_my_registrations(self):
        """Test viewing my registrations"""
        print("TESTING MY REGISTRATIONS")
        
        try:
            response = requests.get(f'{BASE_URL}/my-registrations/', headers=self.get_auth_headers())
            self.print_response(response, "MY REGISTRATIONS")
            
            if response.status_code == 200:
                print("My registrations retrieved successfully!")
                return True
            else:
                print("My registrations retrieval failed!")
                return False
        except Exception as e:
            print(f"My registrations error: {e}")
            return False

    def test_my_events(self):
        """Test viewing my organized events"""
        print("TESTING MY EVENTS")
        
        try:
            response = requests.get(f'{BASE_URL}/my-events/', headers=self.get_auth_headers())
            self.print_response(response, "MY EVENTS")
            
            if response.status_code == 200:
                print("My events retrieved successfully!")
                return True
            else:
                print("My events retrieval failed!")
                return False
        except Exception as e:
            print(f"My events error: {e}")
            return False

    def test_event_attendees(self):
        """Test viewing event attendees (organizer only)"""
        print("TESTING EVENT ATTENDEES")
        
        if not self.event_slug:
            print("No event available for attendees test")
            return False
        
        try:
            response = requests.get(f'{BASE_URL}/events/{self.event_slug}/attendees/', 
                                  headers=self.get_auth_headers())
            self.print_response(response, "EVENT ATTENDEES")
            
            if response.status_code == 200:
                print("Event attendees retrieved successfully!")
                return True
            else:
                print("Event attendees retrieval failed!")
                return False
        except Exception as e:
            print(f"Event attendees error: {e}")
            return False

    def test_event_stats(self):
        """Test event statistics"""
        print("TESTING EVENT STATISTICS")
        
        try:
            response = requests.get(f'{BASE_URL}/events/stats/', headers=HEADERS)
            self.print_response(response, "EVENT STATISTICS")
            
            if response.status_code == 200:
                print("Event statistics retrieved successfully!")
                return True
            else:
                print("Event statistics retrieval failed!")
                return False
        except Exception as e:
            print(f"Event statistics error: {e}")
            return False

    def run_all_tests(self):
        """Run all event API tests"""
        print("STARTING EVENT API TESTS")
        print("="*80)
        
        tests = [
            ("User Registration", self.test_user_registration),
            ("Event Categories", self.test_event_categories),
            ("Event Creation", self.test_event_creation),
            ("Event Listing & Filtering", self.test_event_listing_and_filtering),
            ("Event Detail", self.test_event_detail),
            ("Event Registration", self.test_event_registration),
            ("My Registrations", self.test_my_registrations),
            ("My Events", self.test_my_events),
            ("Event Attendees", self.test_event_attendees),
            ("Event Statistics", self.test_event_stats),
        ]
        
        passed = 0
        total = len(tests)
        
        for test_name, test_func in tests:
            print(f"\nRunning: {test_name}")
            try:
                if test_func():
                    passed += 1
                    print(f"{test_name} - PASSED")
                else:
                    print(f"{test_name} - FAILED")
            except Exception as e:
                print(f"{test_name} - ERROR: {e}")
        
        # Final Summary
        print("\n" + "="*80)
        print("TEST SUMMARY")
        print("="*80)
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        
        if passed == total:
            print("\nALL TESTS PASSED! Event API is working correctly!")
        else:
            print(f"\n{total - passed} tests failed. Please check the implementation.")


if __name__ == "__main__":
    print("Event Management API Testing Tool")
    print("Make sure your Django server is running on http://localhost:8000")
    print("="*80)
    
    tester = EventAPITester()
    tester.run_all_tests()