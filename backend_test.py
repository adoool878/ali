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
        print(f"❌ خطأ في الاتصال مع {url}: {str(e)}")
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

def run_comprehensive_backend_tests():
    """تشغيل اختبارات شاملة لجميع endpoints في Backend"""
    
    print("🚀 بدء الاختبار الشامل لجميع endpoints في Backend...")
    
    # متغيرات عامة للاختبار
    global user1_token, user2_token, admin_token, user1_info, user2_info, admin_info
    
    # 1. اختبار Authentication & Users
    test_authentication_and_users()
    
    # 2. اختبار Advanced Advertisement System (المطلوب في المراجعة)
    test_advanced_advertisement_system()
    
    # 3. اختبار Posts
    test_posts_functionality()
    
    # 4. اختبار Comments
    test_comments_functionality()
    
    # 5. اختبار Reactions
    test_reactions_functionality()
    
    # 6. اختبار Attachments
    test_attachments_functionality()
    
    # 7. اختبار AI Assistant
    test_ai_assistant_functionality()
    
    # 8. اختبار Pin/Unpin Posts Feature
    test_pin_unpin_posts_functionality()
    
    # 9. اختبار Admin Features
    test_admin_features()

def test_authentication_and_users():
    """اختبار Authentication & Users"""
    global user1_token, user2_token, admin_token, user1_info, user2_info, admin_info
    
    print("\n" + "="*60)
    print("🔐 اختبار Authentication & Users")
    print("="*60)
    
    # تسجيل مستخدم جديد
    print("\n📝 اختبار تسجيل مستخدم جديد...")
    
    user1_email = "mohamed.ahmed@test.com"
    user_data = {
        "email": user1_email,
        "name": "محمد أحمد",
        "password": "password123",
        "profile_country": "السعودية",
        "profile_specialty": "التجارة الإلكترونية",
        "gender": "male"
    }
    
    response = test_api_call("POST", "/auth/signup", json_data=user_data)
    if response and response.status_code == 200:
        results.add_pass("تسجيل مستخدم جديد")
        user1_data = response.json()
    else:
        results.add_fail("تسجيل مستخدم جديد", f"Status: {response.status_code if response else 'No response'}")
        return
    
    # تسجيل دخول
    print("\n🔑 اختبار تسجيل الدخول...")
    
    login_data = {"email": user1_email, "password": "password123"}
    response = test_api_call("POST", "/auth/login", json_data=login_data)
    if response and response.status_code == 200:
        results.add_pass("تسجيل الدخول")
        login_response = response.json()
        user1_token = login_response["access_token"]
        user1_info = login_response["user"]
    else:
        results.add_fail("تسجيل الدخول", f"Status: {response.status_code if response else 'No response'}")
        return
    
    # الحصول على معلومات المستخدم الحالي
    print("\n👤 اختبار الحصول على معلومات المستخدم...")
    
    headers = {"Authorization": f"Bearer {user1_token}"}
    response = test_api_call("GET", "/auth/me", headers=headers)
    if response and response.status_code == 200:
        results.add_pass("الحصول على معلومات المستخدم")
    else:
        results.add_fail("الحصول على معلومات المستخدم", f"Status: {response.status_code if response else 'No response'}")
    
    # تحديث الملف الشخصي
    print("\n✏️ اختبار تحديث الملف الشخصي...")
    
    update_data = {
        "name": "محمد أحمد المحدث",
        "profile_country": "الإمارات",
        "profile_specialty": "التسويق الرقمي"
    }
    response = test_api_call("PATCH", "/auth/profile", headers=headers, json_data=update_data)
    if response and response.status_code == 200:
        results.add_pass("تحديث الملف الشخصي")
    else:
        results.add_fail("تحديث الملف الشخصي", f"Status: {response.status_code if response else 'No response'}")
    
    # تغيير كلمة المرور
    print("\n🔒 اختبار تغيير كلمة المرور...")
    
    change_password_data = {
        "current_password": "password123",
        "new_password": "newpassword123"
    }
    response = test_api_call("POST", "/users/change-password", headers=headers, json_data=change_password_data)
    if response and response.status_code == 200:
        results.add_pass("تغيير كلمة المرور")
    else:
        results.add_fail("تغيير كلمة المرور", f"Status: {response.status_code if response else 'No response'}")
    
    # إنشاء مستخدم ثاني للاختبارات
    user2_email = "fatima.ali@test.com"
    user2_data = {
        "email": user2_email,
        "name": "فاطمة علي",
        "password": "password123",
        "profile_country": "مصر",
        "profile_specialty": "الذكاء الاصطناعي",
        "gender": "female"
    }
    
    response = test_api_call("POST", "/auth/signup", json_data=user2_data)
    if response and response.status_code == 200:
        # تسجيل دخول المستخدم الثاني
        login_data2 = {"email": user2_email, "password": "password123"}
        response = test_api_call("POST", "/auth/login", json_data=login_data2)
        if response and response.status_code == 200:
            login_response2 = response.json()
            user2_token = login_response2["access_token"]
            user2_info = login_response2["user"]
    
    # اختبار تسجيل دخول admin المطلوب في المراجعة
    print("\n👑 اختبار تسجيل دخول admin@test.com...")
    
    admin_login_data = {"email": "admin@test.com", "password": "admin123"}
    response = test_api_call("POST", "/auth/login", json_data=admin_login_data)
    if response and response.status_code == 200:
        token = response.json()["access_token"]
        # التحقق من دور المستخدم
        headers = {"Authorization": f"Bearer {token}"}
        response = test_api_call("GET", "/auth/me", headers=headers)
        if response and response.status_code == 200:
            user_info = response.json()
            if user_info.get("role") in ["admin", "moderator"] and user_info.get("approval_status") == "approved":
                admin_token = token
                admin_info = user_info
                results.add_pass("تسجيل دخول admin@test.com مع التحقق من approved")
                print(f"✅ تم تسجيل دخول admin بنجاح - الدور: {user_info.get('role')}, الحالة: {user_info.get('approval_status')}")
            else:
                results.add_fail("تسجيل دخول admin@test.com", f"المستخدم ليس admin أو غير موافق عليه - الدور: {user_info.get('role')}, الحالة: {user_info.get('approval_status')}")
        else:
            results.add_fail("التحقق من معلومات admin", f"Status: {response.status_code if response else 'No response'}")
    else:
        results.add_fail("تسجيل دخول admin@test.com", f"Status: {response.status_code if response else 'No response'}")
    
        # محاولة استخدام مستخدمين admin آخرين كبديل
        for email, password in existing_admin_credentials:
            login_data = {"email": email, "password": password}
            response = test_api_call("POST", "/auth/login", json_data=login_data)
            if response and response.status_code == 200:
                token = response.json()["access_token"]
                # التحقق من دور المستخدم
                headers = {"Authorization": f"Bearer {token}"}
                response = test_api_call("GET", "/auth/me", headers=headers)
                if response and response.status_code == 200:
                    user_info = response.json()
                    if user_info.get("role") in ["admin", "moderator"]:
                        admin_token = token
                        admin_info = user_info
                        print(f"✅ تم العثور على مستخدم admin بديل: {email}")
                        break
    
    # الموافقة على المستخدمين الجدد إذا كان لدينا admin
    if admin_token and user1_info and user1_info.get("approval_status") == "pending":
        print("\n✅ الموافقة على المستخدم الأول...")
        admin_headers = {"Authorization": f"Bearer {admin_token}"}
        response = test_api_call("POST", f"/users/{user1_info['id']}/approve", headers=admin_headers)
        if response and response.status_code == 200:
            user1_info["approval_status"] = "approved"
            print("✅ تمت الموافقة على المستخدم الأول")
    
    if admin_token and user2_info and user2_info.get("approval_status") == "pending":
        print("\n✅ الموافقة على المستخدم الثاني...")
        admin_headers = {"Authorization": f"Bearer {admin_token}"}
        response = test_api_call("POST", f"/users/{user2_info['id']}/approve", headers=admin_headers)
        if response and response.status_code == 200:
            user2_info["approval_status"] = "approved"
            print("✅ تمت الموافقة على المستخدم الثاني")

def test_posts_functionality():
    """اختبار Posts functionality"""
    
    print("\n" + "="*60)
    print("📄 اختبار Posts")
    print("="*60)
    
    if not user1_token:
        results.add_fail("اختبار Posts", "لا يوجد token للمستخدم الأول")
        return
    
    headers = {"Authorization": f"Bearer {user1_token}"}
    
    # إنشاء منشور عادي
    print("\n📝 اختبار إنشاء منشور عادي...")
    
    post_data = {
        "title": "دليل شامل للتجارة الإلكترونية",
        "body_markdown": "هذا منشور تجريبي يحتوي على معلومات مفيدة حول التجارة الإلكترونية والتسويق الرقمي.",
        "post_type": "post",
        "visibility": "members"
    }
    
    response = test_api_call("POST", "/posts", headers=headers, json_data=post_data)
    if response and response.status_code == 200:
        results.add_pass("إنشاء منشور عادي")
        normal_post_id = response.json()["id"]
    else:
        results.add_fail("إنشاء منشور عادي", f"Status: {response.status_code if response else 'No response'}")
        return
    
    # إنشاء منشور نوع "question"
    print("\n❓ اختبار إنشاء منشور نوع question...")
    
    question_data = {
        "title": "كيف أبدأ في التجارة الإلكترونية؟",
        "body_markdown": "أريد أن أبدأ مشروع تجارة إلكترونية، ما هي أفضل الطرق والمنصات؟",
        "post_type": "question",
        "visibility": "members"
    }
    
    response = test_api_call("POST", "/posts", headers=headers, json_data=question_data)
    if response and response.status_code == 200:
        results.add_pass("إنشاء منشور نوع question")
        question_post_id = response.json()["id"]
    else:
        results.add_fail("إنشاء منشور نوع question", f"Status: {response.status_code if response else 'No response'}")
    
    # إنشاء منشور نوع "discussion"
    print("\n💬 اختبار إنشاء منشور نوع discussion...")
    
    discussion_data = {
        "title": "مناقشة: مستقبل الذكاء الاصطناعي في التجارة",
        "body_markdown": "ما رأيكم في تأثير الذكاء الاصطناعي على مستقبل التجارة الإلكترونية؟",
        "post_type": "discussion",
        "visibility": "members"
    }
    
    response = test_api_call("POST", "/posts", headers=headers, json_data=discussion_data)
    if response and response.status_code == 200:
        results.add_pass("إنشاء منشور نوع discussion")
        discussion_post_id = response.json()["id"]
    else:
        results.add_fail("إنشاء منشور نوع discussion", f"Status: {response.status_code if response else 'No response'}")
    
    # جلب جميع المنشورات
    print("\n📋 اختبار جلب جميع المنشورات...")
    
    response = test_api_call("GET", "/posts")
    if response and response.status_code == 200:
        results.add_pass("جلب جميع المنشورات")
        posts = response.json()
        print(f"   تم جلب {len(posts)} منشور")
    else:
        results.add_fail("جلب جميع المنشورات", f"Status: {response.status_code if response else 'No response'}")
    
    # الفلترة حسب post_type
    print("\n🔍 اختبار الفلترة حسب post_type...")
    
    response = test_api_call("GET", "/posts?post_type=question")
    if response and response.status_code == 200:
        results.add_pass("الفلترة حسب post_type")
        filtered_posts = response.json()
        print(f"   تم جلب {len(filtered_posts)} منشور من نوع question")
    else:
        results.add_fail("الفلترة حسب post_type", f"Status: {response.status_code if response else 'No response'}")
    
    # الترتيب (newest, most_viewed, most_engaged)
    print("\n📊 اختبار الترتيب...")
    
    for sort_type in ["newest", "most_viewed", "most_engaged"]:
        response = test_api_call("GET", f"/posts?sort_by={sort_type}")
        if response and response.status_code == 200:
            results.add_pass(f"الترتيب حسب {sort_type}")
        else:
            results.add_fail(f"الترتيب حسب {sort_type}", f"Status: {response.status_code if response else 'No response'}")
    
    # عرض منشور واحد
    print("\n👁️ اختبار عرض منشور واحد...")
    
    response = test_api_call("GET", f"/posts/{normal_post_id}")
    if response and response.status_code == 200:
        results.add_pass("عرض منشور واحد")
    else:
        results.add_fail("عرض منشور واحد", f"Status: {response.status_code if response else 'No response'}")
    
    # تسجيل مشاهدة
    print("\n👀 اختبار تسجيل مشاهدة...")
    
    response = test_api_call("POST", f"/posts/{normal_post_id}/view")
    if response and response.status_code == 200:
        results.add_pass("تسجيل مشاهدة")
    else:
        results.add_fail("تسجيل مشاهدة", f"Status: {response.status_code if response else 'No response'}")
    
    # حذف منشور (من المؤلف)
    print("\n🗑️ اختبار حذف منشور من المؤلف...")
    
    response = test_api_call("DELETE", f"/posts/{normal_post_id}", headers=headers)
    if response and response.status_code == 200:
        results.add_pass("حذف منشور من المؤلف")
    else:
        results.add_fail("حذف منشور من المؤلف", f"Status: {response.status_code if response else 'No response'}")

def test_comments_functionality():
    """اختبار Comments functionality"""
    
    print("\n" + "="*60)
    print("💬 اختبار Comments")
    print("="*60)
    
    if not user1_token or not user2_token:
        results.add_fail("اختبار Comments", "لا يوجد tokens للمستخدمين")
        return
    
    # إنشاء منشور للاختبار
    headers1 = {"Authorization": f"Bearer {user1_token}"}
    post_data = {
        "title": "منشور لاختبار التعليقات",
        "body_markdown": "هذا منشور لاختبار وظائف التعليقات",
        "post_type": "post",
        "visibility": "members"
    }
    
    response = test_api_call("POST", "/posts", headers=headers1, json_data=post_data)
    if not (response and response.status_code == 200):
        results.add_fail("إنشاء منشور للتعليقات", "فشل في إنشاء المنشور")
        return
    
    post_id = response.json()["id"]
    
    # إضافة تعليق
    print("\n✍️ اختبار إضافة تعليق...")
    
    headers2 = {"Authorization": f"Bearer {user2_token}"}
    comment_data = {"body_markdown": "هذا تعليق مفيد جداً، شكراً لك على المشاركة!"}
    
    response = test_api_call("POST", f"/posts/{post_id}/comments", headers=headers2, json_data=comment_data)
    if response and response.status_code == 200:
        results.add_pass("إضافة تعليق")
        comment_id = response.json()["id"]
    else:
        results.add_fail("إضافة تعليق", f"Status: {response.status_code if response else 'No response'}")
        return
    
    # جلب تعليقات منشور
    print("\n📖 اختبار جلب تعليقات منشور...")
    
    response = test_api_call("GET", f"/posts/{post_id}/comments")
    if response and response.status_code == 200:
        results.add_pass("جلب تعليقات منشور")
        comments = response.json()
        print(f"   تم جلب {len(comments)} تعليق")
    else:
        results.add_fail("جلب تعليقات منشور", f"Status: {response.status_code if response else 'No response'}")
    
    # التحقق من زيادة عدد التعليقات في المنشور
    print("\n🔢 اختبار زيادة عدد التعليقات...")
    
    response = test_api_call("GET", f"/posts/{post_id}")
    if response and response.status_code == 200:
        post_data = response.json()
        if post_data.get("comments_count", 0) > 0:
            results.add_pass("زيادة عدد التعليقات")
        else:
            results.add_fail("زيادة عدد التعليقات", "عدد التعليقات لم يزد")
    else:
        results.add_fail("التحقق من عدد التعليقات", f"Status: {response.status_code if response else 'No response'}")

def test_reactions_functionality():
    """اختبار Reactions functionality"""
    
    print("\n" + "="*60)
    print("👍 اختبار Reactions")
    print("="*60)
    
    if not user1_token or not user2_token:
        results.add_fail("اختبار Reactions", "لا يوجد tokens للمستخدمين")
        return
    
    # إنشاء منشور للاختبار
    headers1 = {"Authorization": f"Bearer {user1_token}"}
    post_data = {
        "title": "منشور لاختبار التفاعلات",
        "body_markdown": "هذا منشور لاختبار وظائف التفاعلات",
        "post_type": "post",
        "visibility": "members"
    }
    
    response = test_api_call("POST", "/posts", headers=headers1, json_data=post_data)
    if not (response and response.status_code == 200):
        results.add_fail("إنشاء منشور للتفاعلات", "فشل في إنشاء المنشور")
        return
    
    post_id = response.json()["id"]
    
    # إضافة reaction
    print("\n❤️ اختبار إضافة reaction...")
    
    headers2 = {"Authorization": f"Bearer {user2_token}"}
    response = test_api_call("POST", f"/posts/{post_id}/react?reaction_type=like", headers=headers2)
    if response and response.status_code == 200:
        results.add_pass("إضافة reaction")
    else:
        results.add_fail("إضافة reaction", f"Status: {response.status_code if response else 'No response'}")
    
    # تغيير reaction
    print("\n🔄 اختبار تغيير reaction...")
    
    response = test_api_call("POST", f"/posts/{post_id}/react?reaction_type=love", headers=headers2)
    if response and response.status_code == 200:
        results.add_pass("تغيير reaction")
    else:
        results.add_fail("تغيير reaction", f"Status: {response.status_code if response else 'No response'}")
    
    # جلب reactions
    print("\n📊 اختبار جلب reactions...")
    
    response = test_api_call("GET", f"/posts/{post_id}/reactions", headers=headers2)
    if response and response.status_code == 200:
        results.add_pass("جلب reactions")
        reactions_data = response.json()
        print(f"   إجمالي التفاعلات: {reactions_data.get('total', 0)}")
    else:
        results.add_fail("جلب reactions", f"Status: {response.status_code if response else 'No response'}")
    
    # حذف reaction
    print("\n🗑️ اختبار حذف reaction...")
    
    response = test_api_call("DELETE", f"/posts/{post_id}/react", headers=headers2)
    if response and response.status_code == 200:
        results.add_pass("حذف reaction")
    else:
        results.add_fail("حذف reaction", f"Status: {response.status_code if response else 'No response'}")

def test_attachments_functionality():
    """اختبار Attachments functionality مع التركيز على مشكلة التحميل"""
    
    print("\n" + "="*60)
    print("📎 اختبار Attachments - Debug Download Issues")
    print("="*60)
    
    if not admin_token:
        results.add_fail("اختبار Attachments", "لا يوجد admin token للاختبار")
        return
    
    # استخدام admin token للاختبار
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Test 1: List All Posts and Find Attachments
    print("\n📋 Test 1: جلب جميع المنشورات والبحث عن المرفقات...")
    
    response = test_api_call("GET", "/posts")
    if not (response and response.status_code == 200):
        results.add_fail("جلب المنشورات", f"Status: {response.status_code if response else 'No response'}")
        return
    
    posts = response.json()
    print(f"   تم جلب {len(posts)} منشور")
    
    # البحث عن منشورات تحتوي على مرفقات
    posts_with_attachments = []
    attachment_ids = []
    
    for post in posts:
        post_id = post["id"]
        response = test_api_call("GET", f"/posts/{post_id}/attachments")
        if response and response.status_code == 200:
            attachments = response.json()
            if attachments:
                posts_with_attachments.append(post_id)
                for att in attachments:
                    attachment_ids.append(att["id"])
                print(f"   📎 المنشور {post_id}: {len(attachments)} مرفق")
    
    print(f"   إجمالي المرفقات الموجودة: {len(attachment_ids)}")
    
    if not attachment_ids:
        # إنشاء منشور جديد مع مرفق للاختبار
        print("\n📝 إنشاء منشور جديد مع مرفق للاختبار...")
        
        post_data = {
            "title": "منشور اختبار تحميل المرفقات",
            "body_markdown": "هذا منشور لاختبار مشكلة تحميل المرفقات المبلغ عنها",
            "post_type": "post",
            "visibility": "members"
        }
        
        response = test_api_call("POST", "/posts", headers=headers, json_data=post_data)
        if not (response and response.status_code == 200):
            results.add_fail("إنشاء منشور للاختبار", "فشل في إنشاء المنشور")
            return
        
        post_id = response.json()["id"]
        
        # رفع صورة اختبار
        print("   🖼️ رفع صورة اختبار...")
        
        # إنشاء صورة PNG صغيرة حقيقية
        fake_image_data = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChAI9jU77mgAAAABJRU5ErkJggg==")
        
        files = {
            'file': ('test_download_image.png', fake_image_data, 'image/png')
        }
        
        try:
            url = f"{API_URL}/posts/{post_id}/attachments/upload"
            response = requests.post(url, headers=headers, files=files, timeout=60)
            if response and response.status_code == 200:
                results.add_pass("رفع صورة اختبار")
                attachment_data = response.json()
                attachment_ids = [attachment_data.get("id")]
                print(f"   ✅ تم رفع المرفق: {attachment_ids[0]}")
            else:
                results.add_fail("رفع صورة اختبار", f"Status: {response.status_code if response else 'No response'}")
                return
        except Exception as e:
            results.add_fail("رفع صورة اختبار", f"خطأ في الاتصال: {str(e)}")
            return
    
    # Test 2: Download Attachment - Main Test
    print(f"\n⬇️ Test 2: اختبار تحميل المرفقات ({len(attachment_ids)} مرفق)...")
    
    successful_downloads = 0
    failed_downloads = 0
    
    for i, attachment_id in enumerate(attachment_ids[:5]):  # اختبار أول 5 مرفقات فقط
        print(f"\n   📎 اختبار المرفق {i+1}: {attachment_id}")
        
        # التحقق من metadata المرفق أولاً
        print(f"     🔍 فحص metadata المرفق...")
        
        try:
            # جلب معلومات المرفق من قاعدة البيانات مباشرة
            import pymongo
            from motor.motor_asyncio import AsyncIOMotorClient
            import asyncio
            
            async def check_attachment_in_db():
                mongo_url = "mongodb://localhost:27017"
                client = AsyncIOMotorClient(mongo_url)
                db = client["arabic_community"]
                attachment = await db.attachments.find_one({"id": attachment_id}, {"_id": 0})
                client.close()
                return attachment
            
            # تشغيل الفحص
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            attachment_doc = loop.run_until_complete(check_attachment_in_db())
            loop.close()
            
            if attachment_doc:
                print(f"     ✅ المرفق موجود في قاعدة البيانات")
                print(f"     📄 النوع: {attachment_doc.get('kind')}")
                print(f"     📏 الحجم: {attachment_doc.get('file_size')} bytes")
                print(f"     🎭 MIME: {attachment_doc.get('mime_type')}")
                
                file_data_field = attachment_doc.get("file_data", "")
                if len(file_data_field) < 500 and ("/" in file_data_field or file_data_field.endswith(('.mp4', '.mov', '.jpg', '.jpeg', '.png', '.webm', '.pdf'))):
                    print(f"     💾 نظام الملفات: filename = {file_data_field}")
                    
                    # التحقق من وجود الملف
                    from pathlib import Path
                    file_path = Path("/app/backend/uploads") / file_data_field
                    if file_path.exists():
                        print(f"     ✅ الملف موجود على الخادم: {file_path}")
                        print(f"     📏 حجم الملف الفعلي: {file_path.stat().st_size} bytes")
                    else:
                        print(f"     ❌ الملف غير موجود على الخادم: {file_path}")
                        results.add_fail(f"وجود الملف {attachment_id}", f"الملف غير موجود: {file_path}")
                        failed_downloads += 1
                        continue
                else:
                    print(f"     💾 نظام قديم: base64 data ({len(file_data_field)} chars)")
            else:
                print(f"     ❌ المرفق غير موجود في قاعدة البيانات")
                results.add_fail(f"وجود المرفق {attachment_id}", "غير موجود في قاعدة البيانات")
                failed_downloads += 1
                continue
                
        except Exception as e:
            print(f"     ❌ خطأ في فحص قاعدة البيانات: {str(e)}")
        
        # اختبار تحميل المرفق
        print(f"     ⬇️ محاولة تحميل المرفق...")
        
        try:
            response = test_api_call("GET", f"/attachments/{attachment_id}/download")
            
            if response:
                print(f"     📊 Status Code: {response.status_code}")
                print(f"     📋 Headers: {dict(response.headers)}")
                
                if response.status_code == 200:
                    content_length = len(response.content)
                    content_type = response.headers.get('content-type', 'unknown')
                    
                    print(f"     ✅ تحميل ناجح!")
                    print(f"     📏 حجم المحتوى: {content_length} bytes")
                    print(f"     🎭 Content-Type: {content_type}")
                    
                    # التحقق من أن المحتوى ليس فارغاً
                    if content_length > 0:
                        successful_downloads += 1
                        results.add_pass(f"تحميل المرفق {attachment_id}")
                    else:
                        print(f"     ⚠️ المحتوى فارغ!")
                        results.add_fail(f"تحميل المرفق {attachment_id}", "المحتوى فارغ")
                        failed_downloads += 1
                        
                elif response.status_code == 404:
                    print(f"     ❌ المرفق غير موجود (404)")
                    results.add_fail(f"تحميل المرفق {attachment_id}", "404 - المرفق غير موجود")
                    failed_downloads += 1
                    
                elif response.status_code == 500:
                    print(f"     ❌ خطأ خادم (500)")
                    try:
                        error_detail = response.json().get("detail", "خطأ غير محدد")
                        print(f"     📝 تفاصيل الخطأ: {error_detail}")
                        results.add_fail(f"تحميل المرفق {attachment_id}", f"500 - {error_detail}")
                    except:
                        results.add_fail(f"تحميل المرفق {attachment_id}", "500 - خطأ خادم")
                    failed_downloads += 1
                    
                else:
                    print(f"     ❌ خطأ غير متوقع: {response.status_code}")
                    try:
                        error_text = response.text[:200]
                        print(f"     📝 نص الاستجابة: {error_text}")
                    except:
                        pass
                    results.add_fail(f"تحميل المرفق {attachment_id}", f"Status: {response.status_code}")
                    failed_downloads += 1
            else:
                print(f"     ❌ لا توجد استجابة من الخادم")
                results.add_fail(f"تحميل المرفق {attachment_id}", "لا توجد استجابة")
                failed_downloads += 1
                
        except Exception as e:
            print(f"     ❌ خطأ في الاتصال: {str(e)}")
            results.add_fail(f"تحميل المرفق {attachment_id}", f"خطأ اتصال: {str(e)}")
            failed_downloads += 1
    
    # Test 3: Create New Post with Image and Test Download
    print(f"\n📝 Test 3: إنشاء منشور جديد مع صورة واختبار التحميل الفوري...")
    
    # إنشاء منشور جديد
    post_data = {
        "title": "اختبار التحميل الفوري للمرفقات",
        "body_markdown": "هذا منشور لاختبار التحميل الفوري للمرفقات المرفوعة حديثاً",
        "post_type": "post",
        "visibility": "members"
    }
    
    response = test_api_call("POST", "/posts", headers=headers, json_data=post_data)
    if response and response.status_code == 200:
        new_post_id = response.json()["id"]
        print(f"   ✅ تم إنشاء منشور جديد: {new_post_id}")
        
        # رفع صورة جديدة
        print("   🖼️ رفع صورة جديدة...")
        
        # إنشاء صورة أكبر قليلاً للاختبار
        larger_image_data = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAYAAABytg0kAAAAFklEQVR42mNkYGBgYGBgYGBgYGBgYAAABQABDQottAAAAABJRU5ErkJggg==")
        
        files = {
            'file': ('fresh_test_image.png', larger_image_data, 'image/png')
        }
        
        try:
            url = f"{API_URL}/posts/{new_post_id}/attachments/upload"
            response = requests.post(url, headers=headers, files=files, timeout=60)
            if response and response.status_code == 200:
                fresh_attachment_data = response.json()
                fresh_attachment_id = fresh_attachment_data.get("id")
                print(f"   ✅ تم رفع المرفق الجديد: {fresh_attachment_id}")
                
                # اختبار التحميل الفوري
                print("   ⬇️ اختبار التحميل الفوري...")
                
                response = test_api_call("GET", f"/attachments/{fresh_attachment_id}/download")
                if response and response.status_code == 200:
                    content_length = len(response.content)
                    print(f"   ✅ التحميل الفوري نجح! الحجم: {content_length} bytes")
                    results.add_pass("التحميل الفوري للمرفق الجديد")
                else:
                    print(f"   ❌ فشل التحميل الفوري: Status {response.status_code if response else 'No response'}")
                    results.add_fail("التحميل الفوري للمرفق الجديد", f"Status: {response.status_code if response else 'No response'}")
                    
            else:
                results.add_fail("رفع المرفق الجديد", f"Status: {response.status_code if response else 'No response'}")
                
        except Exception as e:
            results.add_fail("رفع المرفق الجديد", f"خطأ: {str(e)}")
    else:
        results.add_fail("إنشاء منشور جديد للاختبار", f"Status: {response.status_code if response else 'No response'}")
    
    # Test 4: Check /app/uploads/ Directory
    print(f"\n📁 Test 4: فحص مجلد /app/uploads/...")
    
    try:
        from pathlib import Path
        uploads_dir = Path("/app/backend/uploads")
        
        if uploads_dir.exists():
            files_in_uploads = list(uploads_dir.glob("*"))
            print(f"   📁 مجلد uploads موجود: {uploads_dir}")
            print(f"   📄 عدد الملفات: {len(files_in_uploads)}")
            
            for file_path in files_in_uploads[:10]:  # أول 10 ملفات
                if file_path.is_file():
                    file_size = file_path.stat().st_size
                    print(f"     📄 {file_path.name}: {file_size} bytes")
                    
            results.add_pass("فحص مجلد uploads")
        else:
            print(f"   ❌ مجلد uploads غير موجود: {uploads_dir}")
            results.add_fail("فحص مجلد uploads", "المجلد غير موجود")
            
    except Exception as e:
        print(f"   ❌ خطأ في فحص مجلد uploads: {str(e)}")
        results.add_fail("فحص مجلد uploads", f"خطأ: {str(e)}")
    
    # ملخص النتائج
    print(f"\n📊 ملخص اختبار تحميل المرفقات:")
    print(f"   ✅ تحميلات ناجحة: {successful_downloads}")
    print(f"   ❌ تحميلات فاشلة: {failed_downloads}")
    print(f"   📊 معدل النجاح: {(successful_downloads/(successful_downloads+failed_downloads)*100):.1f}%" if (successful_downloads+failed_downloads) > 0 else "   📊 لا توجد اختبارات")
    
    if failed_downloads > 0:
        results.add_fail("اختبار تحميل المرفقات الشامل", f"{failed_downloads} من {successful_downloads+failed_downloads} تحميلات فشلت")
    else:
        results.add_pass("اختبار تحميل المرفقات الشامل")

def test_ai_assistant_functionality():
    """اختبار AI Assistant functionality"""
    
    print("\n" + "="*60)
    print("🤖 اختبار AI Assistant")
    print("="*60)
    
    if not user1_token:
        results.add_fail("اختبار AI Assistant", "لا يوجد token للمستخدم")
        return
    
    headers = {"Authorization": f"Bearer {user1_token}"}
    
    # إنشاء محادثة جديدة وإرسال رسالة
    print("\n💬 اختبار إنشاء محادثة وإرسال رسالة...")
    
    ai_request = {
        "message": "ما هي أفضل استراتيجيات التسويق الرقمي للمتاجر الإلكترونية؟",
        "category": None,
        "tags": None
    }
    
    response = test_api_call("POST", "/ai/ask", headers=headers, json_data=ai_request)
    if response and response.status_code == 200:
        results.add_pass("إنشاء محادثة وإرسال رسالة")
        ai_response = response.json()
        conversation_id = ai_response.get("conversation_id")
        answer = ai_response.get("answer", "")
        
        # التحقق من أن الرد باللغة العربية
        if any(ord(char) > 127 for char in answer):  # يحتوي على أحرف غير ASCII (عربية)
            results.add_pass("الرد باللغة العربية")
        else:
            results.add_fail("الرد باللغة العربية", "الرد ليس باللغة العربية")
            
        print(f"   طول الرد: {len(answer)} حرف")
    else:
        results.add_fail("إنشاء محادثة وإرسال رسالة", f"Status: {response.status_code if response else 'No response'}")
        conversation_id = None
    
    # إرسال رسالة أخرى في نفس المحادثة
    if conversation_id:
        print("\n🔄 اختبار إرسال رسالة في محادثة موجودة...")
        
        ai_request2 = {
            "message": "هل يمكنك إعطائي مثال عملي؟",
            "conversation_id": conversation_id
        }
        
        response = test_api_call("POST", "/ai/ask", headers=headers, json_data=ai_request2)
        if response and response.status_code == 200:
            results.add_pass("إرسال رسالة في محادثة موجودة")
        else:
            results.add_fail("إرسال رسالة في محادثة موجودة", f"Status: {response.status_code if response else 'No response'}")
    
    # جلب المحادثات
    print("\n📋 اختبار جلب المحادثات...")
    
    response = test_api_call("GET", "/ai/conversations", headers=headers)
    if response and response.status_code == 200:
        results.add_pass("جلب المحادثات")
        conversations = response.json()
        print(f"   تم جلب {len(conversations)} محادثة")
    else:
        results.add_fail("جلب المحادثات", f"Status: {response.status_code if response else 'No response'}")
    
    # جلب رسائل المحادثة
    if conversation_id:
        print("\n💬 اختبار جلب رسائل المحادثة...")
        
        response = test_api_call("GET", f"/ai/conversations/{conversation_id}/messages", headers=headers)
        if response and response.status_code == 200:
            results.add_pass("جلب رسائل المحادثة")
            messages = response.json()
            print(f"   تم جلب {len(messages)} رسالة")
        else:
            results.add_fail("جلب رسائل المحادثة", f"Status: {response.status_code if response else 'No response'}")

def test_pin_unpin_posts_functionality():
    """اختبار Pin/Unpin Posts functionality"""
    
    print("\n" + "="*60)
    print("📌 اختبار Pin/Unpin Posts")
    print("="*60)
    
    if not admin_token:
        print("⚠️ لا يوجد مستخدم admin متاح، سيتم تخطي اختبارات Pin/Unpin")
        results.add_fail("اختبار Pin/Unpin Posts", "لا يوجد مستخدم admin متاح")
        return
    
    if not user1_token:
        results.add_fail("اختبار Pin/Unpin Posts", "لا يوجد token للمستخدم")
        return
    
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    user_headers = {"Authorization": f"Bearer {user1_token}"}
    
    # إنشاء عدة منشورات للاختبار
    print("\n📝 إنشاء منشورات للاختبار...")
    
    post_ids = []
    post_types = ["post", "question", "discussion"]
    
    for i, post_type in enumerate(post_types):
        post_data = {
            "title": f"منشور اختبار {i+1} - نوع {post_type}",
            "body_markdown": f"هذا منشور اختبار رقم {i+1} من نوع {post_type} لاختبار ميزة التثبيت",
            "post_type": post_type,
            "visibility": "members"
        }
        
        response = test_api_call("POST", "/posts", headers=user_headers, json_data=post_data)
        if response and response.status_code == 200:
            post_id = response.json()["id"]
            post_ids.append(post_id)
            print(f"   ✅ تم إنشاء منشور {post_type}: {post_id}")
        else:
            results.add_fail(f"إنشاء منشور {post_type}", f"Status: {response.status_code if response else 'No response'}")
            return
    
    if len(post_ids) < 3:
        results.add_fail("إنشاء منشورات للاختبار", "فشل في إنشاء المنشورات المطلوبة")
        return
    
    # Test 1: Pin a Post
    print("\n📌 Test 1: اختبار تثبيت منشور...")
    
    first_post_id = post_ids[0]
    response = test_api_call("POST", f"/posts/{first_post_id}/pin", headers=admin_headers)
    if response and response.status_code == 200:
        results.add_pass("تثبيت منشور")
        print(f"   ✅ تم تثبيت المنشور: {first_post_id}")
    else:
        results.add_fail("تثبيت منشور", f"Status: {response.status_code if response else 'No response'}")
        return
    
    # التحقق من أن المنشور المثبت يظهر أولاً
    print("\n🔍 التحقق من ظهور المنشور المثبت أولاً...")
    
    response = test_api_call("GET", "/posts")
    if response and response.status_code == 200:
        posts = response.json()
        if posts and posts[0]["id"] == first_post_id and posts[0].get("is_pinned") == True:
            results.add_pass("المنشور المثبت يظهر أولاً")
            print(f"   ✅ المنشور المثبت {first_post_id} يظهر في المقدمة")
            print(f"   📅 تاريخ التثبيت: {posts[0].get('pinned_at')}")
        else:
            results.add_fail("المنشور المثبت يظهر أولاً", "المنشور المثبت لا يظهر في المقدمة")
    else:
        results.add_fail("جلب المنشورات للتحقق من التثبيت", f"Status: {response.status_code if response else 'No response'}")
    
    # Test 2: Multiple Pinned Posts
    print("\n📌📌 Test 2: اختبار تثبيت منشورات متعددة...")
    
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
            else:
                results.add_fail("ترتيب المنشورات المثبتة", "المنشورات المثبتة لا تظهر جميعها في المقدمة")
        else:
            results.add_fail("عدد المنشورات المثبتة", f"متوقع 3 منشورات مثبتة، وُجد {len(pinned_posts)}")
    else:
        results.add_fail("جلب المنشورات للتحقق من التثبيت المتعدد", f"Status: {response.status_code if response else 'No response'}")
    
    # Test 3: Unpin a Post
    print("\n📌❌ Test 3: اختبار إلغاء تثبيت منشور...")
    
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
        else:
            results.add_fail("التحقق من إلغاء التثبيت", "المنشور ما زال مثبتاً")
        
        # التحقق من أن المنشورات الأخرى ما زالت مثبتة
        remaining_pinned = [post for post in posts if post.get("is_pinned") == True]
        if len(remaining_pinned) >= 2:
            results.add_pass("المنشورات الأخرى ما زالت مثبتة")
            print(f"   ✅ {len(remaining_pinned)} منشورات أخرى ما زالت مثبتة")
        else:
            results.add_fail("المنشورات الأخرى ما زالت مثبتة", f"متوقع منشورين مثبتين، وُجد {len(remaining_pinned)}")
    else:
        results.add_fail("التحقق من حالة المنشورات بعد إلغاء التثبيت", f"Status: {response.status_code if response else 'No response'}")
    
    # Test 4: Pin with Different Post Types
    print("\n📌🔍 Test 4: اختبار التثبيت مع فلترة حسب نوع المنشور...")
    
    # فلترة المنشورات حسب النوع والتحقق من ظهور المثبتة أولاً
    for post_type in ["post", "question", "discussion"]:
        print(f"\n   🔍 اختبار فلترة نوع {post_type}...")
        
        response = test_api_call("GET", f"/posts?post_type={post_type}")
        if response and response.status_code == 200:
            filtered_posts = response.json()
            pinned_in_type = [post for post in filtered_posts if post.get("is_pinned") == True]
            
            if filtered_posts:
                # التحقق من أن المنشورات المثبتة من هذا النوع تظهر أولاً
                first_post_pinned = filtered_posts[0].get("is_pinned", False) if pinned_in_type else True
                if first_post_pinned or not pinned_in_type:
                    print(f"     ✅ فلترة {post_type}: المنشورات المثبتة تظهر أولاً ({len(pinned_in_type)} مثبت)")
                else:
                    results.add_fail(f"فلترة {post_type}", "المنشورات المثبتة لا تظهر أولاً")
            else:
                print(f"     ℹ️ لا توجد منشورات من نوع {post_type}")
        else:
            results.add_fail(f"فلترة نوع {post_type}", f"Status: {response.status_code if response else 'No response'}")
    
    results.add_pass("التثبيت مع فلترة أنواع المنشورات")
    
    # Test 5: Authorization
    print("\n🔒 Test 5: اختبار التفويضات...")
    
    # محاولة تثبيت منشور بدون صلاحيات admin
    print("   🚫 محاولة تثبيت منشور بدون صلاحيات admin...")
    
    response = test_api_call("POST", f"/posts/{post_ids[0]}/pin", headers=user_headers)
    if response and response.status_code == 403:
        results.add_pass("منع التثبيت بدون صلاحيات admin")
        print("     ✅ تم منع التثبيت بدون صلاحيات admin")
    else:
        results.add_fail("منع التثبيت بدون صلاحيات admin", f"Status: {response.status_code if response else 'No response'}")
    
    # محاولة إلغاء تثبيت منشور بدون صلاحيات admin
    print("   🚫 محاولة إلغاء تثبيت منشور بدون صلاحيات admin...")
    
    response = test_api_call("DELETE", f"/posts/{post_ids[0]}/pin", headers=user_headers)
    if response and response.status_code == 403:
        results.add_pass("منع إلغاء التثبيت بدون صلاحيات admin")
        print("     ✅ تم منع إلغاء التثبيت بدون صلاحيات admin")
    else:
        results.add_fail("منع إلغاء التثبيت بدون صلاحيات admin", f"Status: {response.status_code if response else 'No response'}")
    
    # اختبار مع منشور غير موجود
    print("   🚫 اختبار تثبيت منشور غير موجود...")
    
    fake_post_id = "non-existent-post-id"
    response = test_api_call("POST", f"/posts/{fake_post_id}/pin", headers=admin_headers)
    if response and response.status_code == 404:
        results.add_pass("التعامل مع منشور غير موجود")
        print("     ✅ تم التعامل بشكل صحيح مع منشور غير موجود")
    else:
        results.add_fail("التعامل مع منشور غير موجود", f"Status: {response.status_code if response else 'No response'}")
    
    # اختبار الترتيب مع معاملات sort_by مختلفة
    print("\n📊 اختبار الترتيب مع المنشورات المثبتة...")
    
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
                        print(f"     ✅ ترتيب {sort_by}: المنشورات المثبتة تظهر أولاً")
                    else:
                        results.add_fail(f"ترتيب {sort_by}", "المنشورات المثبتة لا تظهر أولاً")
                else:
                    print(f"     ℹ️ لا توجد منشورات مثبتة في ترتيب {sort_by}")
        else:
            results.add_fail(f"ترتيب {sort_by}", f"Status: {response.status_code if response else 'No response'}")
    
    results.add_pass("الترتيب مع المنشورات المثبتة")
    
    print("\n✅ انتهى اختبار Pin/Unpin Posts بنجاح!")

def test_admin_features():
    """اختبار Admin Features"""
    
    print("\n" + "="*60)
    print("👑 اختبار Admin Features")
    print("="*60)
    
    if not admin_token:
        print("⚠️ لا يوجد مستخدم admin متاح، سيتم تخطي اختبارات Admin")
        results.add_fail("اختبار Admin Features", "لا يوجد مستخدم admin متاح")
        return
    
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    
    # جلب قائمة المستخدمين
    print("\n👥 اختبار جلب قائمة المستخدمين...")
    
    response = test_api_call("GET", "/users", headers=admin_headers)
    if response and response.status_code == 200:
        results.add_pass("جلب قائمة المستخدمين")
        users = response.json()
        print(f"   تم جلب {len(users)} مستخدم")
    else:
        results.add_fail("جلب قائمة المستخدمين", f"Status: {response.status_code if response else 'No response'}")
    
    # إنشاء مستخدم من admin
    print("\n➕ اختبار إنشاء مستخدم من admin...")
    
    admin_create_user_data = {
        "email": "newuser.admin@test.com",
        "name": "مستخدم جديد من الأدمن",
        "password": "password123",
        "role": "member",
        "approval_status": "approved",
        "profile_country": "الكويت",
        "profile_specialty": "التسويق الإلكتروني",
        "gender": "male"
    }
    
    response = test_api_call("POST", "/users/create", headers=admin_headers, json_data=admin_create_user_data)
    if response and response.status_code == 200:
        results.add_pass("إنشاء مستخدم من admin")
        new_user_data = response.json()
        new_user_id = new_user_data["id"]
    else:
        results.add_fail("إنشاء مستخدم من admin", f"Status: {response.status_code if response else 'No response'}")
        new_user_id = None
    
    # إعادة تعيين كلمة مرور من admin
    if new_user_id:
        print("\n🔑 اختبار إعادة تعيين كلمة مرور من admin...")
        
        reset_password_data = {"new_password": "newadminpassword123"}
        response = test_api_call("POST", f"/users/{new_user_id}/reset-password", headers=admin_headers, json_data=reset_password_data)
        if response and response.status_code == 200:
            results.add_pass("إعادة تعيين كلمة مرور من admin")
        else:
            results.add_fail("إعادة تعيين كلمة مرور من admin", f"Status: {response.status_code if response else 'No response'}")
    
    # approve/reject users
    if user1_info and user1_info.get("approval_status") == "pending":
        print("\n✅ اختبار الموافقة على مستخدم...")
        
        user1_id = user1_info["id"]
        response = test_api_call("POST", f"/users/{user1_id}/approve", headers=admin_headers)
        if response and response.status_code == 200:
            results.add_pass("الموافقة على مستخدم")
        else:
            results.add_fail("الموافقة على مستخدم", f"Status: {response.status_code if response else 'No response'}")
    
    # حذف منشور من admin (تم اختباره في قسم Posts)

# متغيرات عامة
user1_token = None
user2_token = None
admin_token = None
user1_info = None
user2_info = None
admin_info = None

if __name__ == "__main__":
    try:
        run_comprehensive_backend_tests()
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