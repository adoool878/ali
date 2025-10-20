#!/usr/bin/env python3
"""
اختبار شامل لجميع endpoints في Backend
Comprehensive testing of all Backend endpoints
"""

import requests
import json
import os
import time
import base64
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

def test_api_call(method, endpoint, headers=None, json_data=None, files=None):
    """مساعد لاستدعاء API مع معالجة الأخطاء"""
    try:
        url = f"{API_URL}{endpoint}"
        response = requests.request(method, url, headers=headers, json=json_data, files=files, timeout=60)
        return response
    except requests.exceptions.RequestException as e:
        print(f"❌ خطأ في الاتصال: {str(e)}")
        return None

def create_test_user(email, name, password, role="member"):
    """إنشاء مستخدم اختبار"""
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
        return response.json()
    elif response:
        print(f"❌ فشل إنشاء المستخدم {email}: Status {response.status_code}")
        try:
            print(f"   الاستجابة: {response.json()}")
        except:
            print(f"   النص: {response.text}")
    else:
        print(f"❌ لا توجد استجابة من الخادم لإنشاء المستخدم {email}")
    return None

def get_user_info(token):
    """الحصول على معلومات المستخدم الحالي"""
    headers = {"Authorization": f"Bearer {token}"}
    response = test_api_call("GET", "/auth/me", headers=headers)
    if response and response.status_code == 200:
        return response.json()
    return None

def login_user(email, password):
    """تسجيل دخول المستخدم"""
    login_data = {"email": email, "password": password}
    response = test_api_call("POST", "/auth/login", json_data=login_data)
    if response and response.status_code == 200:
        return response.json()["access_token"]
    return None

def create_test_post(token, title, body):
    """إنشاء منشور اختبار"""
    headers = {"Authorization": f"Bearer {token}"}
    post_data = {
        "title": title,
        "body_markdown": body,
        "visibility": "members"
    }
    
    response = test_api_call("POST", "/posts", headers=headers, json_data=post_data)
    if response and response.status_code == 200:
        return response.json()["id"]
    elif response:
        print(f"❌ فشل إنشاء المنشور: Status {response.status_code}")
        try:
            print(f"   الاستجابة: {response.json()}")
        except:
            print(f"   النص: {response.text}")
    return None

def add_comment_to_post(token, post_id, comment_text):
    """إضافة تعليق على منشور"""
    headers = {"Authorization": f"Bearer {token}"}
    comment_data = {"body_markdown": comment_text}
    
    response = test_api_call("POST", f"/posts/{post_id}/comments", headers=headers, json_data=comment_data)
    return response and response.status_code == 200

def add_reaction_to_post(token, post_id, reaction_type="like"):
    """إضافة تفاعل على منشور"""
    headers = {"Authorization": f"Bearer {token}"}
    
    response = test_api_call("POST", f"/posts/{post_id}/react?reaction_type={reaction_type}", headers=headers)
    return response and response.status_code == 200

def check_post_exists(post_id):
    """التحقق من وجود المنشور"""
    response = test_api_call("GET", f"/posts/{post_id}")
    return response and response.status_code == 200

def check_comments_exist(post_id):
    """التحقق من وجود تعليقات للمنشور"""
    response = test_api_call("GET", f"/posts/{post_id}/comments")
    if response and response.status_code == 200:
        return len(response.json()) > 0
    return False

def check_reactions_exist(post_id):
    """التحقق من وجود تفاعلات للمنشور"""
    response = test_api_call("GET", f"/posts/{post_id}/reactions")
    if response and response.status_code == 200:
        data = response.json()
        return data.get("total", 0) > 0
    return False

def run_delete_post_tests():
    """تشغيل اختبارات حذف المنشورات"""
    
    print("🚀 بدء اختبار ميزة حذف المنشورات...")
    
    # إنشاء مستخدمين للاختبار
    print("\n📝 إنشاء مستخدمين للاختبار...")
    
    # مستخدم عادي 1
    user1_email = "احمد.محمد@example.com"
    user1 = create_test_user(user1_email, "أحمد محمد", "password123")
    if not user1:
        results.add_fail("إنشاء المستخدم الأول", "فشل في إنشاء المستخدم")
        return
    
    # مستخدم عادي 2  
    user2_email = "فاطمة.علي@example.com"
    user2 = create_test_user(user2_email, "فاطمة علي", "password123")
    if not user2:
        results.add_fail("إنشاء المستخدم الثاني", "فشل في إنشاء المستخدم")
        return
    
    # إنشاء أدمن (يجب إنشاؤه يدوياً أو تعديل دوره)
    admin_email = "admin@example.com"
    admin_user = create_test_user(admin_email, "المدير العام", "admin123")
    if not admin_user:
        results.add_fail("إنشاء المدير", "فشل في إنشاء المدير")
        return
    
    print("✅ تم إنشاء المستخدمين بنجاح")
    
    # تسجيل دخول المستخدمين
    print("\n🔐 تسجيل دخول المستخدمين...")
    
    user1_token = login_user(user1_email, "password123")
    user2_token = login_user(user2_email, "password123")
    admin_token = login_user(admin_email, "admin123")
    
    if not all([user1_token, user2_token, admin_token]):
        results.add_fail("تسجيل الدخول", "فشل في تسجيل دخول أحد المستخدمين")
        return
    
    print("✅ تم تسجيل دخول جميع المستخدمين")
    
    # التحقق من حالة الموافقة للمستخدمين
    print("\n🔍 التحقق من حالة الموافقة للمستخدمين...")
    
    user1_info = get_user_info(user1_token)
    user2_info = get_user_info(user2_token)
    admin_info = get_user_info(admin_token)
    
    if user1_info:
        print(f"المستخدم الأول: {user1_info.get('approval_status', 'غير معروف')}")
    if user2_info:
        print(f"المستخدم الثاني: {user2_info.get('approval_status', 'غير معروف')}")
    if admin_info:
        print(f"المدير: {admin_info.get('approval_status', 'غير معروف')}")
    
    # إذا لم يكن المستخدمون معتمدين، سنحاول الاختبار مع المستخدمين الموجودين
    if (user1_info and user1_info.get('approval_status') != 'approved') or \
       (user2_info and user2_info.get('approval_status') != 'approved'):
        print("⚠️ المستخدمون غير معتمدين، سنحاول استخدام مستخدمين موجودين...")
        
        # محاولة استخدام مستخدمين موجودين ومعتمدين
        existing_users = [
            ("test@example.com", "password123"),
            ("user@example.com", "password123"),
            ("admin@test.com", "admin123")
        ]
        
        for email, password in existing_users:
            token = login_user(email, password)
            if token:
                user_info = get_user_info(token)
                if user_info and user_info.get('approval_status') == 'approved':
                    if not user1_token or user1_info.get('approval_status') != 'approved':
                        user1_token = token
                        user1_info = user_info
                        print(f"✅ استخدام مستخدم موجود: {email}")
                    elif not user2_token or user2_info.get('approval_status') != 'approved':
                        user2_token = token
                        user2_info = user_info
                        print(f"✅ استخدام مستخدم ثاني موجود: {email}")
                    break
    
    # اختبار 1: إنشاء منشور من المستخدم الأول
    print("\n📄 اختبار 1: إنشاء منشور من المستخدم الأول...")
    
    post1_id = create_test_post(
        user1_token, 
        "دليل شامل للتجارة الإلكترونية", 
        "هذا منشور تجريبي يحتوي على معلومات مفيدة حول التجارة الإلكترونية والتسويق الرقمي."
    )
    
    if not post1_id:
        results.add_fail("إنشاء المنشور الأول", "فشل في إنشاء المنشور")
        return
    
    results.add_pass("إنشاء المنشور الأول")
    
    # إضافة تعليقات وتفاعلات للمنشور
    print("💬 إضافة تعليقات وتفاعلات...")
    
    add_comment_to_post(user2_token, post1_id, "تعليق مفيد جداً، شكراً لك!")
    add_reaction_to_post(user2_token, post1_id, "like")
    add_reaction_to_post(user1_token, post1_id, "love")
    
    # اختبار 2: المستخدم يحذف منشوره الخاص (يجب أن ينجح)
    print("\n🗑️ اختبار 2: المستخدم يحذف منشوره الخاص...")
    
    headers = {"Authorization": f"Bearer {user1_token}"}
    response = test_api_call("DELETE", f"/posts/{post1_id}", headers=headers)
    
    if response and response.status_code == 200:
        results.add_pass("حذف المنشور من قبل صاحبه")
        
        # التحقق من حذف المنشور
        if not check_post_exists(post1_id):
            results.add_pass("التحقق من حذف المنشور")
        else:
            results.add_fail("التحقق من حذف المنشور", "المنشور ما زال موجوداً")
        
        # التحقق من حذف التعليقات
        if not check_comments_exist(post1_id):
            results.add_pass("التحقق من حذف التعليقات")
        else:
            results.add_fail("التحقق من حذف التعليقات", "التعليقات ما زالت موجودة")
        
        # التحقق من حذف التفاعلات
        if not check_reactions_exist(post1_id):
            results.add_pass("التحقق من حذف التفاعلات")
        else:
            results.add_fail("التحقق من حذف التفاعلات", "التفاعلات ما زالت موجودة")
    
    else:
        error_msg = f"Status: {response.status_code if response else 'No response'}"
        if response:
            try:
                error_msg += f", Response: {response.json()}"
            except:
                error_msg += f", Text: {response.text}"
        results.add_fail("حذف المنشور من قبل صاحبه", error_msg)
    
    # اختبار 3: محاولة حذف منشور غير موجود (يجب أن يفشل - 404)
    print("\n🔍 اختبار 3: محاولة حذف منشور غير موجود...")
    
    fake_post_id = "non-existent-post-id"
    response = test_api_call("DELETE", f"/posts/{fake_post_id}", headers=headers)
    
    if response and response.status_code == 404:
        results.add_pass("رفض حذف منشور غير موجود")
    else:
        error_msg = f"Expected 404, got {response.status_code if response else 'No response'}"
        results.add_fail("رفض حذف منشور غير موجود", error_msg)
    
    # اختبار 4: إنشاء منشور من المستخدم الثاني ومحاولة حذفه من المستخدم الأول (يجب أن يفشل - 403)
    print("\n🚫 اختبار 4: محاولة حذف منشور مستخدم آخر...")
    
    post2_id = create_test_post(
        user2_token,
        "نصائح في التسويق الرقمي",
        "منشور آخر من مستخدم مختلف يحتوي على نصائح مفيدة."
    )
    
    if post2_id:
        # محاولة حذف منشور المستخدم الثاني من قبل المستخدم الأول
        headers_user1 = {"Authorization": f"Bearer {user1_token}"}
        response = test_api_call("DELETE", f"/posts/{post2_id}", headers=headers_user1)
        
        if response and response.status_code == 403:
            results.add_pass("رفض حذف منشور مستخدم آخر")
        else:
            error_msg = f"Expected 403, got {response.status_code if response else 'No response'}"
            results.add_fail("رفض حذف منشور مستخدم آخر", error_msg)
        
        # اختبار 5: الأدمن يحذف منشور أي مستخدم (يجب أن ينجح)
        print("\n👑 اختبار 5: الأدمن يحذف منشور مستخدم آخر...")
        
        # ملاحظة: هذا الاختبار قد يفشل إذا لم يكن للمستخدم دور أدمن
        headers_admin = {"Authorization": f"Bearer {admin_token}"}
        response = test_api_call("DELETE", f"/posts/{post2_id}", headers=headers_admin)
        
        if response and response.status_code == 200:
            results.add_pass("الأدمن يحذف منشور مستخدم آخر")
        elif response and response.status_code == 403:
            results.add_fail("الأدمن يحذف منشور مستخدم آخر", "المستخدم ليس أدمن (متوقع في البيئة الاختبارية)")
        else:
            error_msg = f"Status: {response.status_code if response else 'No response'}"
            results.add_fail("الأدمن يحذف منشور مستخدم آخر", error_msg)
    
    else:
        results.add_fail("إنشاء المنشور الثاني", "فشل في إنشاء المنشور للاختبار")
    
    # اختبار 6: محاولة حذف بدون توثيق (يجب أن يفشل - 401)
    print("\n🔒 اختبار 6: محاولة حذف بدون توثيق...")
    
    post3_id = create_test_post(
        user1_token,
        "منشور للاختبار الأخير",
        "هذا منشور لاختبار الحذف بدون توثيق."
    )
    
    if post3_id:
        response = test_api_call("DELETE", f"/posts/{post3_id}")  # بدون headers
        
        if response and response.status_code == 401:
            results.add_pass("رفض الحذف بدون توثيق")
        else:
            error_msg = f"Expected 401, got {response.status_code if response else 'No response'}"
            results.add_fail("رفض الحذف بدون توثيق", error_msg)
    
    print("\n🏁 انتهاء اختبارات حذف المنشورات")

if __name__ == "__main__":
    try:
        run_delete_post_tests()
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