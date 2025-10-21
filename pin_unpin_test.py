#!/usr/bin/env python3
"""
اختبار شامل لميزة Pin/Unpin Posts
Comprehensive testing of Pin/Unpin Posts feature
"""

import requests
import json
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

print(f"🔗 Testing Pin/Unpin Feature at: {API_URL}")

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
        print(f"\n📊 نتائج اختبار Pin/Unpin:")
        print(f"✅ نجح: {self.passed}/{total}")
        print(f"❌ فشل: {self.failed}/{total}")
        if self.errors:
            print(f"\n🔍 الأخطاء:")
            for error in self.errors:
                print(f"  - {error}")

results = TestResults()

def test_api_call(method, endpoint, headers=None, json_data=None):
    """مساعد لاستدعاء API مع معالجة الأخطاء"""
    try:
        url = f"{API_URL}{endpoint}"
        response = requests.request(method, url, headers=headers, json=json_data, timeout=30)
        return response
    except requests.exceptions.RequestException as e:
        print(f"❌ خطأ في الاتصال مع {url}: {str(e)}")
        return None

def login_admin():
    """تسجيل دخول المشرف"""
    login_data = {"email": "admin@test.com", "password": "admin123"}
    response = test_api_call("POST", "/auth/login", json_data=login_data)
    if response and response.status_code == 200:
        token_data = response.json()
        user_info = token_data["user"]
        if user_info.get("role") in ["admin", "moderator"] and user_info.get("approval_status") == "approved":
            return token_data["access_token"], user_info
    return None, None

def create_test_post(token, title, body, post_type="post"):
    """إنشاء منشور اختبار"""
    headers = {"Authorization": f"Bearer {token}"}
    post_data = {
        "title": title,
        "body_markdown": body,
        "post_type": post_type,
        "visibility": "members"
    }
    
    response = test_api_call("POST", "/posts", headers=headers, json_data=post_data)
    if response and response.status_code == 200:
        return response.json()["id"]
    return None

def run_pin_unpin_tests():
    """تشغيل اختبارات Pin/Unpin Posts"""
    
    print("🚀 بدء اختبار ميزة Pin/Unpin Posts...")
    
    # تسجيل دخول المشرف
    print("\n👑 تسجيل دخول المشرف...")
    admin_token, admin_info = login_admin()
    
    if not admin_token:
        results.add_fail("تسجيل دخول المشرف", "فشل في تسجيل دخول admin@test.com")
        return
    
    results.add_pass("تسجيل دخول المشرف")
    print(f"   ✅ تم تسجيل دخول {admin_info['email']} - الدور: {admin_info['role']}")
    
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Test 1: Get existing posts
    print("\n📋 Test 1: جلب المنشورات الموجودة...")
    
    response = test_api_call("GET", "/posts")
    if not (response and response.status_code == 200):
        results.add_fail("جلب المنشورات", f"Status: {response.status_code if response else 'No response'}")
        return
    
    posts = response.json()
    if len(posts) < 3:
        results.add_fail("عدد المنشورات", f"يحتاج 3 منشورات على الأقل، وُجد {len(posts)}")
        return
    
    results.add_pass("جلب المنشورات الموجودة")
    print(f"   📊 تم جلب {len(posts)} منشور")
    
    # اختيار أول 3 منشورات للاختبار
    test_posts = posts[:3]
    post_ids = [post["id"] for post in test_posts]
    
    print(f"   📌 سيتم اختبار المنشورات: {post_ids}")
    
    # Test 2: Pin a Post
    print("\n📌 Test 2: تثبيت منشور...")
    
    first_post_id = post_ids[0]
    response = test_api_call("POST", f"/posts/{first_post_id}/pin", headers=admin_headers)
    if response and response.status_code == 200:
        results.add_pass("تثبيت منشور")
        print(f"   ✅ تم تثبيت المنشور: {first_post_id}")
    else:
        results.add_fail("تثبيت منشور", f"Status: {response.status_code if response else 'No response'}")
        if response:
            try:
                print(f"   📄 الاستجابة: {response.json()}")
            except:
                print(f"   📄 النص: {response.text}")
        return
    
    # التحقق من أن المنشور المثبت يظهر أولاً ويحتوي على is_pinned و pinned_at
    print("\n🔍 التحقق من ظهور المنشور المثبت أولاً...")
    
    response = test_api_call("GET", "/posts")
    if response and response.status_code == 200:
        posts = response.json()
        if posts and posts[0]["id"] == first_post_id:
            pinned_post = posts[0]
            if pinned_post.get("is_pinned") == True and pinned_post.get("pinned_at"):
                results.add_pass("المنشور المثبت يظهر أولاً مع البيانات الصحيحة")
                print(f"   ✅ المنشور المثبت {first_post_id} يظهر في المقدمة")
                print(f"   📅 تاريخ التثبيت: {pinned_post.get('pinned_at')}")
                print(f"   📌 is_pinned: {pinned_post.get('is_pinned')}")
            else:
                results.add_fail("بيانات المنشور المثبت", f"is_pinned: {pinned_post.get('is_pinned')}, pinned_at: {pinned_post.get('pinned_at')}")
        else:
            results.add_fail("المنشور المثبت يظهر أولاً", "المنشور المثبت لا يظهر في المقدمة")
    else:
        results.add_fail("جلب المنشورات للتحقق من التثبيت", f"Status: {response.status_code if response else 'No response'}")
    
    # Test 3: Multiple Pinned Posts
    print("\n📌📌 Test 3: تثبيت منشورات متعددة...")
    
    second_post_id = post_ids[1]
    third_post_id = post_ids[2]
    
    # تثبيت المنشور الثاني
    response = test_api_call("POST", f"/posts/{second_post_id}/pin", headers=admin_headers)
    if response and response.status_code == 200:
        print(f"   ✅ تم تثبيت المنشور الثاني: {second_post_id}")
    else:
        results.add_fail("تثبيت المنشور الثاني", f"Status: {response.status_code if response else 'No response'}")
    
    # تثبيت المنشور الثالث
    response = test_api_call("POST", f"/posts/{third_post_id}/pin", headers=admin_headers)
    if response and response.status_code == 200:
        results.add_pass("تثبيت منشورات متعددة")
        print(f"   ✅ تم تثبيت المنشور الثالث: {third_post_id}")
    else:
        results.add_fail("تثبيت المنشور الثالث", f"Status: {response.status_code if response else 'No response'}")
    
    # التحقق من أن جميع المنشورات المثبتة تظهر في المقدمة
    print("\n🔍 التحقق من ظهور جميع المنشورات المثبتة في المقدمة...")
    
    response = test_api_call("GET", "/posts")
    if response and response.status_code == 200:
        posts = response.json()
        pinned_posts = [post for post in posts if post.get("is_pinned") == True]
        non_pinned_posts = [post for post in posts if post.get("is_pinned") != True]
        
        if len(pinned_posts) >= 3:
            # التحقق من أن المنشورات المثبتة تأتي قبل غير المثبتة
            first_non_pinned_index = next((i for i, post in enumerate(posts) if not post.get("is_pinned")), len(posts))
            last_pinned_index = next((i for i, post in enumerate(reversed(posts)) if post.get("is_pinned")), -1)
            last_pinned_index = len(posts) - 1 - last_pinned_index if last_pinned_index != -1 else -1
            
            if first_non_pinned_index > last_pinned_index or first_non_pinned_index == len(posts):
                results.add_pass("المنشورات المثبتة تظهر قبل غير المثبتة")
                print(f"   ✅ {len(pinned_posts)} منشورات مثبتة تظهر في المقدمة")
                print(f"   📊 ترتيب: {len(pinned_posts)} مثبت، ثم {len(non_pinned_posts)} غير مثبت")
            else:
                results.add_fail("ترتيب المنشورات المثبتة", "المنشورات المثبتة لا تظهر جميعها في المقدمة")
        else:
            results.add_fail("عدد المنشورات المثبتة", f"متوقع 3 منشورات مثبتة، وُجد {len(pinned_posts)}")
    else:
        results.add_fail("جلب المنشورات للتحقق من التثبيت المتعدد", f"Status: {response.status_code if response else 'No response'}")
    
    # Test 4: Unpin a Post
    print("\n📌❌ Test 4: إلغاء تثبيت منشور...")
    
    response = test_api_call("DELETE", f"/posts/{second_post_id}/pin", headers=admin_headers)
    if response and response.status_code == 200:
        results.add_pass("إلغاء تثبيت منشور")
        print(f"   ✅ تم إلغاء تثبيت المنشور: {second_post_id}")
    else:
        results.add_fail("إلغاء تثبيت منشور", f"Status: {response.status_code if response else 'No response'}")
    
    # التحقق من أن المنشور لم يعد مثبتاً
    print("\n🔍 التحقق من إلغاء التثبيت...")
    
    response = test_api_call("GET", "/posts")
    if response and response.status_code == 200:
        posts = response.json()
        unpinned_post = next((post for post in posts if post["id"] == second_post_id), None)
        
        if unpinned_post and unpinned_post.get("is_pinned") == False:
            results.add_pass("التحقق من إلغاء التثبيت")
            print(f"   ✅ المنشور {second_post_id} لم يعد مثبتاً")
            print(f"   📌 is_pinned: {unpinned_post.get('is_pinned')}")
        else:
            results.add_fail("التحقق من إلغاء التثبيت", f"المنشور ما زال مثبتاً: is_pinned={unpinned_post.get('is_pinned') if unpinned_post else 'منشور غير موجود'}")
        
        # التحقق من أن المنشورات الأخرى ما زالت مثبتة
        remaining_pinned = [post for post in posts if post.get("is_pinned") == True]
        if len(remaining_pinned) >= 2:
            results.add_pass("المنشورات الأخرى ما زالت مثبتة")
            print(f"   ✅ {len(remaining_pinned)} منشورات أخرى ما زالت مثبتة")
        else:
            results.add_fail("المنشورات الأخرى ما زالت مثبتة", f"متوقع منشورين مثبتين، وُجد {len(remaining_pinned)}")
    else:
        results.add_fail("التحقق من حالة المنشورات بعد إلغاء التثبيت", f"Status: {response.status_code if response else 'No response'}")
    
    # Test 5: Pin with Different Post Types
    print("\n📌🔍 Test 5: اختبار التثبيت مع فلترة حسب نوع المنشور...")
    
    # فلترة المنشورات حسب النوع والتحقق من ظهور المثبتة أولاً
    for post_type in ["post", "question", "discussion"]:
        print(f"\n   🔍 اختبار فلترة نوع {post_type}...")
        
        response = test_api_call("GET", f"/posts?post_type={post_type}")
        if response and response.status_code == 200:
            filtered_posts = response.json()
            pinned_in_type = [post for post in filtered_posts if post.get("is_pinned") == True]
            
            if filtered_posts:
                # التحقق من أن المنشورات المثبتة من هذا النوع تظهر أولاً
                if pinned_in_type:
                    first_post_pinned = filtered_posts[0].get("is_pinned", False)
                    if first_post_pinned:
                        print(f"     ✅ فلترة {post_type}: المنشورات المثبتة تظهر أولاً ({len(pinned_in_type)} مثبت)")
                    else:
                        results.add_fail(f"فلترة {post_type}", "المنشورات المثبتة لا تظهر أولاً")
                else:
                    print(f"     ℹ️ لا توجد منشورات مثبتة من نوع {post_type}")
            else:
                print(f"     ℹ️ لا توجد منشورات من نوع {post_type}")
        else:
            results.add_fail(f"فلترة نوع {post_type}", f"Status: {response.status_code if response else 'No response'}")
    
    results.add_pass("التثبيت مع فلترة أنواع المنشورات")
    
    # Test 6: Authorization Tests
    print("\n🔒 Test 6: اختبار التفويضات...")
    
    # محاولة تثبيت منشور بدون صلاحيات admin (بدون token)
    print("   🚫 محاولة تثبيت منشور بدون token...")
    
    response = test_api_call("POST", f"/posts/{post_ids[0]}/pin")
    if response and response.status_code == 401:
        results.add_pass("منع التثبيت بدون token")
        print("     ✅ تم منع التثبيت بدون token")
    else:
        results.add_fail("منع التثبيت بدون token", f"Status: {response.status_code if response else 'No response'}")
    
    # محاولة إلغاء تثبيت منشور بدون صلاحيات admin (بدون token)
    print("   🚫 محاولة إلغاء تثبيت منشور بدون token...")
    
    response = test_api_call("DELETE", f"/posts/{post_ids[0]}/pin")
    if response and response.status_code == 401:
        results.add_pass("منع إلغاء التثبيت بدون token")
        print("     ✅ تم منع إلغاء التثبيت بدون token")
    else:
        results.add_fail("منع إلغاء التثبيت بدون token", f"Status: {response.status_code if response else 'No response'}")
    
    # اختبار مع منشور غير موجود
    print("   🚫 اختبار تثبيت منشور غير موجود...")
    
    fake_post_id = "non-existent-post-id"
    response = test_api_call("POST", f"/posts/{fake_post_id}/pin", headers=admin_headers)
    if response and response.status_code == 404:
        results.add_pass("التعامل مع منشور غير موجود")
        print("     ✅ تم التعامل بشكل صحيح مع منشور غير موجود")
    else:
        results.add_fail("التعامل مع منشور غير موجود", f"Status: {response.status_code if response else 'No response'}")
    
    # Test 7: Sorting with Pinned Posts
    print("\n📊 Test 7: اختبار الترتيب مع المنشورات المثبتة...")
    
    for sort_by in ["newest", "most_viewed", "most_engaged"]:
        print(f"   📊 اختبار ترتيب {sort_by}...")
        
        response = test_api_call("GET", f"/posts?sort_by={sort_by}")
        if response and response.status_code == 200:
            posts = response.json()
            if posts:
                # التحقق من أن المنشورات المثبتة تظهر أولاً حتى مع الترتيب
                pinned_posts = [post for post in posts if post.get("is_pinned") == True]
                if pinned_posts:
                    first_non_pinned_index = next((i for i, post in enumerate(posts) if not post.get("is_pinned")), len(posts))
                    if first_non_pinned_index >= len(pinned_posts):
                        print(f"     ✅ ترتيب {sort_by}: المنشورات المثبتة تظهر أولاً ({len(pinned_posts)} مثبت)")
                    else:
                        results.add_fail(f"ترتيب {sort_by}", "المنشورات المثبتة لا تظهر أولاً")
                else:
                    print(f"     ℹ️ لا توجد منشورات مثبتة في ترتيب {sort_by}")
        else:
            results.add_fail(f"ترتيب {sort_by}", f"Status: {response.status_code if response else 'No response'}")
    
    results.add_pass("الترتيب مع المنشورات المثبتة")
    
    print("\n✅ انتهى اختبار Pin/Unpin Posts!")

if __name__ == "__main__":
    try:
        run_pin_unpin_tests()
        results.summary()
        
        # تحديد حالة النجاح
        if results.failed == 0:
            print(f"\n🎉 جميع اختبارات Pin/Unpin نجحت!")
            exit(0)
        else:
            print(f"\n⚠️ فشل {results.failed} اختبار من أصل {results.passed + results.failed}")
            exit(1)
            
    except Exception as e:
        print(f"\n💥 خطأ في تشغيل اختبارات Pin/Unpin: {str(e)}")
        exit(1)