#!/usr/bin/env python3
"""
اختبار بسيط لمشكلة مزامنة المنشورات
Simple test for posts synchronization issue
"""

import requests
import json
from pathlib import Path

# قراءة URL من ملف البيئة
def get_backend_url():
    frontend_env_path = Path("/app/frontend/.env")
    if frontend_env_path.exists():
        with open(frontend_env_path, 'r') as f:
            for line in f:
                if line.startswith('REACT_APP_BACKEND_URL='):
                    return line.split('=', 1)[1].strip()
    return "http://localhost:8001"

BASE_URL = get_backend_url()
API_URL = f"{BASE_URL}/api"

print(f"🔗 Testing Backend URL: {API_URL}")
print("🚨 URGENT: Simple Posts Synchronization Test")
print("="*80)

def test_api_call(method, endpoint, headers=None, json_data=None):
    """مساعد لاستدعاء API مع معالجة الأخطاء"""
    try:
        url = f"{API_URL}{endpoint}"
        response = requests.request(method, url, headers=headers, json=json_data, timeout=30)
        return response
    except requests.exceptions.RequestException as e:
        print(f"❌ خطأ في الاتصال مع {url}: {str(e)}")
        return None

def login_user(email, password):
    """تسجيل دخول المستخدم"""
    print(f"\n🔑 محاولة تسجيل دخول: {email}")
    
    login_data = {"email": email, "password": password}
    response = test_api_call("POST", "/auth/login", json_data=login_data)
    
    if response and response.status_code == 200:
        login_response = response.json()
        token = login_response["access_token"]
        user_info = login_response["user"]
        print(f"   ✅ تم تسجيل الدخول بنجاح")
        print(f"   📋 الاسم: {user_info.get('name', 'غير محدد')}")
        print(f"   📋 الدور: {user_info.get('role')}")
        print(f"   📋 حالة الموافقة: {user_info.get('approval_status')}")
        print(f"   📋 معرف المستخدم: {user_info.get('id')}")
        return token, user_info
    else:
        print(f"   ❌ فشل تسجيل الدخول: Status {response.status_code if response else 'No response'}")
        if response:
            try:
                error_detail = response.json().get("detail", "خطأ غير محدد")
                print(f"   📝 تفاصيل الخطأ: {error_detail}")
            except:
                print(f"   📝 نص الاستجابة: {response.text[:200]}")
        return None, None

def create_post(token, title, body):
    """إنشاء منشور"""
    headers = {"Authorization": f"Bearer {token}"}
    post_data = {
        "title": title,
        "body_markdown": body,
        "post_type": "post",
        "visibility": "members"
    }
    
    response = test_api_call("POST", "/posts", headers=headers, json_data=post_data)
    if response and response.status_code == 200:
        post_info = response.json()
        print(f"   ✅ تم إنشاء المنشور: {post_info['id']}")
        return post_info["id"]
    else:
        print(f"   ❌ فشل إنشاء المنشور: Status {response.status_code if response else 'No response'}")
        if response:
            try:
                error_detail = response.json().get("detail", "خطأ غير محدد")
                print(f"   📝 تفاصيل الخطأ: {error_detail}")
            except:
                print(f"   📝 نص الاستجابة: {response.text[:200]}")
        return None

def get_all_posts(token=None):
    """جلب جميع المنشورات"""
    headers = {"Authorization": f"Bearer {token}"} if token else None
    
    response = test_api_call("GET", "/posts", headers=headers)
    if response and response.status_code == 200:
        posts = response.json()
        return posts
    else:
        print(f"   ❌ فشل جلب المنشورات: Status {response.status_code if response else 'No response'}")
        return []

def main():
    print("\n🚀 بدء الاختبار البسيط...")
    
    # Step 1: Login as admin
    print("\n" + "="*60)
    print("👑 Step 1: Login as Admin")
    print("="*60)
    
    admin_token, admin_info = login_user("admin@test.com", "admin123")
    if not admin_token:
        print("❌ فشل تسجيل دخول الأدمن - إنهاء الاختبار")
        return
    
    # Step 2: Create admin post
    print("\n" + "="*60)
    print("📝 Step 2: Create Admin Post")
    print("="*60)
    
    print("📝 إنشاء منشور من الأدمن...")
    admin_post_id = create_post(admin_token, "منشور من الأدمن", "منشور من الأدمن")
    
    if not admin_post_id:
        print("❌ فشل إنشاء منشور الأدمن")
        return
    
    # Step 3: Get all posts as admin
    print("\n" + "="*60)
    print("📋 Step 3: Get All Posts as Admin")
    print("="*60)
    
    print("📋 جلب جميع المنشورات كـ admin...")
    admin_posts = get_all_posts(admin_token)
    print(f"   📊 عدد المنشورات المرئية للـ admin: {len(admin_posts)}")
    
    # Show first few posts with author info
    print(f"\n📋 أول 10 منشورات مرئية للـ admin:")
    for i, post in enumerate(admin_posts[:10]):
        author_email = post.get('author_email', 'غير محدد')
        author_name = post.get('author_name', 'غير محدد')
        title = post.get('title', 'بدون عنوان') or 'بدون عنوان'
        print(f"   {i+1}. {post['id'][:8]}... - {author_email} - {title[:50]}")
    
    # Step 4: Try to login as a regular user (if exists)
    print("\n" + "="*60)
    print("👤 Step 4: Try Login as Regular User")
    print("="*60)
    
    # Try some common user emails that might exist
    test_users = [
        ("mohamed.ahmed@test.com", "newpassword123"),
        ("fatima.ali@test.com", "password123"),
        ("user@test.com", "password123"),
        ("test@test.com", "password123")
    ]
    
    user_token = None
    user_info = None
    
    for email, password in test_users:
        user_token, user_info = login_user(email, password)
        if user_token:
            break
    
    if not user_token:
        print("❌ لم يتم العثور على مستخدم عادي للاختبار")
        print("📝 سيتم اختبار المنشورات بدون authentication...")
        
        # Test without authentication
        print("\n📋 جلب المنشورات بدون authentication...")
        public_posts = get_all_posts()
        print(f"   📊 عدد المنشورات العامة: {len(public_posts)}")
        
        # Check if admin post is visible
        admin_post_found = any(post["id"] == admin_post_id for post in public_posts)
        print(f"   📋 منشور الأدمن مرئي عامة: {'✅' if admin_post_found else '❌'}")
        
        return
    
    # Step 5: Create user post
    print("\n" + "="*60)
    print("📝 Step 5: Create User Post")
    print("="*60)
    
    print("📝 إنشاء منشور من المستخدم العادي...")
    user_post_id = create_post(user_token, "منشور من مستخدم عادي", "منشور من مستخدم عادي")
    
    if not user_post_id:
        print("❌ فشل إنشاء منشور المستخدم")
        # Continue with existing posts test
    
    # Step 6: Cross-check visibility
    print("\n" + "="*60)
    print("🔄 Step 6: Cross-Check Posts Visibility")
    print("="*60)
    
    # Get posts as user
    print("📋 جلب المنشورات كـ مستخدم عادي...")
    user_posts = get_all_posts(user_token)
    print(f"   📊 عدد المنشورات المرئية للمستخدم: {len(user_posts)}")
    
    # Check if admin post is visible to user
    admin_post_visible_to_user = any(post["id"] == admin_post_id for post in user_posts)
    print(f"   📋 منشور الأدمن مرئي للمستخدم: {'✅' if admin_post_visible_to_user else '❌'}")
    
    if user_post_id:
        # Check if user post is visible to admin
        updated_admin_posts = get_all_posts(admin_token)
        user_post_visible_to_admin = any(post["id"] == user_post_id for post in updated_admin_posts)
        print(f"   📋 منشور المستخدم مرئي للأدمن: {'✅' if user_post_visible_to_admin else '❌'}")
    
    # Show posts visible to user
    print(f"\n📋 أول 10 منشورات مرئية للمستخدم:")
    for i, post in enumerate(user_posts[:10]):
        author_email = post.get('author_email', 'غير محدد')
        author_name = post.get('author_name', 'غير محدد')
        title = post.get('title', 'بدون عنوان') or 'بدون عنوان'
        print(f"   {i+1}. {post['id'][:8]}... - {author_email} - {title[:50]}")
    
    # Final analysis
    print("\n" + "="*80)
    print("📊 FINAL ANALYSIS")
    print("="*80)
    
    if not admin_post_visible_to_user:
        print("🚨 ISSUE CONFIRMED: Admin posts are NOT visible to regular users")
    else:
        print("✅ Admin posts are visible to regular users")
    
    if user_post_id and not user_post_visible_to_admin:
        print("🚨 ISSUE CONFIRMED: User posts are NOT visible to admin")
    elif user_post_id:
        print("✅ User posts are visible to admin")
    
    if not admin_post_visible_to_user or (user_post_id and not user_post_visible_to_admin):
        print("\n🔍 DIAGNOSIS: Posts synchronization issue exists!")
        print("   - Users can only see their own posts")
        print("   - Cross-user post visibility is broken")
    else:
        print("\n✅ Posts synchronization appears to be working correctly")

if __name__ == "__main__":
    main()