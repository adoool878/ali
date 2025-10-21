#!/usr/bin/env python3
"""
اختبار مخصص لمشكلة عدم ظهور المنشورات بعد الإنشاء
Specific test for "Posts not appearing after creation" issue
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
    """مساعد لاستدعاء API مع معالجة الأخطاء"""
    try:
        url = f"{API_URL}{endpoint}"
        response = requests.request(method, url, headers=headers, json=json_data, timeout=60)
        return response
    except requests.exceptions.RequestException as e:
        print(f"❌ خطأ في الاتصال مع {url}: {str(e)}")
        return None

def test_post_creation_issue():
    """اختبار مشكلة عدم ظهور المنشورات بعد الإنشاء"""
    
    print("🚨 URGENT: اختبار مشكلة عدم ظهور المنشورات بعد الإنشاء")
    print("="*80)
    
    # Test 1: Login as admin@test.com
    print("\n🔑 Test 1: تسجيل دخول admin@test.com / admin123...")
    
    login_data = {"email": "admin@test.com", "password": "admin123"}
    response = test_api_call("POST", "/auth/login", json_data=login_data)
    
    if not response:
        results.add_fail("تسجيل دخول admin", "لا توجد استجابة من الخادم")
        return
    
    if response.status_code != 200:
        results.add_fail("تسجيل دخول admin", f"Status: {response.status_code}, Response: {response.text}")
        return
    
    login_response = response.json()
    admin_token = login_response["access_token"]
    admin_user = login_response["user"]
    
    print(f"   ✅ تم تسجيل الدخول بنجاح")
    print(f"   👤 المستخدم: {admin_user.get('email')}")
    print(f"   🎭 الدور: {admin_user.get('role')}")
    print(f"   ✅ حالة الموافقة: {admin_user.get('approval_status')}")
    
    # Check user approval status
    if admin_user.get("approval_status") != "approved":
        results.add_fail("حالة موافقة admin", f"المستخدم غير موافق عليه: {admin_user.get('approval_status')}")
        print(f"   ⚠️ تحذير: المستخدم admin غير موافق عليه - هذا قد يمنع ظهور المنشورات!")
        return
    else:
        results.add_pass("تسجيل دخول admin مع التحقق من الموافقة")
    
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Test 2: Create a new quick post with text only
    print("\n📝 Test 2: إنشاء منشور سريع جديد (نص فقط)...")
    
    current_time = int(time.time())
    post_data = {
        "title": f"اختبار عاجل - منشور {current_time}",
        "body_markdown": f"هذا منشور اختبار عاجل تم إنشاؤه في {current_time} للتحقق من مشكلة عدم الظهور",
        "post_type": "post",
        "visibility": "members"
    }
    
    response = test_api_call("POST", "/posts", headers=headers, json_data=post_data)
    
    if not response:
        results.add_fail("إنشاء منشور", "لا توجد استجابة من الخادم")
        return
    
    if response.status_code != 200:
        results.add_fail("إنشاء منشور", f"Status: {response.status_code}, Response: {response.text}")
        return
    
    post_response = response.json()
    new_post_id = post_response.get("id")
    
    if not new_post_id:
        results.add_fail("الحصول على post ID", "لم يتم إرجاع post ID في الاستجابة")
        return
    
    print(f"   ✅ تم إنشاء المنشور بنجاح")
    print(f"   🆔 Post ID: {new_post_id}")
    print(f"   📄 العنوان: {post_response.get('title')}")
    print(f"   👁️ الرؤية: {post_response.get('visibility')}")
    print(f"   📊 منشور: {post_response.get('is_published')}")
    
    results.add_pass("إنشاء منشور وإرجاع Post ID")
    
    # Test 3: Check if post exists in database (direct check)
    print("\n🔍 Test 3: التحقق من وجود المنشور في قاعدة البيانات...")
    
    response = test_api_call("GET", f"/posts/{new_post_id}")
    
    if not response:
        results.add_fail("التحقق من وجود المنشور", "لا توجد استجابة من الخادم")
        return
    
    if response.status_code != 200:
        results.add_fail("التحقق من وجود المنشور", f"Status: {response.status_code}, Response: {response.text}")
        return
    
    post_details = response.json()
    print(f"   ✅ المنشور موجود في قاعدة البيانات")
    print(f"   📊 is_published: {post_details.get('is_published')}")
    print(f"   👁️ visibility: {post_details.get('visibility')}")
    print(f"   👤 author_id: {post_details.get('author_id')}")
    print(f"   📅 created_at: {post_details.get('created_at')}")
    
    results.add_pass("المنشور موجود في قاعدة البيانات")
    
    # Test 4: List all recent posts (no filters)
    print("\n📋 Test 4: جلب جميع المنشورات الحديثة (بدون فلاتر)...")
    
    response = test_api_call("GET", "/posts")
    
    if not response:
        results.add_fail("جلب جميع المنشورات", "لا توجد استجابة من الخادم")
        return
    
    if response.status_code != 200:
        results.add_fail("جلب جميع المنشورات", f"Status: {response.status_code}, Response: {response.text}")
        return
    
    all_posts = response.json()
    print(f"   📊 إجمالي المنشورات: {len(all_posts)}")
    
    # Check if our new post appears in the list
    new_post_found = False
    for post in all_posts:
        if post.get("id") == new_post_id:
            new_post_found = True
            print(f"   ✅ المنشور الجديد موجود في القائمة!")
            print(f"   📊 is_published: {post.get('is_published')}")
            print(f"   👁️ visibility: {post.get('visibility')}")
            break
    
    if new_post_found:
        results.add_pass("المنشور الجديد يظهر في قائمة جميع المنشورات")
    else:
        results.add_fail("المنشور الجديد يظهر في قائمة جميع المنشورات", "المنشور غير موجود في القائمة")
        
        # Debug: Show first few posts
        print(f"   🔍 أول 3 منشورات في القائمة:")
        for i, post in enumerate(all_posts[:3]):
            print(f"     {i+1}. ID: {post.get('id')}, Title: {post.get('title', 'No title')[:50]}")
    
    # Test 5: Check post properties in detail
    print("\n🔍 Test 5: فحص خصائص المنشور بالتفصيل...")
    
    if post_details.get("is_published") != True:
        results.add_fail("خاصية is_published", f"متوقع True، وُجد {post_details.get('is_published')}")
    else:
        results.add_pass("خاصية is_published صحيحة")
    
    visibility = post_details.get("visibility")
    if visibility not in ["members", "public"]:
        results.add_fail("خاصية visibility", f"قيمة غير صحيحة: {visibility}")
    else:
        results.add_pass("خاصية visibility صحيحة")
        print(f"   👁️ الرؤية: {visibility}")
    
    # Test 6: Check user approval status (detailed)
    print("\n👤 Test 6: فحص حالة موافقة المستخدم بالتفصيل...")
    
    response = test_api_call("GET", "/auth/me", headers=headers)
    
    if response and response.status_code == 200:
        user_info = response.json()
        approval_status = user_info.get("approval_status")
        user_role = user_info.get("role")
        
        print(f"   👤 البريد الإلكتروني: {user_info.get('email')}")
        print(f"   🎭 الدور: {user_role}")
        print(f"   ✅ حالة الموافقة: {approval_status}")
        
        if approval_status == "pending":
            results.add_fail("حالة موافقة المستخدم", "المستخدم في حالة انتظار موافقة - هذا يفسر عدم ظهور المنشورات!")
            print(f"   🚨 تحذير: المستخدم في حالة انتظار موافقة!")
            print(f"   💡 الحل: يجب موافقة المستخدم من قبل المشرف")
        elif approval_status == "approved":
            results.add_pass("حالة موافقة المستخدم")
        else:
            results.add_fail("حالة موافقة المستخدم", f"حالة غير متوقعة: {approval_status}")
    else:
        results.add_fail("جلب معلومات المستخدم", f"Status: {response.status_code if response else 'No response'}")
    
    # Test 7: Test different filters
    print("\n🔍 Test 7: اختبار الفلاتر المختلفة...")
    
    # Test with visibility filter
    for visibility_filter in ["members", "public"]:
        print(f"\n   🔍 اختبار فلتر visibility={visibility_filter}...")
        
        response = test_api_call("GET", f"/posts?visibility={visibility_filter}")
        
        if response and response.status_code == 200:
            filtered_posts = response.json()
            post_found_in_filter = any(post.get("id") == new_post_id for post in filtered_posts)
            
            print(f"     📊 عدد المنشورات: {len(filtered_posts)}")
            
            if visibility_filter == post_details.get("visibility"):
                if post_found_in_filter:
                    results.add_pass(f"فلتر visibility={visibility_filter}")
                    print(f"     ✅ المنشور موجود في فلتر {visibility_filter}")
                else:
                    results.add_fail(f"فلتر visibility={visibility_filter}", "المنشور غير موجود في الفلتر المناسب")
            else:
                if not post_found_in_filter:
                    print(f"     ✅ المنشور غير موجود في فلتر {visibility_filter} (صحيح)")
                else:
                    results.add_fail(f"فلتر visibility={visibility_filter}", "المنشور موجود في فلتر غير مناسب")
        else:
            results.add_fail(f"فلتر visibility={visibility_filter}", f"Status: {response.status_code if response else 'No response'}")
    
    # Test with post_type filter
    print(f"\n   🔍 اختبار فلتر post_type=post...")
    
    response = test_api_call("GET", "/posts?post_type=post")
    
    if response and response.status_code == 200:
        type_filtered_posts = response.json()
        post_found_in_type_filter = any(post.get("id") == new_post_id for post in type_filtered_posts)
        
        print(f"     📊 عدد المنشورات من نوع post: {len(type_filtered_posts)}")
        
        if post_found_in_type_filter:
            results.add_pass("فلتر post_type=post")
            print(f"     ✅ المنشور موجود في فلتر post_type=post")
        else:
            results.add_fail("فلتر post_type=post", "المنشور غير موجود في فلتر النوع")
    else:
        results.add_fail("فلتر post_type=post", f"Status: {response.status_code if response else 'No response'}")
    
    # Test 8: Test without any authentication (public access)
    print("\n🌐 Test 8: اختبار الوصول العام (بدون مصادقة)...")
    
    response = test_api_call("GET", "/posts")
    
    if response and response.status_code == 200:
        public_posts = response.json()
        post_found_publicly = any(post.get("id") == new_post_id for post in public_posts)
        
        print(f"   📊 عدد المنشورات للعامة: {len(public_posts)}")
        
        if post_details.get("visibility") == "public":
            if post_found_publicly:
                results.add_pass("الوصول العام للمنشور العام")
            else:
                results.add_fail("الوصول العام للمنشور العام", "المنشور العام غير مرئي للعامة")
        else:
            # For members-only posts, they might still be visible in the list but with limited info
            print(f"   ℹ️ المنشور للأعضاء فقط، الرؤية العامة: {'موجود' if post_found_publicly else 'غير موجود'}")
            results.add_pass("الوصول العام للمنشورات")
    else:
        results.add_fail("الوصول العام للمنشورات", f"Status: {response.status_code if response else 'No response'}")
    
    # Test 9: Create another post and verify both appear
    print("\n📝 Test 9: إنشاء منشور آخر والتحقق من ظهور كليهما...")
    
    current_time2 = int(time.time())
    post_data2 = {
        "title": f"منشور ثاني للاختبار - {current_time2}",
        "body_markdown": f"هذا منشور ثاني للتأكد من أن المشكلة ليست في منشور واحد فقط - {current_time2}",
        "post_type": "question",
        "visibility": "public"
    }
    
    response = test_api_call("POST", "/posts", headers=headers, json_data=post_data2)
    
    if response and response.status_code == 200:
        second_post_response = response.json()
        second_post_id = second_post_response.get("id")
        
        print(f"   ✅ تم إنشاء المنشور الثاني: {second_post_id}")
        
        # Check if both posts appear in the list
        response = test_api_call("GET", "/posts")
        if response and response.status_code == 200:
            all_posts_after = response.json()
            
            first_post_found = any(post.get("id") == new_post_id for post in all_posts_after)
            second_post_found = any(post.get("id") == second_post_id for post in all_posts_after)
            
            print(f"   📊 إجمالي المنشورات بعد الإضافة: {len(all_posts_after)}")
            print(f"   🔍 المنشور الأول موجود: {'✅' if first_post_found else '❌'}")
            print(f"   🔍 المنشور الثاني موجود: {'✅' if second_post_found else '❌'}")
            
            if first_post_found and second_post_found:
                results.add_pass("ظهور المنشورات المتعددة")
            else:
                results.add_fail("ظهور المنشورات المتعددة", f"الأول: {first_post_found}, الثاني: {second_post_found}")
        else:
            results.add_fail("جلب المنشورات بعد إضافة الثاني", f"Status: {response.status_code if response else 'No response'}")
    else:
        results.add_fail("إنشاء المنشور الثاني", f"Status: {response.status_code if response else 'No response'}")
    
    # Test 10: Check sorting and ordering
    print("\n📊 Test 10: اختبار الترتيب والفرز...")
    
    for sort_by in ["newest", "most_viewed", "most_engaged"]:
        print(f"\n   📊 اختبار ترتيب {sort_by}...")
        
        response = test_api_call("GET", f"/posts?sort_by={sort_by}")
        
        if response and response.status_code == 200:
            sorted_posts = response.json()
            post_found_in_sort = any(post.get("id") == new_post_id for post in sorted_posts)
            
            print(f"     📊 عدد المنشورات في ترتيب {sort_by}: {len(sorted_posts)}")
            
            if post_found_in_sort:
                # Find position of our post
                post_position = next((i for i, post in enumerate(sorted_posts) if post.get("id") == new_post_id), -1)
                print(f"     📍 موقع المنشور في الترتيب: {post_position + 1}")
                results.add_pass(f"ترتيب {sort_by}")
            else:
                results.add_fail(f"ترتيب {sort_by}", "المنشور غير موجود في الترتيب")
        else:
            results.add_fail(f"ترتيب {sort_by}", f"Status: {response.status_code if response else 'No response'}")

if __name__ == "__main__":
    try:
        test_post_creation_issue()
        results.summary()
        
        # تحديد حالة النجاح
        if results.failed == 0:
            print(f"\n🎉 جميع الاختبارات نجحت! المنشورات تظهر بشكل صحيح.")
            exit(0)
        else:
            print(f"\n⚠️ فشل {results.failed} اختبار من أصل {results.passed + results.failed}")
            print(f"\n🔍 تحليل المشكلة:")
            if any("حالة موافقة" in error for error in results.errors):
                print(f"   🚨 المشكلة الرئيسية: المستخدم غير موافق عليه")
                print(f"   💡 الحل: يجب موافقة المستخدم admin@test.com من قبل مشرف آخر")
            elif any("المنشور غير موجود في القائمة" in error for error in results.errors):
                print(f"   🚨 المشكلة الرئيسية: المنشورات لا تظهر في قائمة GET /api/posts")
                print(f"   💡 قد تكون مشكلة في فلترة المنشورات أو الاستعلام")
            else:
                print(f"   🚨 مشكلة أخرى - راجع الأخطاء أعلاه")
            exit(1)
            
    except Exception as e:
        print(f"\n💥 خطأ في تشغيل الاختبارات: {str(e)}")
        exit(1)