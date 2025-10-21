#!/usr/bin/env python3
"""
اختبار محدد لإعدادات شريط الإعلانات
Specific test for announcement bar settings functionality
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
        print(f"\n📊 نتائج اختبار شريط الإعلانات:")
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
        response = requests.request(method, url, headers=headers, json=json_data, timeout=60)
        return response
    except requests.exceptions.RequestException as e:
        print(f"❌ خطأ في الاتصال مع {url}: {str(e)}")
        return None

def login_admin():
    """تسجيل دخول admin"""
    print("🔑 تسجيل دخول admin@test.com...")
    
    login_data = {"email": "admin@test.com", "password": "admin123"}
    response = test_api_call("POST", "/auth/login", json_data=login_data)
    
    if response and response.status_code == 200:
        token = response.json()["access_token"]
        
        # التحقق من دور المستخدم
        headers = {"Authorization": f"Bearer {token}"}
        response = test_api_call("GET", "/auth/me", headers=headers)
        
        if response and response.status_code == 200:
            user_info = response.json()
            if user_info.get("role") in ["admin", "moderator"] and user_info.get("approval_status") == "approved":
                results.add_pass("تسجيل دخول admin@test.com")
                print(f"   الدور: {user_info.get('role')}, الحالة: {user_info.get('approval_status')}")
                return token
            else:
                results.add_fail("تسجيل دخول admin", f"المستخدم ليس admin أو غير موافق عليه - الدور: {user_info.get('role')}, الحالة: {user_info.get('approval_status')}")
        else:
            results.add_fail("التحقق من معلومات admin", f"Status: {response.status_code if response else 'No response'}")
    else:
        results.add_fail("تسجيل دخول admin@test.com", f"Status: {response.status_code if response else 'No response'}")
    
    return None

def test_announcement_settings():
    """اختبار إعدادات شريط الإعلانات"""
    
    print("\n" + "="*60)
    print("📢 اختبار إعدادات شريط الإعلانات")
    print("="*60)
    
    # تسجيل دخول admin
    admin_token = login_admin()
    if not admin_token:
        results.add_fail("اختبار شريط الإعلانات", "فشل في تسجيل دخول admin")
        return
    
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Test 1: Save Announcement Settings
    print("\n📝 Test 1: حفظ إعدادات شريط الإعلانات...")
    
    announcement_data = {
        "announcement_enabled": True,
        "announcement_text": "🎉 خصم 50% على جميع الدورات - استخدم كود: SAVE50",
        "announcement_color": "#10b981"
    }
    
    response = test_api_call("PATCH", "/settings", headers=headers, json_data=announcement_data)
    if response and response.status_code == 200:
        results.add_pass("حفظ إعدادات شريط الإعلانات")
    else:
        results.add_fail("حفظ إعدادات شريط الإعلانات", f"Status: {response.status_code if response else 'No response'}")
        if response:
            try:
                print(f"   الاستجابة: {response.json()}")
            except:
                print(f"   النص: {response.text}")
        return
    
    # Verify settings are saved
    print("\n🔍 التحقق من حفظ الإعدادات...")
    
    response = test_api_call("GET", "/settings", headers=headers)
    if response and response.status_code == 200:
        settings = response.json()
        
        # Check if announcement fields are saved correctly
        if (settings.get("announcement_enabled") == True and 
            settings.get("announcement_text") == "🎉 خصم 50% على جميع الدورات - استخدم كود: SAVE50" and
            settings.get("announcement_color") == "#10b981"):
            results.add_pass("التحقق من حفظ إعدادات شريط الإعلانات")
            print(f"   ✅ announcement_enabled: {settings.get('announcement_enabled')}")
            print(f"   ✅ announcement_text: {settings.get('announcement_text')}")
            print(f"   ✅ announcement_color: {settings.get('announcement_color')}")
        else:
            results.add_fail("التحقق من حفظ إعدادات شريط الإعلانات", 
                           f"القيم المحفوظة غير صحيحة - enabled: {settings.get('announcement_enabled')}, text: {settings.get('announcement_text')}, color: {settings.get('announcement_color')}")
    else:
        results.add_fail("جلب الإعدادات للتحقق", f"Status: {response.status_code if response else 'No response'}")
        return
    
    # Test 2: Update Announcement Text
    print("\n📝 Test 2: تحديث نص شريط الإعلانات...")
    
    updated_data = {
        "announcement_text": "🔥 عرض محدود: دورات مجانية لأول 100 مشترك!"
    }
    
    response = test_api_call("PATCH", "/settings", headers=headers, json_data=updated_data)
    if response and response.status_code == 200:
        results.add_pass("تحديث نص شريط الإعلانات")
    else:
        results.add_fail("تحديث نص شريط الإعلانات", f"Status: {response.status_code if response else 'No response'}")
        return
    
    # Verify updated text
    response = test_api_call("GET", "/settings", headers=headers)
    if response and response.status_code == 200:
        settings = response.json()
        if settings.get("announcement_text") == "🔥 عرض محدود: دورات مجانية لأول 100 مشترك!":
            results.add_pass("التحقق من تحديث نص شريط الإعلانات")
            print(f"   ✅ النص الجديد: {settings.get('announcement_text')}")
        else:
            results.add_fail("التحقق من تحديث نص شريط الإعلانات", 
                           f"النص لم يتم تحديثه - النص الحالي: {settings.get('announcement_text')}")
    else:
        results.add_fail("جلب الإعدادات للتحقق من التحديث", f"Status: {response.status_code if response else 'No response'}")
    
    # Test 3: Disable Announcement
    print("\n📝 Test 3: إلغاء تفعيل شريط الإعلانات...")
    
    disable_data = {
        "announcement_enabled": False
    }
    
    response = test_api_call("PATCH", "/settings", headers=headers, json_data=disable_data)
    if response and response.status_code == 200:
        results.add_pass("إلغاء تفعيل شريط الإعلانات")
    else:
        results.add_fail("إلغاء تفعيل شريط الإعلانات", f"Status: {response.status_code if response else 'No response'}")
        return
    
    # Verify disabled
    response = test_api_call("GET", "/settings", headers=headers)
    if response and response.status_code == 200:
        settings = response.json()
        if settings.get("announcement_enabled") == False:
            results.add_pass("التحقق من إلغاء تفعيل شريط الإعلانات")
            print(f"   ✅ announcement_enabled: {settings.get('announcement_enabled')}")
        else:
            results.add_fail("التحقق من إلغاء تفعيل شريط الإعلانات", 
                           f"لم يتم إلغاء التفعيل - الحالة الحالية: {settings.get('announcement_enabled')}")
    else:
        results.add_fail("جلب الإعدادات للتحقق من إلغاء التفعيل", f"Status: {response.status_code if response else 'No response'}")
    
    # Test 4: Change Announcement Color
    print("\n📝 Test 4: تغيير لون شريط الإعلانات...")
    
    color_data = {
        "announcement_enabled": True,
        "announcement_color": "#ef4444"
    }
    
    response = test_api_call("PATCH", "/settings", headers=headers, json_data=color_data)
    if response and response.status_code == 200:
        results.add_pass("تغيير لون شريط الإعلانات")
    else:
        results.add_fail("تغيير لون شريط الإعلانات", f"Status: {response.status_code if response else 'No response'}")
        return
    
    # Verify color change
    response = test_api_call("GET", "/settings", headers=headers)
    if response and response.status_code == 200:
        settings = response.json()
        if (settings.get("announcement_color") == "#ef4444" and 
            settings.get("announcement_enabled") == True):
            results.add_pass("التحقق من تغيير لون شريط الإعلانات")
            print(f"   ✅ announcement_color: {settings.get('announcement_color')}")
            print(f"   ✅ announcement_enabled: {settings.get('announcement_enabled')}")
        else:
            results.add_fail("التحقق من تغيير لون شريط الإعلانات", 
                           f"اللون لم يتم تحديثه - اللون الحالي: {settings.get('announcement_color')}, التفعيل: {settings.get('announcement_enabled')}")
    else:
        results.add_fail("جلب الإعدادات للتحقق من تغيير اللون", f"Status: {response.status_code if response else 'No response'}")
    
    # Test 5: Complete Settings Update
    print("\n📝 Test 5: تحديث شامل لإعدادات شريط الإعلانات...")
    
    complete_data = {
        "announcement_enabled": True,
        "announcement_text": "🚀 انضم إلى مجتمع عادل الأكاديمي اليوم!",
        "announcement_color": "#8b5cf6"
    }
    
    response = test_api_call("PATCH", "/settings", headers=headers, json_data=complete_data)
    if response and response.status_code == 200:
        results.add_pass("تحديث شامل لإعدادات شريط الإعلانات")
    else:
        results.add_fail("تحديث شامل لإعدادات شريط الإعلانات", f"Status: {response.status_code if response else 'No response'}")
        return
    
    # Final verification
    response = test_api_call("GET", "/settings", headers=headers)
    if response and response.status_code == 200:
        settings = response.json()
        if (settings.get("announcement_enabled") == True and 
            settings.get("announcement_text") == "🚀 انضم إلى مجتمع عادل الأكاديمي اليوم!" and
            settings.get("announcement_color") == "#8b5cf6"):
            results.add_pass("التحقق النهائي من إعدادات شريط الإعلانات")
            print(f"   ✅ جميع الإعدادات محفوظة بشكل صحيح")
            print(f"   ✅ enabled: {settings.get('announcement_enabled')}")
            print(f"   ✅ text: {settings.get('announcement_text')}")
            print(f"   ✅ color: {settings.get('announcement_color')}")
        else:
            results.add_fail("التحقق النهائي من إعدادات شريط الإعلانات", 
                           f"الإعدادات النهائية غير صحيحة")
    else:
        results.add_fail("التحقق النهائي من الإعدادات", f"Status: {response.status_code if response else 'No response'}")

if __name__ == "__main__":
    try:
        test_announcement_settings()
        results.summary()
        
        # تحديد حالة النجاح
        if results.failed == 0:
            print(f"\n🎉 جميع اختبارات شريط الإعلانات نجحت!")
            exit(0)
        else:
            print(f"\n⚠️ فشل {results.failed} اختبار من أصل {results.passed + results.failed}")
            exit(1)
            
    except Exception as e:
        print(f"\n💥 خطأ في تشغيل اختبارات شريط الإعلانات: {str(e)}")
        exit(1)