import requests
import sys
import json
from datetime import datetime

class AgencyAPITester:
    def __init__(self, base_url="https://modern-studio-web.preview.emergentagent.com/api"):
        self.base_url = base_url
        self.token = None
        self.tests_run = 0
        self.tests_passed = 0
        self.created_project_id = None
        self.created_testimonial_id = None
        self.created_contact_id = None

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}" if endpoint else self.base_url
        test_headers = {'Content-Type': 'application/json'}
        
        if self.token:
            test_headers['Authorization'] = f'Bearer {self.token}'
        
        if headers:
            test_headers.update(headers)

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=test_headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=test_headers)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    if isinstance(response_data, list):
                        print(f"   Response: List with {len(response_data)} items")
                    elif isinstance(response_data, dict):
                        print(f"   Response keys: {list(response_data.keys())}")
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Error: {response.text}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test root API endpoint"""
        return self.run_test("Root API", "GET", "", 200)

    def test_get_projects(self):
        """Test getting all projects"""
        return self.run_test("Get All Projects", "GET", "projects", 200)

    def test_get_featured_projects(self):
        """Test getting featured projects"""
        return self.run_test("Get Featured Projects", "GET", "projects?featured=true", 200)

    def test_get_testimonials(self):
        """Test getting all testimonials"""
        return self.run_test("Get All Testimonials", "GET", "testimonials", 200)

    def test_contact_submission(self):
        """Test contact form submission"""
        contact_data = {
            "name": f"Test User {datetime.now().strftime('%H%M%S')}",
            "email": "test@example.com",
            "company": "Test Company",
            "project_details": "This is a test project submission",
            "budget": "10k-25k"
        }
        
        success, response = self.run_test(
            "Submit Contact Form", "POST", "contact", 200, contact_data
        )
        
        if success and 'id' in response:
            self.created_contact_id = response['id']
            print(f"   Created contact ID: {self.created_contact_id}")
        
        return success

    def test_admin_login(self):
        """Test admin login"""
        login_data = {
            "email": "admin@agency.com",
            "password": "admin123"
        }
        
        success, response = self.run_test(
            "Admin Login", "POST", "admin/login", 200, login_data
        )
        
        if success and 'token' in response:
            self.token = response['token']
            print(f"   Token received: {self.token[:20]}...")
            return True
        return False

    def test_admin_dashboard(self):
        """Test admin dashboard stats"""
        return self.run_test("Admin Dashboard", "GET", "admin/dashboard", 200)

    def test_create_project(self):
        """Test creating a new project"""
        project_data = {
            "title": f"Test Project {datetime.now().strftime('%H%M%S')}",
            "description": "This is a test project created by automated testing",
            "image_url": "https://images.unsplash.com/photo-1460925895917-afdab827c52f?w=800",
            "preview_url": "https://example.com",
            "category": "Web Development",
            "technologies": ["React", "FastAPI", "MongoDB"],
            "featured": True
        }
        
        success, response = self.run_test(
            "Create Project", "POST", "admin/projects", 200, project_data
        )
        
        if success and 'id' in response:
            self.created_project_id = response['id']
            print(f"   Created project ID: {self.created_project_id}")
        
        return success

    def test_get_project_by_id(self):
        """Test getting a specific project by ID"""
        if not self.created_project_id:
            print("❌ Skipping - No project ID available")
            return False
            
        return self.run_test(
            "Get Project by ID", "GET", f"projects/{self.created_project_id}", 200
        )

    def test_update_project(self):
        """Test updating a project"""
        if not self.created_project_id:
            print("❌ Skipping - No project ID available")
            return False
            
        update_data = {
            "title": f"Updated Test Project {datetime.now().strftime('%H%M%S')}",
            "description": "This project has been updated by automated testing",
            "image_url": "https://images.unsplash.com/photo-1460925895917-afdab827c52f?w=800",
            "preview_url": "https://example.com",
            "category": "Mobile Development",
            "technologies": ["React Native", "Node.js"],
            "featured": False
        }
        
        return self.run_test(
            "Update Project", "PUT", f"admin/projects/{self.created_project_id}", 200, update_data
        )

    def test_create_testimonial(self):
        """Test creating a new testimonial"""
        testimonial_data = {
            "client_name": f"Test Client {datetime.now().strftime('%H%M%S')}",
            "client_photo": "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150",
            "company": "Test Company Inc.",
            "text": "This is a test testimonial created by automated testing. The service was excellent!",
            "rating": 5
        }
        
        success, response = self.run_test(
            "Create Testimonial", "POST", "admin/testimonials", 200, testimonial_data
        )
        
        if success and 'id' in response:
            self.created_testimonial_id = response['id']
            print(f"   Created testimonial ID: {self.created_testimonial_id}")
        
        return success

    def test_update_testimonial(self):
        """Test updating a testimonial"""
        if not self.created_testimonial_id:
            print("❌ Skipping - No testimonial ID available")
            return False
            
        update_data = {
            "client_name": f"Updated Test Client {datetime.now().strftime('%H%M%S')}",
            "client_photo": "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150",
            "company": "Updated Test Company Inc.",
            "text": "This testimonial has been updated by automated testing. Still excellent!",
            "rating": 4
        }
        
        return self.run_test(
            "Update Testimonial", "PUT", f"admin/testimonials/{self.created_testimonial_id}", 200, update_data
        )

    def test_get_admin_contacts(self):
        """Test getting all contacts (admin only)"""
        return self.run_test("Get Admin Contacts", "GET", "admin/contacts", 200)

    def test_mark_contact_read(self):
        """Test marking a contact as read"""
        if not self.created_contact_id:
            print("❌ Skipping - No contact ID available")
            return False
            
        return self.run_test(
            "Mark Contact as Read", "PUT", f"admin/contacts/{self.created_contact_id}/read", 200, {}
        )

    def test_delete_project(self):
        """Test deleting a project"""
        if not self.created_project_id:
            print("❌ Skipping - No project ID available")
            return False
            
        return self.run_test(
            "Delete Project", "DELETE", f"admin/projects/{self.created_project_id}", 200
        )

    def test_delete_testimonial(self):
        """Test deleting a testimonial"""
        if not self.created_testimonial_id:
            print("❌ Skipping - No testimonial ID available")
            return False
            
        return self.run_test(
            "Delete Testimonial", "DELETE", f"admin/testimonials/{self.created_testimonial_id}", 200
        )

def main():
    print("🚀 Starting Agency Website API Testing...")
    print("=" * 60)
    
    tester = AgencyAPITester()
    
    # Test public endpoints first
    print("\n📋 TESTING PUBLIC ENDPOINTS")
    print("-" * 40)
    
    tester.test_root_endpoint()
    tester.test_get_projects()
    tester.test_get_featured_projects()
    tester.test_get_testimonials()
    tester.test_contact_submission()
    
    # Test admin authentication
    print("\n🔐 TESTING ADMIN AUTHENTICATION")
    print("-" * 40)
    
    if not tester.test_admin_login():
        print("❌ Admin login failed, skipping admin tests")
        print(f"\n📊 Final Results: {tester.tests_passed}/{tester.tests_run} tests passed")
        return 1
    
    # Test admin endpoints
    print("\n⚙️  TESTING ADMIN ENDPOINTS")
    print("-" * 40)
    
    tester.test_admin_dashboard()
    tester.test_get_admin_contacts()
    
    # Test CRUD operations
    print("\n📝 TESTING CRUD OPERATIONS")
    print("-" * 40)
    
    # Projects CRUD
    tester.test_create_project()
    tester.test_get_project_by_id()
    tester.test_update_project()
    
    # Testimonials CRUD
    tester.test_create_testimonial()
    tester.test_update_testimonial()
    
    # Contact management
    tester.test_mark_contact_read()
    
    # Cleanup - delete created items
    print("\n🧹 CLEANUP - DELETING TEST DATA")
    print("-" * 40)
    
    tester.test_delete_project()
    tester.test_delete_testimonial()
    
    # Final results
    print("\n" + "=" * 60)
    print(f"📊 FINAL RESULTS: {tester.tests_passed}/{tester.tests_run} tests passed")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All tests passed! Backend API is working correctly.")
        return 0
    else:
        failed_tests = tester.tests_run - tester.tests_passed
        print(f"⚠️  {failed_tests} test(s) failed. Please check the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())