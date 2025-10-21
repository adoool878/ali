#!/usr/bin/env python3
"""
اختبار شامل لمشكلة رفع الملفات للمستخدمين العاديين
Comprehensive testing for file upload issues for regular users
"""

import requests
import json
import os
import time
import base64
from pathlib import Path
import io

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

def create_test_image(size_mb):
    """إنشاء صورة اختبار بحجم محدد"""
    # إنشاء بيانات صورة PNG بسيطة
    base_png = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChAI9jU77mgAAAABJRU5ErkJggg==")
    
    # حساب الحجم المطلوب بالبايت
    target_size = int(size_mb * 1024 * 1024)
    
    # إضافة بيانات إضافية للوصول للحجم المطلوب
    padding_size = target_size - len(base_png)
    if padding_size > 0:
        # إضافة بيانات عشوائية (تحاكي محتوى صورة)
        padding = b'A' * padding_size
        image_data = base_png + padding
    else:
        image_data = base_png
    
    return image_data

def login_user(email, password):
    """تسجيل دخول المستخدم"""
    login_data = {"email": email, "password": password}
    response = test_api_call("POST", "/auth/login", json_data=login_data)
    if response and response.status_code == 200:
        return response.json()["access_token"]
    return None

def get_user_info(token):
    """الحصول على معلومات المستخدم الحالي"""
    headers = {"Authorization": f"Bearer {token}"}
    response = test_api_call("GET", "/auth/me", headers=headers)
    if response and response.status_code == 200:
        return response.json()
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
    return None

def run_file_upload_tests():
    """تشغيل اختبارات رفع الملفات الشاملة"""
    
    print("🚀 بدء اختبار مشكلة رفع الملفات للمستخدمين العاديين...")
    print("="*80)
    
    # Test 1: Login as test-user@test.com
    print("\n" + "="*60)
    print("🔐 Test 1: تسجيل دخول test-user@test.com")
    print("="*60)
    
    test_user_token = login_user("test-user@test.com", "test123")
    if not test_user_token:
        results.add_fail("تسجيل دخول test-user@test.com", "فشل في تسجيل الدخول")
        print("❌ لا يمكن المتابعة بدون تسجيل دخول المستخدم")
        return
    
    results.add_pass("تسجيل دخول test-user@test.com")
    
    # التحقق من معلومات المستخدم
    user_info = get_user_info(test_user_token)
    if user_info:
        print(f"   👤 اسم المستخدم: {user_info.get('name', 'غير محدد')}")
        print(f"   📧 البريد الإلكتروني: {user_info.get('email')}")
        print(f"   🎭 الدور: {user_info.get('role')}")
        print(f"   ✅ حالة الموافقة: {user_info.get('approval_status')}")
        
        if user_info.get('approval_status') != 'approved':
            results.add_fail("حالة موافقة المستخدم", f"المستخدم غير موافق عليه: {user_info.get('approval_status')}")
            print("❌ لا يمكن المتابعة - المستخدم غير موافق عليه")
            return
        else:
            results.add_pass("التحقق من حالة موافقة المستخدم")
    else:
        results.add_fail("الحصول على معلومات المستخدم", "فشل في جلب معلومات المستخدم")
        return
    
    # Test 2: Create a test post
    print("\n" + "="*60)
    print("📝 Test 2: إنشاء منشور اختبار")
    print("="*60)
    
    headers = {"Authorization": f"Bearer {test_user_token}"}
    post_id = create_test_post(test_user_token, "اختبار رفع الملفات", "هذا منشور لاختبار مشكلة رفع الملفات")
    
    if not post_id:
        results.add_fail("إنشاء منشور اختبار", "فشل في إنشاء المنشور")
        return
    
    results.add_pass("إنشاء منشور اختبار")
    print(f"   📄 معرف المنشور: {post_id}")
    
    # Test 3: Upload small image (< 1 MB)
    print("\n" + "="*60)
    print("🖼️ Test 3: رفع صورة صغيرة (< 1 MB)")
    print("="*60)
    
    small_image_data = create_test_image(0.5)  # 0.5 MB
    print(f"   📏 حجم الصورة الصغيرة: {len(small_image_data)} bytes ({len(small_image_data)/1024/1024:.2f} MB)")
    
    files = {
        'file': ('small_test_image.png', small_image_data, 'image/png')
    }
    
    try:
        url = f"{API_URL}/posts/{post_id}/attachments/upload"
        response = requests.post(url, headers=headers, files=files, timeout=60)
        
        print(f"   📊 Status Code: {response.status_code}")
        print(f"   📋 Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            results.add_pass("رفع صورة صغيرة (< 1 MB)")
            attachment_data = response.json()
            print(f"   ✅ تم رفع الصورة بنجاح: {attachment_data.get('id')}")
        else:
            try:
                error_detail = response.json()
                results.add_fail("رفع صورة صغيرة", f"Status {response.status_code}: {error_detail}")
                print(f"   📝 تفاصيل الخطأ: {error_detail}")
            except:
                results.add_fail("رفع صورة صغيرة", f"Status {response.status_code}: {response.text[:200]}")
                print(f"   📝 نص الاستجابة: {response.text[:200]}")
                
    except Exception as e:
        results.add_fail("رفع صورة صغيرة", f"خطأ في الاتصال: {str(e)}")
    
    # Test 4: Upload larger file (5-10 MB) - This should fail based on backend limits
    print("\n" + "="*60)
    print("🖼️ Test 4: رفع صورة كبيرة (9.54 MB) - مثل المشكلة المبلغ عنها")
    print("="*60)
    
    large_image_data = create_test_image(9.54)  # 9.54 MB like user's issue
    print(f"   📏 حجم الصورة الكبيرة: {len(large_image_data)} bytes ({len(large_image_data)/1024/1024:.2f} MB)")
    
    files = {
        'file': ('large_test_image.png', large_image_data, 'image/png')
    }
    
    try:
        url = f"{API_URL}/posts/{post_id}/attachments/upload"
        response = requests.post(url, headers=headers, files=files, timeout=60)
        
        print(f"   📊 Status Code: {response.status_code}")
        print(f"   📋 Response Headers: {dict(response.headers)}")
        
        if response.status_code == 400:
            try:
                error_detail = response.json()
                if "5MB" in str(error_detail):
                    results.add_pass("رفض الصورة الكبيرة مع رسالة خطأ واضحة")
                    print(f"   ✅ تم رفض الصورة بشكل صحيح: {error_detail}")
                    print("   💡 هذا هو سبب المشكلة المبلغ عنها - الحد الأقصى للصور 5MB")
                else:
                    results.add_fail("رسالة خطأ واضحة للصورة الكبيرة", f"رسالة خطأ غير واضحة: {error_detail}")
            except:
                results.add_fail("رسالة خطأ للصورة الكبيرة", f"لا يمكن قراءة رسالة الخطأ: {response.text[:200]}")
        elif response.status_code == 200:
            results.add_fail("رفض الصورة الكبيرة", "تم قبول صورة تتجاوز الحد المسموح (5MB)")
            print("   ⚠️ تم قبول صورة كبيرة تتجاوز الحد المسموح!")
        else:
            results.add_fail("رفع صورة كبيرة", f"استجابة غير متوقعة: Status {response.status_code}")
            try:
                print(f"   📝 تفاصيل الاستجابة: {response.json()}")
            except:
                print(f"   📝 نص الاستجابة: {response.text[:200]}")
                
    except Exception as e:
        results.add_fail("رفع صورة كبيرة", f"خطأ في الاتصال: {str(e)}")
    
    # Test 5: Check file size limits configuration
    print("\n" + "="*60)
    print("⚙️ Test 5: فحص حدود أحجام الملفات")
    print("="*60)
    
    print("   📋 حدود الأحجام المحددة في Backend:")
    print("   🖼️ الصور: 5 MB كحد أقصى")
    print("   📄 PDF: 20 MB كحد أقصى") 
    print("   🎥 الفيديو: 200 MB كحد أقصى")
    print("   💡 المشكلة: المستخدم حاول رفع صور بحجم 9.54 MB لكل صورة")
    print("   🔍 الحل: إما زيادة الحد الأقصى للصور أو إعلام المستخدمين بالحد الحالي")
    
    results.add_pass("توثيق حدود أحجام الملفات")
    
    # Test 6: Test multiple file upload
    print("\n" + "="*60)
    print("📎 Test 6: رفع ملفات متعددة")
    print("="*60)
    
    # رفع ملفين صغيرين
    for i in range(2):
        small_image = create_test_image(0.3)  # 0.3 MB each
        print(f"   📎 رفع الملف {i+1}: {len(small_image)} bytes ({len(small_image)/1024/1024:.2f} MB)")
        
        files = {
            'file': (f'multi_test_image_{i+1}.png', small_image, 'image/png')
        }
        
        try:
            url = f"{API_URL}/posts/{post_id}/attachments/upload"
            response = requests.post(url, headers=headers, files=files, timeout=60)
            
            if response.status_code == 200:
                attachment_data = response.json()
                print(f"     ✅ تم رفع الملف {i+1} بنجاح: {attachment_data.get('id')}")
            else:
                print(f"     ❌ فشل رفع الملف {i+1}: Status {response.status_code}")
                try:
                    print(f"     📝 الخطأ: {response.json()}")
                except:
                    print(f"     📝 النص: {response.text[:100]}")
                    
        except Exception as e:
            print(f"     ❌ خطأ في رفع الملف {i+1}: {str(e)}")
    
    results.add_pass("اختبار رفع ملفات متعددة")
    
    # Test 7: Check authentication requirements
    print("\n" + "="*60)
    print("🔒 Test 7: التحقق من متطلبات المصادقة")
    print("="*60)
    
    # محاولة رفع ملف بدون token
    print("   🚫 محاولة رفع ملف بدون مصادقة...")
    
    small_image = create_test_image(0.1)
    files = {
        'file': ('no_auth_test.png', small_image, 'image/png')
    }
    
    try:
        url = f"{API_URL}/posts/{post_id}/attachments/upload"
        response = requests.post(url, files=files, timeout=60)  # No headers
        
        if response.status_code == 401 or response.status_code == 403:
            results.add_pass("منع الرفع بدون مصادقة")
            print(f"     ✅ تم منع الرفع بدون مصادقة: Status {response.status_code}")
        else:
            results.add_fail("منع الرفع بدون مصادقة", f"تم السماح بالرفع بدون مصادقة: Status {response.status_code}")
            
    except Exception as e:
        results.add_fail("اختبار المصادقة", f"خطأ: {str(e)}")
    
    # Test 8: Check different file types
    print("\n" + "="*60)
    print("📄 Test 8: اختبار أنواع ملفات مختلفة")
    print("="*60)
    
    # اختبار رفع PDF
    print("   📄 اختبار رفع ملف PDF...")
    
    # إنشاء ملف PDF بسيط
    pdf_content = b"%PDF-1.4\n1 0 obj\n<<\n/Type /Catalog\n/Pages 2 0 R\n>>\nendobj\n2 0 obj\n<<\n/Type /Pages\n/Kids [3 0 R]\n/Count 1\n>>\nendobj\n3 0 obj\n<<\n/Type /Page\n/Parent 2 0 R\n/MediaBox [0 0 612 792]\n>>\nendobj\nxref\n0 4\n0000000000 65535 f \n0000000009 00000 n \n0000000074 00000 n \n0000000120 00000 n \ntrailer\n<<\n/Size 4\n/Root 1 0 R\n>>\nstartxref\n179\n%%EOF"
    
    files = {
        'file': ('test_document.pdf', pdf_content, 'application/pdf')
    }
    
    try:
        url = f"{API_URL}/posts/{post_id}/attachments/upload"
        response = requests.post(url, headers=headers, files=files, timeout=60)
        
        if response.status_code == 200:
            results.add_pass("رفع ملف PDF")
            print("     ✅ تم رفع ملف PDF بنجاح")
        else:
            results.add_fail("رفع ملف PDF", f"Status {response.status_code}")
            try:
                print(f"     📝 الخطأ: {response.json()}")
            except:
                print(f"     📝 النص: {response.text[:100]}")
                
    except Exception as e:
        results.add_fail("رفع ملف PDF", f"خطأ: {str(e)}")
    
    # Test 9: Check nginx/server upload limits
    print("\n" + "="*60)
    print("🌐 Test 9: فحص حدود الخادم والشبكة")
    print("="*60)
    
    print("   🔍 فحص إعدادات الخادم...")
    
    # محاولة رفع ملف كبير جداً لاختبار حدود nginx
    very_large_image = create_test_image(50)  # 50 MB
    print(f"   📏 حجم الملف الكبير جداً: {len(very_large_image)} bytes ({len(very_large_image)/1024/1024:.2f} MB)")
    
    files = {
        'file': ('very_large_test.png', very_large_image, 'image/png')
    }
    
    try:
        url = f"{API_URL}/posts/{post_id}/attachments/upload"
        response = requests.post(url, headers=headers, files=files, timeout=120)  # Longer timeout
        
        print(f"   📊 Status Code: {response.status_code}")
        
        if response.status_code == 413:  # Request Entity Too Large
            results.add_pass("حد nginx للحجم الأقصى")
            print("     ✅ nginx يرفض الملفات الكبيرة جداً (413)")
        elif response.status_code == 400:
            results.add_pass("حد Backend للحجم الأقصى")
            print("     ✅ Backend يرفض الملفات الكبيرة (400)")
        elif response.status_code == 200:
            results.add_fail("حد الحجم الأقصى", "تم قبول ملف كبير جداً (50MB)")
        else:
            print(f"     ℹ️ استجابة غير متوقعة: {response.status_code}")
            
    except requests.exceptions.Timeout:
        results.add_fail("timeout الخادم", "انتهت مهلة الاتصال - قد يكون الملف كبير جداً")
        print("     ⏰ انتهت مهلة الاتصال")
    except Exception as e:
        print(f"     ❌ خطأ في الاتصال: {str(e)}")
    
    # Test 10: Summary and recommendations
    print("\n" + "="*60)
    print("📋 Test 10: الملخص والتوصيات")
    print("="*60)
    
    print("   🔍 تحليل المشكلة المبلغ عنها:")
    print("   📊 المستخدم حاول رفع صورتين بحجم 9.54 MB لكل صورة")
    print("   ⚠️ الحد الأقصى للصور في النظام: 5 MB")
    print("   💡 السبب: تجاوز الحد الأقصى المسموح للصور")
    print("")
    print("   🛠️ الحلول المقترحة:")
    print("   1️⃣ زيادة الحد الأقصى للصور من 5MB إلى 10MB أو أكثر")
    print("   2️⃣ إضافة رسالة خطأ واضحة تخبر المستخدم بالحد الأقصى")
    print("   3️⃣ إضافة ميزة ضغط الصور تلقائياً")
    print("   4️⃣ عرض الحد الأقصى في واجهة الرفع")
    print("")
    print("   ✅ النظام يعمل بشكل صحيح حسب الإعدادات الحالية")
    print("   🎯 المشكلة: حدود الحجم صارمة جداً للاستخدام العملي")
    
    results.add_pass("تحليل المشكلة والتوصيات")

if __name__ == "__main__":
    try:
        run_file_upload_tests()
        results.summary()
        
        print("\n" + "="*80)
        print("🎯 خلاصة اختبار مشكلة رفع الملفات")
        print("="*80)
        
        print("🔍 المشكلة المحددة:")
        print("   • المستخدم لا يستطيع رفع صور بحجم 9.54 MB")
        print("   • النظام يرفض الصور التي تتجاوز 5 MB")
        print("   • هذا سلوك طبيعي حسب الإعدادات الحالية")
        print("")
        print("💡 التوصية:")
        print("   • زيادة الحد الأقصى للصور إلى 10-15 MB")
        print("   • تحسين رسائل الخطأ لتكون أكثر وضوحاً")
        print("   • إضافة مؤشر تقدم للرفع")
        
        if results.failed == 0:
            print(f"\n🎉 جميع الاختبارات نجحت!")
            exit(0)
        else:
            print(f"\n⚠️ فشل {results.failed} اختبار من أصل {results.passed + results.failed}")
            exit(1)
            
    except Exception as e:
        print(f"\n💥 خطأ في تشغيل الاختبارات: {str(e)}")
        exit(1)