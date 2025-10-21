#!/usr/bin/env python3
"""
اختبار شامل لمشكلة مزامنة المنشورات - تطبيق السيناريو المحدد في المراجعة
Comprehensive posts synchronization test - Following exact review scenario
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
print("🚨 COMPREHENSIVE Posts Synchronization Test")
print("Following EXACT scenario from review request")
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

def create_user_if_not_exists(email, name, password):
    """إنشاء مستخدم إذا لم يكن موجوداً"""
    print(f"\n👤 محاولة إنشاء المستخدم: {email}")
    
    user_data = {
        "email": email,
        "name": name,
        "password": password,
        "profile_country": "السعودية",
        "profile_specialty": "التجارة الإلكترونية",
        "gender": "male"
    }
    
    response = test_api_call("POST", "/auth/signup", json_data=user_data)
    if response and response.status_code == 200:
        print(f"   ✅ تم إنشاء المستخدم: {email}")
        return response.json()
    else:
        print(f"   ℹ️ المستخدم موجود مسبقاً أو خطأ في الإنشاء: {email}")
        return None

def login_user(email, password):
    """تسجيل دخول المستخدم"""
    print(f"\n🔑 تسجيل دخول: {email}")
    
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
        return token, user_info
    else:
        print(f"   ❌ فشل تسجيل الدخول: Status {response.status_code if response else 'No response'}")
        return None, None

def approve_user(admin_token, user_id):
    """الموافقة على مستخدم"""
    headers = {"Authorization": f"Bearer {admin_token}"}
    response = test_api_call("POST", f"/users/{user_id}/approve", headers=headers)
    if response and response.status_code == 200:
        print(f"   ✅ تمت الموافقة على المستخدم")
        return True
    else:
        print(f"   ❌ فشل الموافقة على المستخدم")
        return False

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
        print(f"   📝 العنوان: {title}")
        return post_info["id"]
    else:
        print(f"   ❌ فشل إنشاء المنشور: Status {response.status_code if response else 'No response'}")
        if response:
            try:
                error_detail = response.json().get("detail", "خطأ غير محدد")
                print(f"   📝 تفاصيل الخطأ: {error_detail}")
            except:
                pass
        return None

def get_posts(token=None, filters=""):
    """جلب المنشورات"""
    headers = {"Authorization": f"Bearer {token}"} if token else None
    endpoint = f"/posts{filters}"
    
    response = test_api_call("GET", endpoint, headers=headers)
    if response and response.status_code == 200:
        posts = response.json()
        return posts
    else:
        print(f"   ❌ فشل جلب المنشورات: Status {response.status_code if response else 'No response'}")
        return []

def check_post_visibility(posts, post_id, post_description):
    """التحقق من رؤية منشور معين"""
    found = False
    for post in posts:
        if post["id"] == post_id:
            found = True
            print(f"   ✅ {post_description} مرئي")
            print(f"      📋 معرف المؤلف: {post['author_id']}")
            print(f"      📋 بريد المؤلف: {post.get('author_email', 'غير محدد')}")
            print(f"      📋 اسم المؤلف: {post.get('author_name', 'غير محدد')}")
            break
    
    if not found:
        print(f"   ❌ {post_description} غير مرئي")
    
    return found

def main():
    print("\n🚀 بدء الاختبار الشامل...")
    print("📋 تطبيق السيناريو المحدد في المراجعة:")
    print("   1. إنشاء مستخدم اختبار: test-user@test.com / test123")
    print("   2. إنشاء منشور من المستخدم: 'منشور من مستخدم عادي'")
    print("   3. تسجيل دخول admin@test.com / admin123")
    print("   4. التحقق من رؤية منشور المستخدم للأدمن")
    print("   5. إنشاء منشور من الأدمن: 'منشور من الأدمن'")
    print("   6. التحقق من رؤية منشور الأدمن للمستخدم")
    
    # Test 1: Create User Account and Post
    print("\n" + "="*60)
    print("📝 Test 1: Create User Account and Post")
    print("="*60)
    
    # Create test user if not exists
    create_user_if_not_exists("test-user@test.com", "مستخدم اختبار", "test123")
    
    # Login as test user
    user_token, user_info = login_user("test-user@test.com", "test123")
    if not user_token:
        print("❌ فشل تسجيل دخول المستخدم - إنهاء الاختبار")
        return
    
    # Login as admin first to approve user if needed
    admin_token, admin_info = login_user("admin@test.com", "admin123")
    if not admin_token:
        print("❌ فشل تسجيل دخول الأدمن - إنهاء الاختبار")
        return
    
    # Approve user if pending
    if user_info.get("approval_status") == "pending":
        print(f"\n✅ الموافقة على المستخدم...")
        if approve_user(admin_token, user_info["id"]):
            user_info["approval_status"] = "approved"
    
    # Create post as user
    print(f"\n📝 إنشاء منشور من المستخدم...")
    user_post_id = create_post(user_token, "منشور اختبار من مستخدم", "منشور من مستخدم عادي")
    
    if not user_post_id:
        print("❌ فشل إنشاء منشور المستخدم")
        return
    
    print(f"   📋 معرف منشور المستخدم: {user_post_id}")
    
    # Test 2: Check if Admin Can See User Posts
    print("\n" + "="*60)
    print("👑 Test 2: Check if Admin Can See User Posts")
    print("="*60)
    
    print("📋 جلب جميع المنشورات كـ admin (بدون فلاتر)...")
    admin_posts = get_posts(admin_token)
    print(f"   📊 عدد المنشورات المرئية للـ admin: {len(admin_posts)}")
    
    user_post_visible_to_admin = check_post_visibility(
        admin_posts, user_post_id, "منشور المستخدم"
    )
    
    # Test 3: Create Admin Post
    print("\n" + "="*60)
    print("👑 Test 3: Create Admin Post")
    print("="*60)
    
    print("📝 إنشاء منشور من الأدمن...")
    admin_post_id = create_post(admin_token, "منشور اختبار من الأدمن", "منشور من الأدمن")
    
    if not admin_post_id:
        print("❌ فشل إنشاء منشور الأدمن")
        return
    
    print(f"   📋 معرف منشور الأدمن: {admin_post_id}")
    
    # Test 4: Check if User Can See Admin Posts
    print("\n" + "="*60)
    print("👤 Test 4: Check if User Can See Admin Posts")
    print("="*60)
    
    print("📋 جلب جميع المنشورات كـ مستخدم عادي...")
    user_posts = get_posts(user_token)
    print(f"   📊 عدد المنشورات المرئية للمستخدم: {len(user_posts)}")
    
    admin_post_visible_to_user = check_post_visibility(
        user_posts, admin_post_id, "منشور الأدمن"
    )
    
    # Test 5: Check Query Logic
    print("\n" + "="*60)
    print("🔍 Test 5: Check Query Logic")
    print("="*60)
    
    print("🔍 فحص استعلام GET /api/posts مع فلاتر مختلفة...")
    
    # Test different filters
    test_cases = [
        ("", "بدون فلاتر"),
        ("?visibility=members", "فلترة visibility=members"),
        ("?post_type=post", "فلترة post_type=post"),
        ("?sort_by=newest", "ترتيب newest")
    ]
    
    for filter_param, description in test_cases:
        print(f"\n   🔍 اختبار {description}...")
        filtered_posts = get_posts(admin_token, filter_param)
        print(f"      📊 عدد المنشورات: {len(filtered_posts)}")
        
        user_found = any(post["id"] == user_post_id for post in filtered_posts)
        admin_found = any(post["id"] == admin_post_id for post in filtered_posts)
        
        print(f"      📋 منشور المستخدم موجود: {'✅' if user_found else '❌'}")
        print(f"      📋 منشور الأدمن موجود: {'✅' if admin_found else '❌'}")
    
    # Test 6: Check Both Users' Approval Status
    print("\n" + "="*60)
    print("✅ Test 6: Check Both Users' Approval Status")
    print("="*60)
    
    print(f"📋 حالة الموافقة للمستخدمين:")
    print(f"   👤 test-user@test.com: {user_info.get('approval_status')}")
    print(f"   👑 admin@test.com: {admin_info.get('approval_status')}")
    
    # Additional Debug: Check individual post details
    print("\n" + "="*60)
    print("🔍 Additional Debug: Individual Post Details")
    print("="*60)
    
    # Check user post details
    print(f"\n🔍 تفاصيل منشور المستخدم...")
    response = test_api_call("GET", f"/posts/{user_post_id}")
    if response and response.status_code == 200:
        post_data = response.json()
        print(f"   ✅ منشور المستخدم موجود في قاعدة البيانات")
        print(f"   📋 is_published: {post_data.get('is_published')}")
        print(f"   📋 visibility: {post_data.get('visibility')}")
        print(f"   📋 author_id: {post_data.get('author_id')}")
        print(f"   📋 author_email: {post_data.get('author_email')}")
    else:
        print(f"   ❌ منشور المستخدم غير موجود")
    
    # Check admin post details
    print(f"\n🔍 تفاصيل منشور الأدمن...")
    response = test_api_call("GET", f"/posts/{admin_post_id}")
    if response and response.status_code == 200:
        post_data = response.json()
        print(f"   ✅ منشور الأدمن موجود في قاعدة البيانات")
        print(f"   📋 is_published: {post_data.get('is_published')}")
        print(f"   📋 visibility: {post_data.get('visibility')}")
        print(f"   📋 author_id: {post_data.get('author_id')}")
        print(f"   📋 author_email: {post_data.get('author_email')}")
    else:
        print(f"   ❌ منشور الأدمن غير موجود")
    
    # Final Summary
    print("\n" + "="*80)
    print("📊 FINAL SUMMARY - Following Review Request Scenario")
    print("="*80)
    
    print(f"📋 نتائج الاختبار:")
    print(f"   👤➡️👑 منشور المستخدم مرئي للأدمن: {'✅ YES' if user_post_visible_to_admin else '❌ NO'}")
    print(f"   👑➡️👤 منشور الأدمن مرئي للمستخدم: {'✅ YES' if admin_post_visible_to_user else '❌ NO'}")
    
    if user_post_visible_to_admin and admin_post_visible_to_user:
        print(f"\n🎉 CONCLUSION: Posts synchronization is WORKING CORRECTLY")
        print(f"   ✅ Users can see admin posts")
        print(f"   ✅ Admin can see user posts")
        print(f"   ✅ No filtering by author_id detected")
        print(f"   ✅ Cross-user visibility is functioning properly")
    else:
        print(f"\n🚨 CONCLUSION: Posts synchronization ISSUE CONFIRMED")
        print(f"   ❌ Cross-user post visibility is broken")
        print(f"   ❌ Users can only see their own posts")
        print(f"   🔍 Possible causes:")
        print(f"      - Filtering by author_id in get_posts endpoint")
        print(f"      - Role-based filtering")
        print(f"      - Approval status filtering")
    
    # Expected vs Actual
    print(f"\n📋 Expected Results (from review request):")
    print(f"   ✅ All published posts should be visible to all approved users")
    print(f"   ✅ No filtering by author_id should exist")
    print(f"   ✅ Only visibility and is_published should filter posts")
    
    print(f"\n📋 Actual Results:")
    if user_post_visible_to_admin and admin_post_visible_to_user:
        print(f"   ✅ MATCHES EXPECTED: All posts are visible to all users")
    else:
        print(f"   ❌ DOES NOT MATCH: Posts are not visible across users")

if __name__ == "__main__":
    main()