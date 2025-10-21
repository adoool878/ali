#!/usr/bin/env python3
"""
اختبار مشكلة عدم مزامنة المنشورات بين المستخدمين والأدمن
Testing posts synchronization issue between users and admin
"""

import requests
import json
import os
import time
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
print("🚨 URGENT: Testing Posts Synchronization Issue")
print("="*80)

class TestResults:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.errors = []
    
    def add_pass(self, test_name):
        self.passed += 1
        print(f"✅ {test_name}")
    
    def add_fail(self, test_name, error):
        self.failed += 1
        self.errors.append(f"{test_name}: {error}")
        print(f"❌ {test_name}: {error}")
    
    def summary(self):
        total = self.passed + self.failed
        print(f"\n📊 نتائج الاختبار:")
        print(f"✅ نجح: {self.passed}/{total}")
        print(f"❌ فشل: {self.failed}/{total}")
        if self.errors:
            print(f"\n🔍 الأخطاء:")
            for error in self.errors:
                print(f"  - {error}")

results = TestResults()

def test_api_call(method, endpoint, headers=None, json_data=None, files=None):
    """مساعد لاستدعاء API مع معالجة الأخطاء"""
    try:
        url = f"{API_URL}{endpoint}"
        response = requests.request(method, url, headers=headers, json=json_data, files=files, timeout=60)
        return response
    except requests.exceptions.RequestException as e:
        print(f"❌ خطأ في الاتصال مع {url}: {str(e)}")
        return None

def create_user_and_login(email, name, password):
    """إنشاء مستخدم وتسجيل دخوله"""
    print(f"\n👤 إنشاء وتسجيل دخول المستخدم: {email}")
    
    # إنشاء المستخدم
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
        user_info = response.json()
    else:
        print(f"   ❌ فشل إنشاء المستخدم {email}: Status {response.status_code if response else 'No response'}")
        if response:
            try:
                print(f"   الاستجابة: {response.json()}")
            except:
                print(f"   النص: {response.text}")
        return None, None
    
    # تسجيل الدخول
    login_data = {"email": email, "password": password}
    response = test_api_call("POST", "/auth/login", json_data=login_data)
    if response and response.status_code == 200:
        login_response = response.json()
        token = login_response["access_token"]
        user_info = login_response["user"]
        print(f"   ✅ تم تسجيل الدخول: {email}")
        print(f"   📋 الدور: {user_info.get('role')}")
        print(f"   📋 حالة الموافقة: {user_info.get('approval_status')}")
        return token, user_info
    else:
        print(f"   ❌ فشل تسجيل الدخول {email}: Status {response.status_code if response else 'No response'}")
        return None, None

def login_existing_user(email, password):
    """تسجيل دخول مستخدم موجود"""
    print(f"\n🔑 تسجيل دخول المستخدم الموجود: {email}")
    
    login_data = {"email": email, "password": password}
    response = test_api_call("POST", "/auth/login", json_data=login_data)
    if response and response.status_code == 200:
        login_response = response.json()
        token = login_response["access_token"]
        user_info = login_response["user"]
        print(f"   ✅ تم تسجيل الدخول: {email}")
        print(f"   📋 الدور: {user_info.get('role')}")
        print(f"   📋 حالة الموافقة: {user_info.get('approval_status')}")
        return token, user_info
    else:
        print(f"   ❌ فشل تسجيل الدخول {email}: Status {response.status_code if response else 'No response'}")
        if response:
            try:
                error_detail = response.json().get("detail", "خطأ غير محدد")
                print(f"   📝 تفاصيل الخطأ: {error_detail}")
            except:
                print(f"   📝 نص الاستجابة: {response.text}")
        return None, None

def create_post(token, title, body, post_type="post"):
    """إنشاء منشور"""
    headers = {"Authorization": f"Bearer {token}"}
    post_data = {
        "title": title,
        "body_markdown": body,
        "post_type": post_type,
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
                print(f"   الاستجابة: {response.json()}")
            except:
                print(f"   النص: {response.text}")
        return None

def get_all_posts(token=None, filters=""):
    """جلب جميع المنشورات"""
    headers = {"Authorization": f"Bearer {token}"} if token else None
    endpoint = f"/posts{filters}"
    
    response = test_api_call("GET", endpoint, headers=headers)
    if response and response.status_code == 200:
        posts = response.json()
        return posts
    else:
        print(f"   ❌ فشل جلب المنشورات: Status {response.status_code if response else 'No response'}")
        return []

def approve_user(admin_token, user_id):
    """الموافقة على مستخدم"""
    headers = {"Authorization": f"Bearer {admin_token}"}
    response = test_api_call("POST", f"/users/{user_id}/approve", headers=headers)
    if response and response.status_code == 200:
        print(f"   ✅ تمت الموافقة على المستخدم: {user_id}")
        return True
    else:
        print(f"   ❌ فشل الموافقة على المستخدم: Status {response.status_code if response else 'No response'}")
        return False

def run_posts_sync_test():
    """تشغيل اختبار مزامنة المنشورات"""
    
    print("\n🚀 بدء اختبار مزامنة المنشورات بين المستخدمين والأدمن...")
    
    # First: Login as admin to approve users
    print("\n" + "="*60)
    print("👑 Setup: Login as Admin First")
    print("="*60)
    
    admin_email = "admin@test.com"
    admin_password = "admin123"
    admin_token, admin_info = login_existing_user(admin_email, admin_password)
    
    if not admin_token:
        results.add_fail("Setup: تسجيل دخول admin", "فشل في تسجيل دخول admin@test.com")
        return
    
    # التحقق من أن admin موافق عليه
    if admin_info.get("approval_status") != "approved":
        results.add_fail("Setup: حالة موافقة admin", f"admin غير موافق عليه: {admin_info.get('approval_status')}")
        return
    
    results.add_pass("Setup: تسجيل دخول admin")
    
    # Test 1: Create User Account and Post
    print("\n" + "="*60)
    print("📝 Test 1: Create User Account and Post")
    print("="*60)
    
    user_email = "test-user@test.com"
    user_password = "test123"
    user_token, user_info = create_user_and_login(user_email, "مستخدم اختبار", user_password)
    
    if not user_token:
        results.add_fail("Test 1: إنشاء مستخدم اختبار", "فشل في إنشاء أو تسجيل دخول المستخدم")
        return
    
    results.add_pass("Test 1: إنشاء مستخدم اختبار")
    
    # الموافقة على المستخدم العادي إذا كان pending
    if user_info.get("approval_status") == "pending":
        print(f"\n✅ الموافقة على المستخدم العادي...")
        if approve_user(admin_token, user_info["id"]):
            user_info["approval_status"] = "approved"
            results.add_pass("Test 1: الموافقة على المستخدم")
        else:
            results.add_fail("Test 1: الموافقة على المستخدم", "فشل في الموافقة")
            return
    
    # إنشاء منشور من المستخدم العادي
    print(f"\n📝 إنشاء منشور من المستخدم العادي...")
    user_post_text = "منشور من مستخدم عادي"
    user_post_id = create_post(user_token, "منشور اختبار من مستخدم", user_post_text)
    
    if not user_post_id:
        results.add_fail("Test 1: إنشاء منشور من المستخدم", "فشل في إنشاء المنشور")
        return
    
    results.add_pass("Test 1: إنشاء منشور من المستخدم")
    print(f"   📋 معرف المنشور: {user_post_id}")
    
    # Test 2: Check if Admin Can See User Posts
    print("\n" + "="*60)
    print("👑 Test 2: Check if Admin Can See User Posts")
    print("="*60)
    
    admin_email = "admin@test.com"
    admin_password = "admin123"
    admin_token, admin_info = login_existing_user(admin_email, admin_password)
    
    if not admin_token:
        results.add_fail("Test 2: تسجيل دخول admin", "فشل في تسجيل دخول admin@test.com")
        return
    
    # التحقق من أن admin موافق عليه
    if admin_info.get("approval_status") != "approved":
        results.add_fail("Test 2: حالة موافقة admin", f"admin غير موافق عليه: {admin_info.get('approval_status')}")
        return
    
    results.add_pass("Test 2: تسجيل دخول admin")
    
    # الموافقة على المستخدم العادي إذا كان pending
    if user_info.get("approval_status") == "pending":
        print(f"\n✅ الموافقة على المستخدم العادي...")
        if approve_user(admin_token, user_info["id"]):
            user_info["approval_status"] = "approved"
            results.add_pass("Test 2: الموافقة على المستخدم")
        else:
            results.add_fail("Test 2: الموافقة على المستخدم", "فشل في الموافقة")
    
    # جلب جميع المنشورات كـ admin (بدون فلاتر)
    print(f"\n📋 جلب جميع المنشورات كـ admin (بدون فلاتر)...")
    admin_posts_view = get_all_posts(admin_token)
    
    print(f"   📊 عدد المنشورات المرئية للـ admin: {len(admin_posts_view)}")
    
    # البحث عن منشور المستخدم العادي
    user_post_visible_to_admin = False
    for post in admin_posts_view:
        if post["id"] == user_post_id:
            user_post_visible_to_admin = True
            print(f"   ✅ منشور المستخدم مرئي للـ admin")
            print(f"   📋 معرف المؤلف: {post['author_id']}")
            print(f"   📋 اسم المؤلف: {post.get('author_name', 'غير محدد')}")
            print(f"   📋 بريد المؤلف: {post.get('author_email', 'غير محدد')}")
            break
    
    if user_post_visible_to_admin:
        results.add_pass("Test 2: منشور المستخدم مرئي للـ admin")
    else:
        results.add_fail("Test 2: منشور المستخدم مرئي للـ admin", f"منشور المستخدم {user_post_id} غير مرئي للـ admin")
        
        # طباعة تفاصيل إضافية للتشخيص
        print(f"\n🔍 تشخيص إضافي:")
        print(f"   📋 معرف منشور المستخدم: {user_post_id}")
        print(f"   📋 معرف المستخدم: {user_info['id']}")
        print(f"   📋 حالة موافقة المستخدم: {user_info.get('approval_status')}")
        print(f"   📋 المنشورات المرئية للـ admin:")
        for i, post in enumerate(admin_posts_view[:5]):  # أول 5 منشورات
            print(f"     {i+1}. {post['id']} - {post.get('author_email', 'غير محدد')} - {post.get('title', 'بدون عنوان')}")
    
    # Test 3: Create Admin Post
    print("\n" + "="*60)
    print("👑 Test 3: Create Admin Post")
    print("="*60)
    
    print(f"\n📝 إنشاء منشور من الأدمن...")
    admin_post_text = "منشور من الأدمن"
    admin_post_id = create_post(admin_token, "منشور اختبار من الأدمن", admin_post_text)
    
    if not admin_post_id:
        results.add_fail("Test 3: إنشاء منشور من الأدمن", "فشل في إنشاء المنشور")
        return
    
    results.add_pass("Test 3: إنشاء منشور من الأدمن")
    print(f"   📋 معرف المنشور: {admin_post_id}")
    
    # Test 4: Check if User Can See Admin Posts
    print("\n" + "="*60)
    print("👤 Test 4: Check if User Can See Admin Posts")
    print("="*60)
    
    # جلب جميع المنشورات كـ مستخدم عادي
    print(f"\n📋 جلب جميع المنشورات كـ مستخدم عادي...")
    user_posts_view = get_all_posts(user_token)
    
    print(f"   📊 عدد المنشورات المرئية للمستخدم: {len(user_posts_view)}")
    
    # البحث عن منشور الأدمن
    admin_post_visible_to_user = False
    for post in user_posts_view:
        if post["id"] == admin_post_id:
            admin_post_visible_to_user = True
            print(f"   ✅ منشور الأدمن مرئي للمستخدم")
            print(f"   📋 معرف المؤلف: {post['author_id']}")
            print(f"   📋 اسم المؤلف: {post.get('author_name', 'غير محدد')}")
            print(f"   📋 بريد المؤلف: {post.get('author_email', 'غير محدد')}")
            break
    
    if admin_post_visible_to_user:
        results.add_pass("Test 4: منشور الأدمن مرئي للمستخدم")
    else:
        results.add_fail("Test 4: منشور الأدمن مرئي للمستخدم", f"منشور الأدمن {admin_post_id} غير مرئي للمستخدم")
        
        # طباعة تفاصيل إضافية للتشخيص
        print(f"\n🔍 تشخيص إضافي:")
        print(f"   📋 معرف منشور الأدمن: {admin_post_id}")
        print(f"   📋 معرف الأدمن: {admin_info['id']}")
        print(f"   📋 المنشورات المرئية للمستخدم:")
        for i, post in enumerate(user_posts_view[:5]):  # أول 5 منشورات
            print(f"     {i+1}. {post['id']} - {post.get('author_email', 'غير محدد')} - {post.get('title', 'بدون عنوان')}")
    
    # Test 5: Check Query Logic
    print("\n" + "="*60)
    print("🔍 Test 5: Check Query Logic")
    print("="*60)
    
    print(f"\n🔍 فحص منطق الاستعلام في get_posts endpoint...")
    
    # جلب المنشورات بدون authentication
    print(f"\n📋 جلب المنشورات بدون authentication...")
    public_posts_view = get_all_posts()
    print(f"   📊 عدد المنشورات العامة: {len(public_posts_view)}")
    
    # جلب المنشورات مع فلاتر مختلفة
    filters_to_test = [
        ("", "بدون فلاتر"),
        ("?visibility=members", "فلترة visibility=members"),
        ("?post_type=post", "فلترة post_type=post"),
        ("?sort_by=newest", "ترتيب newest")
    ]
    
    for filter_param, description in filters_to_test:
        print(f"\n🔍 اختبار {description}...")
        filtered_posts = get_all_posts(admin_token, filter_param)
        print(f"   📊 عدد المنشورات: {len(filtered_posts)}")
        
        # التحقق من وجود منشورات كلا المستخدمين
        user_post_found = any(post["id"] == user_post_id for post in filtered_posts)
        admin_post_found = any(post["id"] == admin_post_id for post in filtered_posts)
        
        print(f"   📋 منشور المستخدم موجود: {'✅' if user_post_found else '❌'}")
        print(f"   📋 منشور الأدمن موجود: {'✅' if admin_post_found else '❌'}")
    
    # Test 6: Check Both Users' Approval Status
    print("\n" + "="*60)
    print("✅ Test 6: Check Both Users' Approval Status")
    print("="*60)
    
    print(f"\n📋 حالة الموافقة للمستخدمين:")
    print(f"   👤 {user_email}: {user_info.get('approval_status')}")
    print(f"   👑 {admin_email}: {admin_info.get('approval_status')}")
    
    if user_info.get('approval_status') == 'approved':
        results.add_pass("Test 6: المستخدم العادي موافق عليه")
    else:
        results.add_fail("Test 6: المستخدم العادي موافق عليه", f"حالة المستخدم: {user_info.get('approval_status')}")
    
    if admin_info.get('approval_status') == 'approved':
        results.add_pass("Test 6: الأدمن موافق عليه")
    else:
        results.add_fail("Test 6: الأدمن موافق عليه", f"حالة الأدمن: {admin_info.get('approval_status')}")
    
    # Cross-Check: Verify both posts exist in database
    print("\n" + "="*60)
    print("🔄 Cross-Check: Verify Posts Exist")
    print("="*60)
    
    print(f"\n🔍 التحقق من وجود المنشورات في قاعدة البيانات...")
    
    # التحقق من منشور المستخدم
    response = test_api_call("GET", f"/posts/{user_post_id}")
    if response and response.status_code == 200:
        post_data = response.json()
        print(f"   ✅ منشور المستخدم موجود في قاعدة البيانات")
        print(f"   📋 is_published: {post_data.get('is_published')}")
        print(f"   📋 visibility: {post_data.get('visibility')}")
        print(f"   📋 author_id: {post_data.get('author_id')}")
        results.add_pass("Cross-Check: منشور المستخدم موجود")
    else:
        results.add_fail("Cross-Check: منشور المستخدم موجود", f"Status: {response.status_code if response else 'No response'}")
    
    # التحقق من منشور الأدمن
    response = test_api_call("GET", f"/posts/{admin_post_id}")
    if response and response.status_code == 200:
        post_data = response.json()
        print(f"   ✅ منشور الأدمن موجود في قاعدة البيانات")
        print(f"   📋 is_published: {post_data.get('is_published')}")
        print(f"   📋 visibility: {post_data.get('visibility')}")
        print(f"   📋 author_id: {post_data.get('author_id')}")
        results.add_pass("Cross-Check: منشور الأدمن موجود")
    else:
        results.add_fail("Cross-Check: منشور الأدمن موجود", f"Status: {response.status_code if response else 'No response'}")
    
    # Final Summary
    print("\n" + "="*80)
    print("📊 FINAL SUMMARY - Posts Synchronization Test")
    print("="*80)
    
    critical_tests = [
        ("Test 2: منشور المستخدم مرئي للـ admin", user_post_visible_to_admin),
        ("Test 4: منشور الأدمن مرئي للمستخدم", admin_post_visible_to_user)
    ]
    
    all_critical_passed = True
    for test_name, passed in critical_tests:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"   {status}: {test_name}")
        if not passed:
            all_critical_passed = False
    
    if all_critical_passed:
        print(f"\n🎉 جميع الاختبارات الحرجة نجحت - لا توجد مشكلة في مزامنة المنشورات!")
        results.add_pass("CRITICAL: Posts Synchronization Working")
    else:
        print(f"\n🚨 فشل في الاختبارات الحرجة - توجد مشكلة في مزامنة المنشورات!")
        results.add_fail("CRITICAL: Posts Synchronization Issue", "المنشورات لا تظهر بين المستخدمين")

if __name__ == "__main__":
    try:
        run_posts_sync_test()
        results.summary()
        
        # تحديد حالة النجاح
        if results.failed == 0:
            print(f"\n🎉 جميع الاختبارات نجحت!")
            exit(0)
        else:
            print(f"\n⚠️ فشل {results.failed} اختبار من أصل {results.passed + results.failed}")
            exit(1)
            
    except Exception as e:
        print(f"\n💥 خطأ في تشغيل الاختبارات: {str(e)}")
        exit(1)