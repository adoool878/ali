#!/usr/bin/env python3
"""
اختبار شامل لميزة حذف المنشورات
Comprehensive test for delete post feature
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

print(f"🔗 Testing Backend URL: {API_URL}")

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

def test_api_call(method, endpoint, headers=None, json_data=None):
    """مساعد لاستدعاء API"""
    try:
        url = f"{API_URL}{endpoint}"
        response = requests.request(method, url, headers=headers, json=json_data, timeout=15)
        return response
    except Exception as e:
        print(f"❌ خطأ في الاتصال: {str(e)}")
        return None

def create_and_login_user(email_suffix=""):
    """إنشاء مستخدم جديد وتسجيل الدخول"""
    timestamp = str(int(time.time()))
    email = f"testuser{timestamp}{email_suffix}@example.com"
    
    user_data = {
        "email": email,
        "name": f"مستخدم اختبار {timestamp}",
        "password": "password123",
        "profile_country": "السعودية",
        "profile_specialty": "التجارة الإلكترونية",
        "gender": "male"
    }
    
    print(f"📝 إنشاء مستخدم: {email}")
    response = test_api_call("POST", "/auth/signup", json_data=user_data)
    
    if not response or response.status_code != 200:
        print(f"❌ فشل إنشاء المستخدم: {response.status_code if response else 'No response'}")
        return None, None, None
    
    user_info = response.json()
    print(f"✅ تم إنشاء المستخدم - ID: {user_info['id']}")
    
    # تسجيل الدخول
    login_data = {"email": email, "password": "password123"}
    response = test_api_call("POST", "/auth/login", json_data=login_data)
    
    if not response or response.status_code != 200:
        print(f"❌ فشل تسجيل الدخول: {response.status_code if response else 'No response'}")
        return None, None, None
    
    token = response.json()["access_token"]
    user_info = response.json()["user"]
    print(f"✅ تم تسجيل الدخول - الحالة: {user_info.get('approval_status')}")
    
    return token, user_info, email

def get_existing_posts():
    """الحصول على المنشورات الموجودة"""
    response = test_api_call("GET", "/posts?sort_by=newest")
    if response is not None and response.status_code == 200:
        return response.json()
    return []

def run_comprehensive_tests():
    """تشغيل الاختبارات الشاملة"""
    
    print("🚀 بدء الاختبار الشامل لميزة حذف المنشورات...")
    
    # اختبار 1: حذف منشور غير موجود
    print("\n🔍 اختبار 1: حذف منشور غير موجود")
    token, user_info, email = create_and_login_user("_test1")
    
    if token:
        headers = {"Authorization": f"Bearer {token}"}
        fake_post_id = "non-existent-post-12345"
        
        response = test_api_call("DELETE", f"/posts/{fake_post_id}", headers=headers)
        
        if response is not None and response.status_code == 404:
            results.add_pass("رفض حذف منشور غير موجود (404)")
        else:
            results.add_fail("رفض حذف منشور غير موجود", f"Status: {response.status_code if response else 'No response'}")
    else:
        results.add_fail("إنشاء مستخدم للاختبار الأول", "فشل في إنشاء المستخدم")
    
    # اختبار 2: حذف بدون توثيق
    print("\n🔒 اختبار 2: حذف بدون توثيق")
    existing_posts = get_existing_posts()
    
    if existing_posts:
        test_post_id = existing_posts[0]["id"]
        response = test_api_call("DELETE", f"/posts/{test_post_id}")
        
        if response is not None and response.status_code in [401, 403]:
            results.add_pass(f"رفض الحذف بدون توثيق ({response.status_code})")
        else:
            results.add_fail("رفض الحذف بدون توثيق", f"Status: {response.status_code if response else 'No response'}")
    else:
        results.add_fail("الحصول على منشور للاختبار", "لا توجد منشورات")
    
    # اختبار 3: محاولة حذف منشور مستخدم آخر
    print("\n🚫 اختبار 3: محاولة حذف منشور مستخدم آخر")
    token2, user_info2, email2 = create_and_login_user("_test3")
    
    if token2 and existing_posts:
        headers = {"Authorization": f"Bearer {token2}"}
        other_user_post_id = existing_posts[0]["id"]
        
        response = test_api_call("DELETE", f"/posts/{other_user_post_id}", headers=headers)
        
        if response is not None and response.status_code == 403:
            results.add_pass("رفض حذف منشور مستخدم آخر (403)")
        else:
            results.add_fail("رفض حذف منشور مستخدم آخر", f"Status: {response.status_code if response else 'No response'}")
    else:
        results.add_fail("إنشاء مستخدم للاختبار الثالث", "فشل في إنشاء المستخدم أو لا توجد منشورات")
    
    # اختبار 4: التحقق من endpoint DELETE موجود
    print("\n🔧 اختبار 4: التحقق من وجود DELETE endpoint")
    if token:
        headers = {"Authorization": f"Bearer {token}"}
        response = test_api_call("DELETE", f"/posts/test-endpoint-check", headers=headers)
        
        # يجب أن نحصل على 404 (منشور غير موجود) وليس 405 (method not allowed)
        if response is not None and response.status_code == 404:
            results.add_pass("DELETE endpoint موجود ويعمل")
        elif response is not None and response.status_code == 405:
            results.add_fail("DELETE endpoint غير موجود", "Method Not Allowed (405)")
        else:
            results.add_fail("فحص DELETE endpoint", f"Status: {response.status_code if response else 'No response'}")
    
    # اختبار 5: التحقق من رسائل الخطأ
    print("\n📝 اختبار 5: التحقق من رسائل الخطأ")
    if token:
        headers = {"Authorization": f"Bearer {token}"}
        response = test_api_call("DELETE", f"/posts/non-existent", headers=headers)
        
        if response is not None and response.status_code == 404:
            try:
                error_data = response.json()
                if "detail" in error_data and "غير موجود" in error_data["detail"]:
                    results.add_pass("رسالة خطأ صحيحة للمنشور غير الموجود")
                else:
                    results.add_fail("رسالة خطأ للمنشور غير الموجود", f"رسالة غير متوقعة: {error_data}")
            except:
                results.add_fail("تحليل رسالة الخطأ", "فشل في تحليل JSON")
        else:
            results.add_fail("الحصول على رسالة خطأ", f"Status: {response.status_code if response else 'No response'}")
    
    # اختبار 6: التحقق من التفويضات
    print("\n🛡️ اختبار 6: التحقق من التفويضات")
    if existing_posts and token2:
        headers = {"Authorization": f"Bearer {token2}"}
        response = test_api_call("DELETE", f"/posts/{existing_posts[0]['id']}", headers=headers)
        
        if response is not None and response.status_code == 403:
            try:
                error_data = response.json()
                if "detail" in error_data and ("صلاحية" in error_data["detail"] or "ليس لديك" in error_data["detail"]):
                    results.add_pass("رسالة خطأ صحيحة للتفويض")
                else:
                    results.add_pass("رفض التفويض (403) - رسالة مختلفة")
            except:
                results.add_pass("رفض التفويض (403)")
        else:
            results.add_fail("فحص التفويضات", f"Status: {response.status_code if response else 'No response'}")
    
    print("\n🏁 انتهاء الاختبارات الشاملة")

if __name__ == "__main__":
    try:
        run_comprehensive_tests()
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