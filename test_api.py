#!/usr/bin/env python3
"""
Simple test script for the Smart Content Moderator API
Run this after starting the application with docker-compose
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_health():
    """Test the health endpoint"""
    print("🔍 Testing health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"✅ Health check: {response.status_code} - {response.json()}")
        return True
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_text_moderation():
    """Test text moderation endpoint"""
    print("\n🔍 Testing text moderation...")
    try:
        data = {
            "user_email": "test@example.com",
            "text": "This is a test message for content moderation."
        }
        response = requests.post(
            f"{BASE_URL}/api/v1/moderate/text",
            json=data
        )
        print(f"✅ Text moderation: {response.status_code}")
        result = response.json()
        print(f"   Task ID: {result.get('task_id')}")
        print(f"   Status: {result.get('status')}")
        return result.get('task_id')
    except Exception as e:
        print(f"❌ Text moderation failed: {e}")
        return None

def test_image_moderation():
    """Test image moderation endpoint"""
    print("\n🔍 Testing image moderation...")
    try:
        # Create a simple test image (1x1 pixel)
        from PIL import Image
        import io
        
        # Create a minimal test image
        img = Image.new('RGB', (1, 1), color='red')
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='JPEG')
        img_bytes.seek(0)
        
        files = {
            'image': ('test.jpg', img_bytes, 'image/jpeg')
        }
        data = {
            'user_email': 'test@example.com'
        }
        
        response = requests.post(
            f"{BASE_URL}/api/v1/moderate/image",
            files=files,
            data=data
        )
        print(f"✅ Image moderation: {response.status_code}")
        result = response.json()
        print(f"   Task ID: {result.get('task_id')}")
        print(f"   Status: {result.get('status')}")
        return result.get('task_id')
    except Exception as e:
        print(f"❌ Image moderation failed: {e}")
        return None

def test_analytics():
    """Test analytics endpoint"""
    print("\n🔍 Testing analytics endpoint...")
    try:
        response = requests.get(
            f"{BASE_URL}/api/v1/analytics/summary",
            params={"user_email": "test@example.com"}
        )
        print(f"✅ Analytics: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"   Total requests: {result.get('total_requests')}")
        return True
    except Exception as e:
        print(f"❌ Analytics failed: {e}")
        return False

def test_moderation_status(task_id):
    """Test moderation status endpoint"""
    if not task_id:
        return
    
    print(f"\n🔍 Testing moderation status for task {task_id}...")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/moderate/status/{task_id}")
        print(f"✅ Status check: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"   Content type: {result.get('content_type')}")
            if result.get('result'):
                print(f"   Classification: {result['result'].get('classification')}")
                print(f"   Confidence: {result['result'].get('confidence_score')}")
            else:
                print("   Result: Still processing...")
        return True
    except Exception as e:
        print(f"❌ Status check failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting Smart Content Moderator API Tests")
    print("=" * 50)
    
    # Test health endpoint
    if not test_health():
        print("❌ Application is not healthy. Please check if it's running.")
        return
    
    # Test text moderation
    text_task_id = test_text_moderation()
    
    # Test image moderation
    image_task_id = test_image_moderation()
    
    # Test analytics
    test_analytics()
    
    # Wait a bit for background processing
    if text_task_id or image_task_id:
        print("\n⏳ Waiting for background processing...")
        time.sleep(5)
        
        # Test status endpoints
        if text_task_id:
            test_moderation_status(text_task_id)
        if image_task_id:
            test_moderation_status(image_task_id)
    
    print("\n" + "=" * 50)
    print("✅ All tests completed!")
    print("\n📚 API Documentation available at:")
    print(f"   Swagger UI: {BASE_URL}/docs")
    print(f"   ReDoc: {BASE_URL}/redoc")

if __name__ == "__main__":
    main()
