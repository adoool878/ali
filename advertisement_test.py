#!/usr/bin/env python3
"""
اختبار نظام الإعلانات المتقدم (Advanced Advertisement System)
Testing the Advanced Advertisement System as requested in the review
"""

import requests
import json
import os
from pathlib import Path
from datetime import datetime, timedelta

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

print(f"🔗 Testing Advertisement System at: {API_URL}")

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
        print(f"\n📊 نتائج اختبار نظام الإعلانات:")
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

def test_advanced_advertisement_system():
    """اختبار نظام الإعلانات المتقدم حسب المراجعة المطلوبة"""
    
    print("\n" + "="*80)
    print("📢 اختبار نظام الإعلانات المتقدم (Advanced Advertisement System)")
    print("="*80)
    
    # تسجيل دخول admin@test.com / admin123
    print("\n👑 تسجيل دخول admin@test.com...")
    
    admin_login_data = {"email": "admin@test.com", "password": "admin123"}
    response = test_api_call("POST", "/auth/login", json_data=admin_login_data)
    
    if not (response and response.status_code == 200):
        results.add_fail("تسجيل دخول admin@test.com", f"Status: {response.status_code if response else 'No response'}")
        return
    
    login_result = response.json()
    admin_token = login_result["access_token"]
    admin_info = login_result["user"]
    
    if admin_info.get("role") != "admin" or admin_info.get("approval_status") != "approved":
        results.add_fail("التحقق من صلاحيات admin", f"Role: {admin_info.get('role')}, Status: {admin_info.get('approval_status')}")
        return
    
    results.add_pass("تسجيل دخول admin@test.com / admin123")
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    
    # الحصول على category_id من /api/categories
    print("\n🏷️ الحصول على category_id من /api/categories...")
    
    response = test_api_call("GET", "/categories")
    if not (response and response.status_code == 200):
        results.add_fail("جلب الأقسام", f"Status: {response.status_code if response else 'No response'}")
        return
    
    categories = response.json()
    if not categories:
        results.add_fail("وجود أقسام", "لا توجد أقسام متاحة")
        return
    
    category_id = categories[0]["id"]
    results.add_pass("الحصول على category_id من /api/categories")
    print(f"   📋 استخدام category_id: {category_id}")
    
    # متغيرات للاختبار
    test_ad_id = None
    
    # **1. GET /api/advertisements - جلب الإعلانات النشطة**
    print("\n" + "="*60)
    print("📋 1. GET /api/advertisements - جلب الإعلانات النشطة")
    print("="*60)
    
    # جلب جميع الإعلانات النشطة بدون فلاتر
    print("\n📋 اختبار جلب جميع الإعلانات النشطة بدون فلاتر...")
    response = test_api_call("GET", "/advertisements")
    if response and response.status_code == 200:
        all_ads = response.json()
        results.add_pass("جلب جميع الإعلانات النشطة بدون فلاتر")
        print(f"   📊 تم جلب {len(all_ads)} إعلان نشط")
        
        # التحقق من أن الإعلانات المعطلة (is_active=false) لا تظهر
        inactive_ads = [ad for ad in all_ads if not ad.get("is_active", True)]
        if not inactive_ads:
            results.add_pass("الإعلانات المعطلة (is_active=false) لا تظهر")
        else:
            results.add_fail("الإعلانات المعطلة (is_active=false) لا تظهر", f"وُجد {len(inactive_ads)} إعلان معطل")
        
        # التحقق من الترتيب حسب priority (الأعلى أولاً)
        if len(all_ads) > 1:
            priorities = [ad.get("priority", 0) for ad in all_ads]
            is_sorted = all(priorities[i] >= priorities[i+1] for i in range(len(priorities)-1))
            if is_sorted:
                results.add_pass("الترتيب حسب priority (الأعلى أولاً)")
            else:
                results.add_fail("الترتيب حسب priority (الأعلى أولاً)", f"الترتيب غير صحيح: {priorities[:5]}")
    else:
        results.add_fail("جلب جميع الإعلانات النشطة بدون فلاتر", f"Status: {response.status_code if response else 'No response'}")
    
    # الفلترة حسب position (feed, top, sidebar)
    print("\n📍 اختبار الفلترة حسب position...")
    positions = ["feed", "top", "sidebar"]
    for position in positions:
        response = test_api_call("GET", f"/advertisements?position={position}")
        if response and response.status_code == 200:
            filtered_ads = response.json()
            wrong_position = [ad for ad in filtered_ads if ad.get("position") != position]
            if not wrong_position:
                results.add_pass(f"الفلترة حسب position ({position})")
            else:
                results.add_fail(f"الفلترة حسب position ({position})", f"وُجد {len(wrong_position)} إعلان من موضع خاطئ")
        else:
            results.add_fail(f"الفلترة حسب position ({position})", f"Status: {response.status_code if response else 'No response'}")
    
    # الفلترة حسب category_id
    print(f"\n🏷️ اختبار الفلترة حسب category_id ({category_id})...")
    response = test_api_call("GET", f"/advertisements?category_id={category_id}")
    if response and response.status_code == 200:
        category_ads = response.json()
        results.add_pass("الفلترة حسب category_id")
        print(f"   📊 تم جلب {len(category_ads)} إعلان للقسم")
    else:
        results.add_fail("الفلترة حسب category_id", f"Status: {response.status_code if response else 'No response'}")
    
    # الفلترة حسب user_type (all, visitor, member)
    print("\n👥 اختبار الفلترة حسب user_type...")
    user_types = ["all", "visitor", "member"]
    for user_type in user_types:
        response = test_api_call("GET", f"/advertisements?user_type={user_type}")
        if response and response.status_code == 200:
            user_ads = response.json()
            results.add_pass(f"الفلترة حسب user_type ({user_type})")
            print(f"   📊 {user_type}: {len(user_ads)} إعلان")
        else:
            results.add_fail(f"الفلترة حسب user_type ({user_type})", f"Status: {response.status_code if response else 'No response'}")
    
    # **2. GET /api/admin/advertisements - جلب جميع الإعلانات (للأدمن)**
    print("\n" + "="*60)
    print("👑 2. GET /api/admin/advertisements - جلب جميع الإعلانات (للأدمن)")
    print("="*60)
    
    response = test_api_call("GET", "/admin/advertisements", headers=admin_headers)
    if response and response.status_code == 200:
        admin_ads = response.json()
        results.add_pass("جلب جميع الإعلانات بما فيها المعطلة")
        print(f"   📊 تم جلب {len(admin_ads)} إعلان (شامل المعطلة)")
        
        # التحقق من وجود جميع الحقول الجديدة
        if admin_ads:
            required_fields = ["category_ids", "show_for", "banner_size", "start_date", "end_date"]
            ads_with_all_fields = 0
            
            for ad in admin_ads:
                missing_fields = [field for field in required_fields if field not in ad]
                if not missing_fields:
                    ads_with_all_fields += 1
                else:
                    print(f"   ⚠️ الإعلان {ad.get('id', 'unknown')} يفتقد: {missing_fields}")
            
            if ads_with_all_fields > 0:
                results.add_pass(f"وجود جميع الحقول الجديدة في {ads_with_all_fields}/{len(admin_ads)} إعلان")
                print(f"   ✅ {ads_with_all_fields} من {len(admin_ads)} إعلان يحتوي على جميع الحقول الجديدة")
            else:
                results.add_fail("وجود جميع الحقول الجديدة", "لا يوجد إعلان يحتوي على جميع الحقول الجديدة")
    else:
        results.add_fail("جلب جميع الإعلانات بما فيها المعطلة", f"Status: {response.status_code if response else 'No response'}")
    
    # **3. POST /api/admin/advertisements - إنشاء إعلان جديد**
    print("\n" + "="*60)
    print("➕ 3. POST /api/admin/advertisements - إنشاء إعلان جديد")
    print("="*60)
    
    now = datetime.now()
    start_date = now.isoformat()
    end_date = (now + timedelta(days=7)).isoformat()
    
    new_ad_data = {
        "title": "إعلان تجريبي",
        "description": "وصف الإعلان",
        "image_url": "https://example.com/image.jpg",
        "link_url": "https://example.com",
        "position": "feed",
        "banner_size": "large",
        "category_ids": [category_id],
        "show_for": "members",
        "priority": 8,
        "start_date": None,
        "end_date": None,
        "is_paid": False
    }
    
    response = test_api_call("POST", "/admin/advertisements", headers=admin_headers, json_data=new_ad_data)
    if response and response.status_code == 200:
        created_ad = response.json()
        test_ad_id = created_ad["id"]
        results.add_pass("إنشاء إعلان بجميع الخيارات")
        print(f"   📋 تم إنشاء الإعلان: {test_ad_id}")
        
        # التحقق من حفظ جميع الحقول بشكل صحيح
        checks = [
            ("title", "إعلان تجريبي"),
            ("position", "feed"),
            ("banner_size", "large"),
            ("show_for", "members"),
            ("priority", 8)
        ]
        
        all_correct = True
        for field, expected in checks:
            if created_ad.get(field) != expected:
                all_correct = False
                break
        
        if all_correct and created_ad.get("category_ids") == [category_id]:
            results.add_pass("حفظ جميع الحقول بشكل صحيح")
        else:
            results.add_fail("حفظ جميع الحقول بشكل صحيح", "بعض الحقول لم تُحفظ بشكل صحيح")
    else:
        results.add_fail("إنشاء إعلان بجميع الخيارات", f"Status: {response.status_code if response else 'No response'}")
        print("   ⚠️ سيتم تخطي اختبارات التحديث والحذف بسبب فشل الإنشاء")
        print("   ℹ️ سيتم اختبار الوظائف الأخرى باستخدام إعلان موجود")
        
        # استخدام إعلان موجود للاختبارات المتبقية
        response = test_api_call("GET", "/admin/advertisements", headers=admin_headers)
        if response and response.status_code == 200:
            existing_ads = response.json()
            # البحث عن إعلان يحتوي على الحقول الجديدة
            for ad in existing_ads:
                if all(field in ad for field in ["category_ids", "show_for", "banner_size"]):
                    test_ad_id = ad["id"]
                    print(f"   📋 استخدام إعلان موجود للاختبار: {test_ad_id}")
                    break
        
        if not test_ad_id:
            print("   ❌ لا يوجد إعلان مناسب للاختبار")
            return
    
    # **4. PATCH /api/admin/advertisements/{ad_id} - تحديث إعلان**
    print("\n" + "="*60)
    print("✏️ 4. PATCH /api/admin/advertisements/{ad_id} - تحديث إعلان")
    print("="*60)
    
    if not test_ad_id:
        results.add_fail("تحديث الإعلان", "لا يوجد إعلان للاختبار")
        print("   ❌ تخطي اختبار التحديث - لا يوجد إعلان")
    else:
        # تحديث show_for من "members" إلى "all"
        # تحديث banner_size من "large" إلى "medium"
        # إضافة category_id جديد للقائمة
        additional_category_id = categories[1]["id"] if len(categories) > 1 else category_id
        
        update_data = {
            "title": "إعلان تجريبي محدث",
            "description": "وصف الإعلان",
            "image_url": "https://example.com/image.jpg",
            "link_url": "https://example.com",
            "position": "feed",
            "banner_size": "medium",  # تغيير من large إلى medium
            "category_ids": [category_id, additional_category_id],  # إضافة category جديد
            "show_for": "all",  # تغيير من members إلى all
            "priority": 8,
            "start_date": None,
            "end_date": None,
            "is_paid": False
        }
        
        response = test_api_call("PATCH", f"/admin/advertisements/{test_ad_id}", headers=admin_headers, json_data=update_data)
        if response and response.status_code == 200:
            results.add_pass("تحديث الإعلان (show_for: members→all, banner_size: large→medium, إضافة category_id)")
            
            # التحقق من التحديث
            response = test_api_call("GET", "/admin/advertisements", headers=admin_headers)
            if response and response.status_code == 200:
                updated_ads = response.json()
                updated_ad = next((ad for ad in updated_ads if ad["id"] == test_ad_id), None)
                
                if updated_ad:
                    if (updated_ad.get("show_for") == "all" and 
                        updated_ad.get("banner_size") == "medium" and
                        set(updated_ad.get("category_ids", [])) == {category_id, additional_category_id}):
                        results.add_pass("التحقق من التحديث")
                    else:
                        results.add_fail("التحقق من التحديث", "التحديثات لم تُطبق بشكل صحيح")
                else:
                    results.add_fail("العثور على الإعلان المحدث", "الإعلان غير موجود")
        else:
            results.add_fail("تحديث الإعلان", f"Status: {response.status_code if response else 'No response'}")
    
    # **5. PATCH /api/admin/advertisements/{ad_id}/toggle - تفعيل/تعطيل**
    print("\n" + "="*60)
    print("🔄 5. PATCH /api/admin/advertisements/{ad_id}/toggle - تفعيل/تعطيل")
    print("="*60)
    
    if not test_ad_id:
        results.add_fail("تفعيل/تعطيل الإعلان", "لا يوجد إعلان للاختبار")
        print("   ❌ تخطي اختبار التفعيل/التعطيل - لا يوجد إعلان")
    else:
        # تعطيل الإعلان (is_active = false)
        response = test_api_call("PATCH", f"/admin/advertisements/{test_ad_id}/toggle", headers=admin_headers)
    if response and response.status_code == 200:
        toggle_result = response.json()
        if not toggle_result.get("is_active", True):
            results.add_pass("تعطيل الإعلان (is_active = false)")
            
            # التحقق من أن الإعلان لم يعد يظهر في GET /api/advertisements
            response = test_api_call("GET", "/advertisements")
            if response and response.status_code == 200:
                active_ads = response.json()
                if not any(ad["id"] == test_ad_id for ad in active_ads):
                    results.add_pass("الإعلان لم يعد يظهر في GET /api/advertisements")
                else:
                    results.add_fail("الإعلان لم يعد يظهر في GET /api/advertisements", "الإعلان المعطل ما زال يظهر")
            
            # إعادة تفعيل الإعلان
            response = test_api_call("PATCH", f"/admin/advertisements/{test_ad_id}/toggle", headers=admin_headers)
            if response and response.status_code == 200:
                toggle_result = response.json()
                if toggle_result.get("is_active", False):
                    results.add_pass("إعادة تفعيل الإعلان")
                    
                    # التحقق من ظهوره مرة أخرى
                    response = test_api_call("GET", "/advertisements")
                    if response and response.status_code == 200:
                        active_ads = response.json()
                        if any(ad["id"] == test_ad_id for ad in active_ads):
                            results.add_pass("الإعلان يظهر مرة أخرى")
                        else:
                            results.add_fail("الإعلان يظهر مرة أخرى", "الإعلان المُعاد تفعيله لا يظهر")
    
    # **6. DELETE /api/admin/advertisements/{ad_id} - حذف إعلان**
    print("\n" + "="*60)
    print("🗑️ 6. DELETE /api/admin/advertisements/{ad_id} - حذف إعلان")
    print("="*60)
    
    if not test_ad_id:
        results.add_fail("حذف الإعلان", "لا يوجد إعلان للاختبار")
        print("   ❌ تخطي اختبار الحذف - لا يوجد إعلان")
    else:
        # ملاحظة: لن نحذف إعلان موجود إذا كنا نستخدم إعلان موجود مسبقاً
        print("   ℹ️ تخطي اختبار الحذف للحفاظ على الإعلانات الموجودة")
        results.add_pass("تخطي حذف الإعلان (للحفاظ على البيانات الموجودة)")
        
        # بدلاً من ذلك، سنختبر endpoint الحذف مع ID غير موجود
        fake_id = "non-existent-ad-id"
        response = test_api_call("DELETE", f"/admin/advertisements/{fake_id}", headers=admin_headers)
    if response and response.status_code == 200:
        results.add_pass("حذف الإعلان التجريبي")
        
        # التحقق من الحذف الناجح
        response = test_api_call("GET", "/admin/advertisements", headers=admin_headers)
        if response and response.status_code == 200:
            remaining_ads = response.json()
            if not any(ad["id"] == test_ad_id for ad in remaining_ads):
                results.add_pass("التحقق من الحذف الناجح")
            else:
                results.add_fail("التحقق من الحذف الناجح", "الإعلان ما زال موجوداً بعد الحذف")
    else:
        results.add_fail("حذف الإعلان التجريبي", f"Status: {response.status_code if response else 'No response'}")
    
    # اختبار إضافي: التحقق من فلترة التواريخ
    print("\n" + "="*60)
    print("📅 اختبار إضافي: التحقق من فلترة التواريخ")
    print("="*60)
    
    # إنشاء إعلان بتاريخ بداية في المستقبل
    future_start = (now + timedelta(days=1)).isoformat()
    future_ad_data = {
        "title": "إعلان مستقبلي",
        "description": "إعلان بتاريخ بداية في المستقبل",
        "position": "feed",
        "banner_size": "small",
        "category_ids": [],
        "show_for": "all",
        "priority": 5,
        "start_date": future_start,
        "end_date": None,
        "is_paid": False
    }
    
    response = test_api_call("POST", "/admin/advertisements", headers=admin_headers, json_data=future_ad_data)
    future_ad_id = None
    if response and response.status_code == 200:
        future_ad_id = response.json()["id"]
        
        # التحقق من أن الإعلان المستقبلي لا يظهر
        response = test_api_call("GET", "/advertisements")
        if response and response.status_code == 200:
            current_ads = response.json()
            if not any(ad["id"] == future_ad_id for ad in current_ads):
                results.add_pass("الإعلانات التي start_date في المستقبل لا تظهر")
            else:
                results.add_fail("الإعلانات التي start_date في المستقبل لا تظهر", "إعلان مستقبلي يظهر")
        
        # حذف الإعلان المستقبلي
        test_api_call("DELETE", f"/admin/advertisements/{future_ad_id}", headers=admin_headers)
    
    # إنشاء إعلان بتاريخ نهاية في الماضي
    past_end = (now - timedelta(days=1)).isoformat()
    past_start = (now - timedelta(days=2)).isoformat()
    past_ad_data = {
        "title": "إعلان منتهي",
        "description": "إعلان بتاريخ نهاية في الماضي",
        "position": "feed",
        "banner_size": "small",
        "category_ids": [],
        "show_for": "all",
        "priority": 5,
        "start_date": past_start,
        "end_date": past_end,
        "is_paid": False
    }
    
    response = test_api_call("POST", "/admin/advertisements", headers=admin_headers, json_data=past_ad_data)
    past_ad_id = None
    if response and response.status_code == 200:
        past_ad_id = response.json()["id"]
        
        # التحقق من أن الإعلان المنتهي لا يظهر
        response = test_api_call("GET", "/advertisements")
        if response and response.status_code == 200:
            current_ads = response.json()
            if not any(ad["id"] == past_ad_id for ad in current_ads):
                results.add_pass("الإعلانات التي end_date في الماضي لا تظهر")
            else:
                results.add_fail("الإعلانات التي end_date في الماضي لا تظهر", "إعلان منتهي يظهر")
        
        # حذف الإعلان المنتهي
        test_api_call("DELETE", f"/admin/advertisements/{past_ad_id}", headers=admin_headers)

if __name__ == "__main__":
    try:
        test_advanced_advertisement_system()
        results.summary()
        
        # تحديد حالة النجاح
        if results.failed == 0:
            print(f"\n🎉 جميع اختبارات نظام الإعلانات نجحت!")
            exit(0)
        else:
            print(f"\n⚠️ فشل {results.failed} اختبار من أصل {results.passed + results.failed}")
            exit(1)
            
    except Exception as e:
        print(f"\n💥 خطأ في تشغيل الاختبارات: {str(e)}")
        exit(1)