#!/usr/bin/env python3
"""
اختبار نهائي شامل قبل النشر - Arabic Review Test
Final comprehensive test before deployment
"""

import requests
import json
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
        self.critical_errors = []
    
    def add_pass(self, test_name):
        self.passed += 1
        print(f"✅ {test_name}")
    
    def add_fail(self, test_name, error, critical=False):
        self.failed += 1
        error_msg = f"{test_name}: {error}"
        self.errors.append(error_msg)
        if critical:
            self.critical_errors.append(error_msg)
        print(f"❌ {test_name}: {error}")
    
    def summary(self):
        total = self.passed + self.failed
        print(f"\n📊 نتائج الاختبار النهائي:")
        print(f"✅ نجح: {self.passed}/{total}")
        print(f"❌ فشل: {self.failed}/{total}")
        
        if self.critical_errors:
            print(f"\n🚨 أخطاء حرجة:")
            for error in self.critical_errors:
                print(f"  - {error}")
        
        if self.errors and not self.critical_errors:
            print(f"\n🔍 الأخطاء:")
            for error in self.errors:
                print(f"  - {error}")

results = TestResults()

def api_call(method, endpoint, headers=None, json_data=None, files=None):
    """مساعد لاستدعاء API"""
    try:
        url = f"{API_URL}{endpoint}"
        response = requests.request(method, url, headers=headers, json=json_data, files=files, timeout=30)
        return response
    except Exception as e:
        print(f"❌ خطأ في الاتصال مع {endpoint}: {str(e)}")
        return None

def test_authentication():
    """1. اختبار Authentication"""
    print("\n" + "="*60)
    print("🔐 1. اختبار Authentication")
    print("="*60)
    
    # تسجيل دخول admin@test.com / admin123
    print("\n👑 تسجيل دخول admin@test.com...")
    
    login_data = {"email": "admin@test.com", "password": "admin123"}
    response = api_call("POST", "/auth/login", json_data=login_data)
    
    if response and response.status_code == 200:
        login_result = response.json()
        admin_token = login_result["access_token"]
        user_info = login_result["user"]
        
        # التحقق من أن المستخدم approved
        if user_info.get("approval_status") == "approved":
            results.add_pass("تسجيل دخول admin@test.com مع التحقق من approved")
            print(f"   الدور: {user_info.get('role')}")
            print(f"   الحالة: {user_info.get('approval_status')}")
            return admin_token
        else:
            results.add_fail("التحقق من حالة الموافقة", f"المستخدم غير موافق عليه: {user_info.get('approval_status')}", critical=True)
            return None
    else:
        results.add_fail("تسجيل دخول admin@test.com", f"Status: {response.status_code if response else 'No response'}", critical=True)
        return None

def test_posts(token):
    """2. اختبار Posts"""
    print("\n" + "="*60)
    print("📄 2. اختبار Posts")
    print("="*60)
    
    if not token:
        results.add_fail("اختبار Posts", "لا يوجد token", critical=True)
        return []
    
    headers = {"Authorization": f"Bearer {token}"}
    created_posts = []
    
    # إنشاء منشور نوع "post"
    print("\n📝 إنشاء منشور نوع 'post'...")
    post_data = {
        "title": "دليل التجارة الإلكترونية الشامل",
        "body_markdown": "هذا منشور تجريبي يحتوي على معلومات مفيدة حول التجارة الإلكترونية.",
        "post_type": "post",
        "visibility": "members"
    }
    
    response = api_call("POST", "/posts", headers=headers, json_data=post_data)
    if response and response.status_code == 200:
        results.add_pass("إنشاء منشور نوع 'post'")
        created_posts.append(response.json()["id"])
    else:
        results.add_fail("إنشاء منشور نوع 'post'", f"Status: {response.status_code if response else 'No response'}", critical=True)
    
    # إنشاء منشور نوع "question"
    print("\n❓ إنشاء منشور نوع 'question'...")
    question_data = {
        "title": "كيف أبدأ في التجارة الإلكترونية؟",
        "body_markdown": "أريد أن أبدأ مشروع تجارة إلكترونية، ما هي أفضل الطرق؟",
        "post_type": "question",
        "visibility": "members"
    }
    
    response = api_call("POST", "/posts", headers=headers, json_data=question_data)
    if response and response.status_code == 200:
        results.add_pass("إنشاء منشور نوع 'question'")
        created_posts.append(response.json()["id"])
    else:
        results.add_fail("إنشاء منشور نوع 'question'", f"Status: {response.status_code if response else 'No response'}")
    
    # إنشاء منشور نوع "discussion"
    print("\n💬 إنشاء منشور نوع 'discussion'...")
    discussion_data = {
        "title": "مناقشة: مستقبل الذكاء الاصطناعي في التجارة",
        "body_markdown": "ما رأيكم في تأثير الذكاء الاصطناعي على مستقبل التجارة الإلكترونية؟",
        "post_type": "discussion",
        "visibility": "members"
    }
    
    response = api_call("POST", "/posts", headers=headers, json_data=discussion_data)
    if response and response.status_code == 200:
        results.add_pass("إنشاء منشور نوع 'discussion'")
        created_posts.append(response.json()["id"])
    else:
        results.add_fail("إنشاء منشور نوع 'discussion'", f"Status: {response.status_code if response else 'No response'}")
    
    # جلب المنشورات مع الفلترة
    print("\n🔍 جلب المنشورات مع الفلترة...")
    
    # جلب جميع المنشورات
    response = api_call("GET", "/posts")
    if response and response.status_code == 200:
        results.add_pass("جلب جميع المنشورات")
        posts = response.json()
        print(f"   تم جلب {len(posts)} منشور")
    else:
        results.add_fail("جلب جميع المنشورات", f"Status: {response.status_code if response else 'No response'}")
    
    # فلترة حسب post_type
    response = api_call("GET", "/posts?post_type=question")
    if response and response.status_code == 200:
        results.add_pass("فلترة المنشورات حسب النوع")
        filtered_posts = response.json()
        print(f"   تم جلب {len(filtered_posts)} منشور من نوع question")
    else:
        results.add_fail("فلترة المنشورات حسب النوع", f"Status: {response.status_code if response else 'No response'}")
    
    # حذف منشور
    if created_posts:
        print("\n🗑️ حذف منشور...")
        post_to_delete = created_posts[0]
        
        response = api_call("DELETE", f"/posts/{post_to_delete}", headers=headers)
        if response and response.status_code == 200:
            results.add_pass("حذف منشور")
        else:
            results.add_fail("حذف منشور", f"Status: {response.status_code if response else 'No response'}")
    
    return created_posts[1:] if len(created_posts) > 1 else []

def test_comments(token, post_ids):
    """3. اختبار Comments"""
    print("\n" + "="*60)
    print("💬 3. اختبار Comments")
    print("="*60)
    
    if not token or not post_ids:
        results.add_fail("اختبار Comments", "لا يوجد token أو منشورات للاختبار")
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    post_id = post_ids[0]
    
    # إضافة تعليق
    print("\n✍️ إضافة تعليق...")
    comment_data = {"body_markdown": "هذا تعليق مفيد جداً، شكراً لك على المشاركة الرائعة!"}
    
    response = api_call("POST", f"/posts/{post_id}/comments", headers=headers, json_data=comment_data)
    if response and response.status_code == 200:
        results.add_pass("إضافة تعليق")
    else:
        results.add_fail("إضافة تعليق", f"Status: {response.status_code if response else 'No response'}")
    
    # جلب التعليقات
    print("\n📖 جلب التعليقات...")
    response = api_call("GET", f"/posts/{post_id}/comments")
    if response and response.status_code == 200:
        results.add_pass("جلب التعليقات")
        comments = response.json()
        print(f"   تم جلب {len(comments)} تعليق")
    else:
        results.add_fail("جلب التعليقات", f"Status: {response.status_code if response else 'No response'}")

def test_reactions(token, post_ids):
    """4. اختبار Reactions"""
    print("\n" + "="*60)
    print("👍 4. اختبار Reactions")
    print("="*60)
    
    if not token or not post_ids:
        results.add_fail("اختبار Reactions", "لا يوجد token أو منشورات للاختبار")
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    post_id = post_ids[0]
    
    # إضافة reaction
    print("\n❤️ إضافة reaction...")
    response = api_call("POST", f"/posts/{post_id}/react?reaction_type=like", headers=headers)
    if response and response.status_code == 200:
        results.add_pass("إضافة reaction")
    else:
        results.add_fail("إضافة reaction", f"Status: {response.status_code if response else 'No response'}")
    
    # جلب reactions
    print("\n📊 جلب reactions...")
    response = api_call("GET", f"/posts/{post_id}/reactions", headers=headers)
    if response and response.status_code == 200:
        results.add_pass("جلب reactions")
        reactions_data = response.json()
        print(f"   إجمالي التفاعلات: {reactions_data.get('total', 0)}")
    else:
        results.add_fail("جلب reactions", f"Status: {response.status_code if response else 'No response'}")

def test_attachments(token, post_ids):
    """5. اختبار Attachments"""
    print("\n" + "="*60)
    print("📎 5. اختبار Attachments")
    print("="*60)
    
    if not token or not post_ids:
        results.add_fail("اختبار Attachments", "لا يوجد token أو منشورات للاختبار")
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    post_id = post_ids[0]
    
    # رفع صورة
    print("\n🖼️ رفع صورة...")
    
    # إنشاء صورة وهمية صغيرة (1x1 pixel PNG)
    fake_image_data = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChAI9jU77mgAAAABJRU5ErkJggg==")
    
    files = {
        'file': ('test_image.png', fake_image_data, 'image/png')
    }
    
    try:
        url = f"{API_URL}/posts/{post_id}/attachments/upload"
        response = requests.post(url, headers=headers, files=files, timeout=30)
        if response and response.status_code == 200:
            results.add_pass("رفع صورة")
        else:
            results.add_fail("رفع صورة", f"Status: {response.status_code if response else 'No response'}")
    except Exception as e:
        results.add_fail("رفع صورة", f"خطأ في الاتصال: {str(e)}")
    
    # رفع فيديو (محاكاة)
    print("\n🎥 رفع فيديو...")
    
    # إنشاء ملف فيديو وهمي صغير
    fake_video_data = b"fake_video_content_for_testing"
    
    files = {
        'file': ('test_video.mp4', fake_video_data, 'video/mp4')
    }
    
    try:
        url = f"{API_URL}/posts/{post_id}/attachments/upload"
        response = requests.post(url, headers=headers, files=files, timeout=30)
        if response and response.status_code == 200:
            results.add_pass("رفع فيديو")
        else:
            results.add_fail("رفع فيديو", f"Status: {response.status_code if response else 'No response'}")
    except Exception as e:
        results.add_fail("رفع فيديو", f"خطأ في الاتصال: {str(e)}")

def test_ai_assistant(token):
    """6. اختبار AI Assistant"""
    print("\n" + "="*60)
    print("🤖 6. اختبار AI Assistant")
    print("="*60)
    
    if not token:
        results.add_fail("اختبار AI Assistant", "لا يوجد token", critical=True)
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # إنشاء محادثة
    print("\n💬 إنشاء محادثة...")
    ai_request = {
        "message": "ما هي أفضل استراتيجيات التسويق الرقمي للمتاجر الإلكترونية في السوق العربي؟"
    }
    
    response = api_call("POST", "/ai/ask", headers=headers, json_data=ai_request)
    if response and response.status_code == 200:
        results.add_pass("إنشاء محادثة")
        ai_response = response.json()
        conversation_id = ai_response.get("conversation_id")
        answer = ai_response.get("answer", "")
        
        # التحقق من الرد
        print("\n🔍 التحقق من الرد...")
        if len(answer) > 50:  # رد معقول الطول
            results.add_pass("التحقق من طول الرد")
        else:
            results.add_fail("التحقق من طول الرد", f"الرد قصير جداً: {len(answer)} حرف")
        
        # التحقق من أن الرد باللغة العربية
        if any(ord(char) > 127 for char in answer):  # يحتوي على أحرف غير ASCII (عربية)
            results.add_pass("الرد باللغة العربية")
        else:
            results.add_fail("الرد باللغة العربية", "الرد ليس باللغة العربية")
        
        print(f"   طول الرد: {len(answer)} حرف")
        print(f"   بداية الرد: {answer[:100]}...")
        
        # إرسال رسالة
        if conversation_id:
            print("\n📨 إرسال رسالة في المحادثة...")
            ai_request2 = {
                "message": "هل يمكنك إعطائي مثال عملي؟",
                "conversation_id": conversation_id
            }
            
            response = api_call("POST", "/ai/ask", headers=headers, json_data=ai_request2)
            if response and response.status_code == 200:
                results.add_pass("إرسال رسالة في المحادثة")
            else:
                results.add_fail("إرسال رسالة في المحادثة", f"Status: {response.status_code if response else 'No response'}")
    else:
        results.add_fail("إنشاء محادثة", f"Status: {response.status_code if response else 'No response'}", critical=True)

def run_arabic_review_test():
    """تشغيل الاختبار النهائي الشامل"""
    print("🚀 بدء الاختبار النهائي الشامل قبل النشر...")
    print("🎯 الميزات المطلوبة: Authentication, Posts, Comments, Reactions, Attachments, AI Assistant")
    
    # 1. Authentication
    admin_token = test_authentication()
    
    # 2. Posts
    post_ids = test_posts(admin_token)
    
    # 3. Comments
    test_comments(admin_token, post_ids)
    
    # 4. Reactions
    test_reactions(admin_token, post_ids)
    
    # 5. Attachments
    test_attachments(admin_token, post_ids)
    
    # 6. AI Assistant
    test_ai_assistant(admin_token)
    
    # النتائج النهائية
    results.summary()
    
    # تحديد حالة النجاح
    if results.critical_errors:
        print(f"\n🚨 فشل الاختبار بسبب أخطاء حرجة!")
        return False
    elif results.failed == 0:
        print(f"\n🎉 جميع الاختبارات نجحت! المنصة جاهزة للنشر.")
        return True
    else:
        print(f"\n⚠️ نجح معظم الاختبارات مع بعض المشاكل الطفيفة.")
        return True

if __name__ == "__main__":
    try:
        success = run_arabic_review_test()
        exit(0 if success else 1)
    except Exception as e:
        print(f"\n💥 خطأ في تشغيل الاختبارات: {str(e)}")
        exit(1)