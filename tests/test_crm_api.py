"""
CRM API Tests for Gritbyte Labs
Tests: Authentication, Leads CRUD, Team Management, Blog CRUD
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://founder-partner.preview.emergentagent.com')

# Test credentials
ADMIN_EMAIL = "pramod.np@gritbyte.com"
ADMIN_PASSWORD = "Gritbyte@2024!"


class TestHealthAndAuth:
    """Health check and authentication tests"""
    
    def test_health_check(self):
        """Test API health endpoint"""
        response = requests.get(f"{BASE_URL}/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
    
    def test_root_endpoint(self):
        """Test API root endpoint"""
        response = requests.get(f"{BASE_URL}/api/")
        assert response.status_code == 200
        data = response.json()
        assert "Gritbyte Labs API" in data["message"]
    
    def test_login_success(self):
        """Test admin login with valid credentials"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert len(data["access_token"]) > 0
    
    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "wrong@example.com",
            "password": "wrongpassword"
        })
        assert response.status_code == 401
        data = response.json()
        assert "detail" in data
    
    def test_login_invalid_password(self):
        """Test login with valid email but wrong password"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL,
            "password": "wrongpassword"
        })
        assert response.status_code == 401
    
    def test_get_current_user(self):
        """Test getting current user profile"""
        # First login
        login_response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD
        })
        token = login_response.json()["access_token"]
        
        # Get current user
        response = requests.get(f"{BASE_URL}/api/auth/me", headers={
            "Authorization": f"Bearer {token}"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == ADMIN_EMAIL
        assert data["name"] == "Pramod NP"
        assert data["role"] == "admin"
        assert data["is_active"] == True
    
    def test_unauthorized_access(self):
        """Test accessing protected endpoint without token"""
        response = requests.get(f"{BASE_URL}/api/auth/me")
        assert response.status_code in [401, 403]


class TestLeadsAPI:
    """Lead management API tests"""
    
    @pytest.fixture
    def auth_token(self):
        """Get authentication token"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD
        })
        return response.json()["access_token"]
    
    def test_create_lead_public(self):
        """Test creating a lead via public contact form (no auth required)"""
        lead_data = {
            "name": "TEST_John Doe",
            "email": "TEST_john@teststartup.com",
            "phone": "+1-555-123-4567",
            "company": "Test Startup Inc",
            "stage": "idea",
            "budget": "10-25k",
            "timeline": "1-2-weeks",
            "message": "We need help building our MVP",
            "how_can_help": "Product development and validation"
        }
        response = requests.post(f"{BASE_URL}/api/leads", json=lead_data)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == lead_data["name"]
        assert data["email"] == lead_data["email"]
        assert data["phone"] == lead_data["phone"]
        assert data["company"] == lead_data["company"]
        assert data["status"] == "new"
        assert "id" in data
        return data["id"]
    
    def test_list_leads_requires_auth(self):
        """Test that listing leads requires authentication"""
        response = requests.get(f"{BASE_URL}/api/leads")
        assert response.status_code in [401, 403]
    
    def test_list_leads(self, auth_token):
        """Test listing all leads"""
        response = requests.get(f"{BASE_URL}/api/leads", headers={
            "Authorization": f"Bearer {auth_token}"
        })
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_lead_stats(self, auth_token):
        """Test getting lead statistics"""
        response = requests.get(f"{BASE_URL}/api/leads/stats", headers={
            "Authorization": f"Bearer {auth_token}"
        })
        assert response.status_code == 200
        data = response.json()
        assert "total" in data
        assert "new" in data
        assert "contacted" in data
        assert "qualified" in data
        assert "converted" in data
        assert "not_a_fit" in data
        assert "conversion_rate" in data
    
    def test_create_and_get_lead(self, auth_token):
        """Test creating a lead and then fetching it"""
        # Create lead
        lead_data = {
            "name": "TEST_Jane Smith",
            "email": "TEST_jane@example.com",
            "phone": "+1-555-987-6543",
            "company": "Jane's Startup",
            "message": "Looking for technical co-founder"
        }
        create_response = requests.post(f"{BASE_URL}/api/leads", json=lead_data)
        assert create_response.status_code == 200
        created_lead = create_response.json()
        lead_id = created_lead["id"]
        
        # Get lead by ID
        get_response = requests.get(f"{BASE_URL}/api/leads/{lead_id}", headers={
            "Authorization": f"Bearer {auth_token}"
        })
        assert get_response.status_code == 200
        fetched_lead = get_response.json()
        assert fetched_lead["id"] == lead_id
        assert fetched_lead["name"] == lead_data["name"]
        assert fetched_lead["email"] == lead_data["email"]
        assert fetched_lead["phone"] == lead_data["phone"]
    
    def test_update_lead_status(self, auth_token):
        """Test updating a lead's status"""
        # Create lead first
        lead_data = {
            "name": "TEST_Update Test",
            "email": "TEST_update@example.com",
            "message": "Test update"
        }
        create_response = requests.post(f"{BASE_URL}/api/leads", json=lead_data)
        lead_id = create_response.json()["id"]
        
        # Update status
        update_response = requests.put(f"{BASE_URL}/api/leads/{lead_id}", 
            headers={"Authorization": f"Bearer {auth_token}"},
            json={"status": "contacted", "notes": "Called and discussed requirements"}
        )
        assert update_response.status_code == 200
        updated_lead = update_response.json()
        assert updated_lead["status"] == "contacted"
        assert updated_lead["notes"] == "Called and discussed requirements"
        
        # Verify with GET
        get_response = requests.get(f"{BASE_URL}/api/leads/{lead_id}", headers={
            "Authorization": f"Bearer {auth_token}"
        })
        assert get_response.json()["status"] == "contacted"
    
    def test_delete_lead(self, auth_token):
        """Test deleting a lead"""
        # Create lead first
        lead_data = {
            "name": "TEST_Delete Test",
            "email": "TEST_delete@example.com",
            "message": "Test delete"
        }
        create_response = requests.post(f"{BASE_URL}/api/leads", json=lead_data)
        lead_id = create_response.json()["id"]
        
        # Delete lead
        delete_response = requests.delete(f"{BASE_URL}/api/leads/{lead_id}", headers={
            "Authorization": f"Bearer {auth_token}"
        })
        assert delete_response.status_code == 200
        
        # Verify deletion
        get_response = requests.get(f"{BASE_URL}/api/leads/{lead_id}", headers={
            "Authorization": f"Bearer {auth_token}"
        })
        assert get_response.status_code == 404
    
    def test_filter_leads_by_status(self, auth_token):
        """Test filtering leads by status"""
        response = requests.get(f"{BASE_URL}/api/leads?status=new", headers={
            "Authorization": f"Bearer {auth_token}"
        })
        assert response.status_code == 200
        data = response.json()
        # All returned leads should have status "new"
        for lead in data:
            assert lead["status"] == "new"
    
    def test_search_leads(self, auth_token):
        """Test searching leads"""
        # Create a lead with unique name
        lead_data = {
            "name": "TEST_UniqueSearchName123",
            "email": "TEST_unique@search.com",
            "message": "Search test"
        }
        requests.post(f"{BASE_URL}/api/leads", json=lead_data)
        
        # Search for it
        response = requests.get(f"{BASE_URL}/api/leads?search=UniqueSearchName123", headers={
            "Authorization": f"Bearer {auth_token}"
        })
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any("UniqueSearchName123" in lead["name"] for lead in data)


class TestTeamManagement:
    """Team management API tests"""
    
    @pytest.fixture
    def auth_token(self):
        """Get authentication token"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD
        })
        return response.json()["access_token"]
    
    def test_list_users(self, auth_token):
        """Test listing all users"""
        response = requests.get(f"{BASE_URL}/api/auth/users", headers={
            "Authorization": f"Bearer {auth_token}"
        })
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        # Should have at least the admin user
        assert len(data) >= 1
        # Check admin user exists
        admin_user = next((u for u in data if u["email"] == ADMIN_EMAIL), None)
        assert admin_user is not None
        assert admin_user["role"] == "admin"
    
    def test_invite_user(self, auth_token):
        """Test inviting a new team member"""
        import uuid
        unique_email = f"TEST_invite_{uuid.uuid4().hex[:8]}@example.com"
        
        response = requests.post(f"{BASE_URL}/api/auth/invite", 
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "name": "TEST_New Member",
                "email": unique_email,
                "role": "member"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "temporary_password" in data
        assert data["email"] == unique_email
        assert len(data["temporary_password"]) >= 8
    
    def test_invite_duplicate_user(self, auth_token):
        """Test inviting a user with existing email fails"""
        response = requests.post(f"{BASE_URL}/api/auth/invite", 
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "name": "Duplicate User",
                "email": ADMIN_EMAIL,  # Already exists
                "role": "member"
            }
        )
        assert response.status_code == 400
        data = response.json()
        assert "already exists" in data["detail"].lower()
    
    def test_change_password(self, auth_token):
        """Test changing password"""
        # This test would change the admin password, so we'll test with wrong current password
        response = requests.put(f"{BASE_URL}/api/auth/me/password",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "current_password": "wrongpassword",
                "new_password": "NewPassword123!"
            }
        )
        assert response.status_code == 400
        data = response.json()
        assert "incorrect" in data["detail"].lower()


class TestBlogAPI:
    """Blog management API tests"""
    
    @pytest.fixture
    def auth_token(self):
        """Get authentication token"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD
        })
        return response.json()["access_token"]
    
    def test_create_blog_draft(self, auth_token):
        """Test creating a blog post as draft"""
        blog_data = {
            "title": "TEST_Blog Post Title",
            "excerpt": "This is a test blog post excerpt",
            "content": "<p>This is the full content of the test blog post. It has multiple paragraphs.</p><p>Second paragraph here.</p>",
            "category": "validation",
            "status": "draft"
        }
        response = requests.post(f"{BASE_URL}/api/blogs",
            headers={"Authorization": f"Bearer {auth_token}"},
            json=blog_data
        )
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == blog_data["title"]
        assert data["excerpt"] == blog_data["excerpt"]
        assert data["status"] == "draft"
        assert data["category"] == "validation"
        assert "id" in data
        assert "author_name" in data
        assert data["read_time"] is not None
        return data["id"]
    
    def test_list_blogs_admin(self, auth_token):
        """Test listing all blogs (admin)"""
        response = requests.get(f"{BASE_URL}/api/blogs",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_list_public_blogs(self):
        """Test listing public blogs (no auth required)"""
        response = requests.get(f"{BASE_URL}/api/blogs/public")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        # All returned blogs should be published
        for blog in data:
            assert blog["status"] == "published"
    
    def test_create_and_publish_blog(self, auth_token):
        """Test creating and publishing a blog"""
        # Create draft
        blog_data = {
            "title": "TEST_Publish Test Blog",
            "excerpt": "Test excerpt for publishing",
            "content": "<p>Content for publish test</p>",
            "category": "product",
            "status": "draft"
        }
        create_response = requests.post(f"{BASE_URL}/api/blogs",
            headers={"Authorization": f"Bearer {auth_token}"},
            json=blog_data
        )
        blog_id = create_response.json()["id"]
        
        # Publish
        publish_response = requests.post(f"{BASE_URL}/api/blogs/{blog_id}/publish",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert publish_response.status_code == 200
        published_blog = publish_response.json()
        assert published_blog["status"] == "published"
        assert published_blog["published_at"] is not None
        
        # Verify it appears in public list
        public_response = requests.get(f"{BASE_URL}/api/blogs/public")
        public_blogs = public_response.json()
        assert any(b["id"] == blog_id for b in public_blogs)
    
    def test_update_blog(self, auth_token):
        """Test updating a blog post"""
        # Create blog
        blog_data = {
            "title": "TEST_Update Blog",
            "excerpt": "Original excerpt",
            "content": "<p>Original content</p>",
            "category": "founder"
        }
        create_response = requests.post(f"{BASE_URL}/api/blogs",
            headers={"Authorization": f"Bearer {auth_token}"},
            json=blog_data
        )
        blog_id = create_response.json()["id"]
        
        # Update
        update_response = requests.put(f"{BASE_URL}/api/blogs/{blog_id}",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "title": "TEST_Updated Blog Title",
                "excerpt": "Updated excerpt"
            }
        )
        assert update_response.status_code == 200
        updated_blog = update_response.json()
        assert updated_blog["title"] == "TEST_Updated Blog Title"
        assert updated_blog["excerpt"] == "Updated excerpt"
    
    def test_unpublish_blog(self, auth_token):
        """Test unpublishing a blog"""
        # Create and publish
        blog_data = {
            "title": "TEST_Unpublish Test",
            "excerpt": "Test excerpt",
            "content": "<p>Content</p>",
            "category": "scaling",
            "status": "published"
        }
        create_response = requests.post(f"{BASE_URL}/api/blogs",
            headers={"Authorization": f"Bearer {auth_token}"},
            json=blog_data
        )
        blog_id = create_response.json()["id"]
        
        # Publish first
        requests.post(f"{BASE_URL}/api/blogs/{blog_id}/publish",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        
        # Unpublish
        unpublish_response = requests.post(f"{BASE_URL}/api/blogs/{blog_id}/unpublish",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert unpublish_response.status_code == 200
        unpublished_blog = unpublish_response.json()
        assert unpublished_blog["status"] == "draft"
    
    def test_delete_blog(self, auth_token):
        """Test deleting a blog"""
        # Create blog
        blog_data = {
            "title": "TEST_Delete Blog",
            "excerpt": "To be deleted",
            "content": "<p>Delete me</p>",
            "category": "validation"
        }
        create_response = requests.post(f"{BASE_URL}/api/blogs",
            headers={"Authorization": f"Bearer {auth_token}"},
            json=blog_data
        )
        blog_id = create_response.json()["id"]
        
        # Delete
        delete_response = requests.delete(f"{BASE_URL}/api/blogs/{blog_id}",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert delete_response.status_code == 200
        
        # Verify deletion
        get_response = requests.get(f"{BASE_URL}/api/blogs/{blog_id}",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert get_response.status_code == 404
    
    def test_get_public_blog_by_id(self, auth_token):
        """Test getting a published blog by ID (public)"""
        # Create and publish a blog
        blog_data = {
            "title": "TEST_Public Blog",
            "excerpt": "Public excerpt",
            "content": "<p>Public content</p>",
            "category": "product"
        }
        create_response = requests.post(f"{BASE_URL}/api/blogs",
            headers={"Authorization": f"Bearer {auth_token}"},
            json=blog_data
        )
        blog_id = create_response.json()["id"]
        
        # Publish
        requests.post(f"{BASE_URL}/api/blogs/{blog_id}/publish",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        
        # Get public blog
        public_response = requests.get(f"{BASE_URL}/api/blogs/public/{blog_id}")
        assert public_response.status_code == 200
        public_blog = public_response.json()
        assert public_blog["id"] == blog_id
        assert public_blog["status"] == "published"


# Cleanup fixture to remove test data
@pytest.fixture(scope="session", autouse=True)
def cleanup_test_data():
    """Cleanup TEST_ prefixed data after all tests"""
    yield
    # Get token
    login_response = requests.post(f"{BASE_URL}/api/auth/login", json={
        "email": ADMIN_EMAIL,
        "password": ADMIN_PASSWORD
    })
    if login_response.status_code != 200:
        return
    
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Clean up test leads
    leads_response = requests.get(f"{BASE_URL}/api/leads?limit=100", headers=headers)
    if leads_response.status_code == 200:
        for lead in leads_response.json():
            if lead.get("name", "").startswith("TEST_") or lead.get("email", "").startswith("TEST_"):
                requests.delete(f"{BASE_URL}/api/leads/{lead['id']}", headers=headers)
    
    # Clean up test blogs
    blogs_response = requests.get(f"{BASE_URL}/api/blogs?limit=100", headers=headers)
    if blogs_response.status_code == 200:
        for blog in blogs_response.json():
            if blog.get("title", "").startswith("TEST_"):
                requests.delete(f"{BASE_URL}/api/blogs/{blog['id']}", headers=headers)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
