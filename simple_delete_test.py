#!/usr/bin/env python3
"""
اختبار مبسط لميزة حذف المنشورات
Simple test for delete post feature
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

def test_api_call(method, endpoint, headers=None, json_data=None):
    """مساعد لاستدعاء API"""
    try:
        url = f"{API_URL}{endpoint}"
        print(f"🔗 {method} {url}")
        response = requests.request(method, url, headers=headers, json=json_data, timeout=10)
        print(f"📡 Status: {response.status_code}")
        return response
    except Exception as e:
        print(f"❌ خطأ في الاتصال: {str(e)}")
        return None

def create_and_login_user():
    """إنشاء مستخدم جديد وتسجيل الدخول"""
    # إنشاء مستخدم بـ timestamp لتجنب التكرار
    timestamp = str(int(time.time()))
    email = f"testuser{timestamp}@example.com"
    
    # إنشاء المستخدم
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
        return None, None
    
    print("✅ تم إنشاء المستخدم")
    
    # تسجيل الدخول
    login_data = {"email": email, "password": "password123"}
    response = test_api_call("POST", "/auth/login", json_data=login_data)
    
    if not response or response.status_code != 200:
        print(f"❌ فشل تسجيل الدخول: {response.status_code if response else 'No response'}")
        return None, None
    
    token = response.json()["access_token"]
    user_info = response.json()["user"]
    print(f"✅ تم تسجيل الدخول - الحالة: {user_info.get('approval_status')}")
    
    return token, user_info

def create_test_post(token, title, body):
    """إنشاء منشور اختبار"""
    headers = {"Authorization": f"Bearer {token}"}
    post_data = {
        "title": title,
        "body_markdown": body,
        "visibility": "members"
    }
    
    response = test_api_call("POST", "/posts", headers=headers, json_data=post_data)
    
    if response is not None and response.status_code == 200:
        post_id = response.json()["id"]
        print(f"✅ تم إنشاء المنشور: {post_id}")
        return post_id
    else:
        print(f"❌ فشل إنشاء المنشور: {response.status_code if response else 'No response'}")
        if response:
            try:
                print(f"   التفاصيل: {response.json()}")
            except:
                print(f"   النص: {response.text}")
        return None

def test_delete_post(token, post_id):
    """اختبار حذف المنشور"""
    headers = {"Authorization": f"Bearer {token}"}
    
    print(f"🗑️ محاولة حذف المنشور: {post_id}")
    response = test_api_call("DELETE", f"/posts/{post_id}", headers=headers)
    
    if response is not None and response.status_code == 200:
        print("✅ تم حذف المنشور بنجاح")
        return True
    else:
        print(f"❌ فشل حذف المنشور: {response.status_code if response else 'No response'}")
        if response:
            try:
                print(f"   التفاصيل: {response.json()}")
            except:
                print(f"   النص: {response.text}")
        return False

def verify_post_deleted(post_id):
    """التحقق من حذف المنشور"""
    response = test_api_call("GET", f"/posts/{post_id}")
    
    if response and response.status_code == 404:
        print("✅ تم التحقق من حذف المنشور")
        return True
    else:
        print(f"❌ المنشور ما زال موجوداً: {response.status_code if response else 'No response'}")
        return False

def test_delete_nonexistent_post(token):
    """اختبار حذف منشور غير موجود"""
    headers = {"Authorization": f"Bearer {token}"}
    fake_post_id = "non-existent-post-id"
    
    print(f"🔍 اختبار حذف منشور غير موجود: {fake_post_id}")
    response = test_api_call("DELETE", f"/posts/{fake_post_id}", headers=headers)
    
    if response is not None and response.status_code == 404:
        print("✅ تم رفض حذف منشور غير موجود بشكل صحيح (404)")
        return True
    else:
        print(f"❌ استجابة غير متوقعة: {response.status_code if response else 'No response'}")
        if response:
            try:
                print(f"   التفاصيل: {response.json()}")
            except:
                print(f"   النص: {response.text}")
        return False

def test_delete_without_auth(post_id):
    """اختبار حذف بدون توثيق"""
    print(f"🔒 اختبار حذف بدون توثيق: {post_id}")
    response = test_api_call("DELETE", f"/posts/{post_id}")
    
    # The backend returns 403 for unauthenticated requests, not 401
    if response is not None and response.status_code in [401, 403]:
        print(f"✅ تم رفض الحذف بدون توثيق بشكل صحيح ({response.status_code})")
        return True
    else:
        print(f"❌ استجابة غير متوقعة: {response.status_code if response else 'No response'}")
        if response:
            try:
                print(f"   التفاصيل: {response.json()}")
            except:
                print(f"   النص: {response.text}")
        return False

def main():
    """الدالة الرئيسية للاختبار"""
    print("🚀 بدء اختبار ميزة حذف المنشورات...")
    
    results = {"passed": 0, "failed": 0, "errors": []}
    
    # إنشاء مستخدم وتسجيل الدخول
    token, user_info = create_and_login_user()
    if not token:
        print("💥 فشل في إنشاء المستخدم أو تسجيل الدخول")
        return
    
    # التحقق من حالة الموافقة
    if user_info.get('approval_status') != 'approved':
        print(f"⚠️ المستخدم غير معتمد: {user_info.get('approval_status')}")
        print("سنحاول الاختبار مع منشور موجود...")
        
        # الحصول على منشور موجود
        response = test_api_call("GET", "/posts?sort_by=newest")
        if response is not None and response.status_code == 200:
            posts = response.json()
            if posts:
                existing_post_id = posts[0]["id"]
                print(f"📄 استخدام منشور موجود: {existing_post_id}")
                
                # اختبار حذف منشور غير موجود
                if test_delete_nonexistent_post(token):
                    results["passed"] += 1
                else:
                    results["failed"] += 1
                    results["errors"].append("فشل اختبار حذف منشور غير موجود")
                
                # اختبار حذف بدون توثيق
                if test_delete_without_auth(existing_post_id):
                    results["passed"] += 1
                else:
                    results["failed"] += 1
                    results["errors"].append("فشل اختبار الحذف بدون توثيق")
                
                # اختبار حذف منشور مستخدم آخر (يجب أن يفشل)
                print(f"🚫 اختبار حذف منشور مستخدم آخر: {existing_post_id}")
                headers = {"Authorization": f"Bearer {token}"}
                response = test_api_call("DELETE", f"/posts/{existing_post_id}", headers=headers)
                
                if response is not None and response.status_code == 403:
                    print("✅ تم رفض حذف منشور مستخدم آخر بشكل صحيح (403)")
                    results["passed"] += 1
                else:
                    print(f"❌ استجابة غير متوقعة: {response.status_code if response else 'No response'}")
                    if response:
                        try:
                            print(f"   التفاصيل: {response.json()}")
                        except:
                            print(f"   النص: {response.text}")
                    results["failed"] += 1
                    results["errors"].append("فشل اختبار رفض حذف منشور مستخدم آخر")
            else:
                print("❌ لا توجد منشورات للاختبار")
        else:
            print("❌ فشل في الحصول على المنشورات")
    
    else:
        # المستخدم معتمد، يمكن إنشاء منشور واختباره
        print("✅ المستخدم معتمد، سنقوم بإنشاء منشور للاختبار")
        
        # إنشاء منشور للاختبار
        post_id = create_test_post(
            token,
            "منشور اختبار حذف",
            "هذا منشور تجريبي لاختبار ميزة الحذف في النظام."
        )
        
        if post_id:
            # اختبار حذف المنشور
            if test_delete_post(token, post_id):
                results["passed"] += 1
                
                # التحقق من حذف المنشور
                if verify_post_deleted(post_id):
                    results["passed"] += 1
                else:
                    results["failed"] += 1
                    results["errors"].append("فشل التحقق من حذف المنشور")
            else:
                results["failed"] += 1
                results["errors"].append("فشل حذف المنشور")
        else:
            results["failed"] += 1
            results["errors"].append("فشل إنشاء المنشور")
        
        # اختبار حذف منشور غير موجود
        if test_delete_nonexistent_post(token):
            results["passed"] += 1
        else:
            results["failed"] += 1
            results["errors"].append("فشل اختبار حذف منشور غير موجود")
    
    # طباعة النتائج
    total = results["passed"] + results["failed"]
    print(f"\n📊 نتائج الاختبار:")
    print(f"✅ نجح: {results['passed']}/{total}")
    print(f"❌ فشل: {results['failed']}/{total}")
    
    if results["errors"]:
        print(f"\n🔍 الأخطاء:")
        for error in results["errors"]:
            print(f"  - {error}")
    
    if results["failed"] == 0:
        print(f"\n🎉 جميع الاختبارات نجحت!")
        return True
    else:
        print(f"\n⚠️ فشل {results['failed']} اختبار من أصل {total}")
        return False

if __name__ == "__main__":
    try:
        success = main()
        exit(0 if success else 1)
    except Exception as e:
        print(f"\n💥 خطأ في تشغيل الاختبارات: {str(e)}")
        exit(1)