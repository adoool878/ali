#!/usr/bin/env python3
"""
اختبار مخصص لمشكلة تحميل المرفقات
Focused test for attachment download issues
"""

import requests
import json
import base64
from pathlib import Path
import asyncio
import pymongo
from motor.motor_asyncio import AsyncIOMotorClient

# Configuration
BASE_URL = "https://arabic-community.preview.emergentagent.com"
API_URL = f"{BASE_URL}/api"

def login_admin():
    """تسجيل دخول المشرف"""
    login_data = {"email": "admin@test.com", "password": "admin123"}
    response = requests.post(f"{API_URL}/auth/login", json=login_data)
    if response.status_code == 200:
        return response.json()["access_token"]
    else:
        print(f"❌ فشل تسجيل دخول المشرف: {response.status_code}")
        return None

def get_all_posts_with_attachments(token):
    """جلب جميع المنشورات التي تحتوي على مرفقات"""
    headers = {"Authorization": f"Bearer {token}"}
    
    # جلب جميع المنشورات
    response = requests.get(f"{API_URL}/posts", headers=headers)
    if response.status_code != 200:
        print(f"❌ فشل جلب المنشورات: {response.status_code}")
        return []
    
    posts = response.json()
    posts_with_attachments = []
    
    print(f"🔍 فحص {len(posts)} منشور للبحث عن مرفقات...")
    
    for post in posts:
        post_id = post["id"]
        
        # جلب مرفقات المنشور
        response = requests.get(f"{API_URL}/posts/{post_id}/attachments", headers=headers)
        if response.status_code == 200:
            attachments = response.json()
            if attachments:
                posts_with_attachments.append({
                    "post_id": post_id,
                    "post_title": post.get("title", "بدون عنوان"),
                    "attachments": attachments
                })
                title = post.get('title') or 'بدون عنوان'
                print(f"📎 المنشور '{title[:50]}': {len(attachments)} مرفق")
    
    return posts_with_attachments

async def check_attachment_in_database(attachment_id):
    """فحص المرفق في قاعدة البيانات"""
    try:
        mongo_url = "mongodb://localhost:27017"
        client = AsyncIOMotorClient(mongo_url)
        db = client["arabic_community"]
        attachment = await db.attachments.find_one({"id": attachment_id}, {"_id": 0})
        client.close()
        return attachment
    except Exception as e:
        print(f"❌ خطأ في الاتصال بقاعدة البيانات: {str(e)}")
        return None

def test_attachment_download(attachment_id, token):
    """اختبار تحميل مرفق محدد"""
    print(f"\n🔍 اختبار المرفق: {attachment_id}")
    
    # فحص قاعدة البيانات
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    attachment_doc = loop.run_until_complete(check_attachment_in_database(attachment_id))
    loop.close()
    
    if not attachment_doc:
        print(f"❌ المرفق غير موجود في قاعدة البيانات")
        return False
    
    print(f"✅ المرفق موجود في قاعدة البيانات:")
    print(f"   📄 النوع: {attachment_doc.get('kind')}")
    print(f"   📏 الحجم: {attachment_doc.get('file_size')} bytes")
    print(f"   🎭 MIME: {attachment_doc.get('mime_type')}")
    print(f"   📝 العنوان: {attachment_doc.get('title')}")
    
    # فحص نظام الملفات
    file_data_field = attachment_doc.get("file_data", "")
    if len(file_data_field) < 500 and ("/" in file_data_field or file_data_field.endswith(('.mp4', '.mov', '.jpg', '.jpeg', '.png', '.webm', '.pdf'))):
        print(f"   💾 نظام الملفات: {file_data_field}")
        
        file_path = Path("/app/backend/uploads") / file_data_field
        if file_path.exists():
            actual_size = file_path.stat().st_size
            print(f"   ✅ الملف موجود على الخادم: {actual_size} bytes")
        else:
            print(f"   ❌ الملف غير موجود على الخادم: {file_path}")
            return False
    else:
        print(f"   💾 نظام قديم: base64 data ({len(file_data_field)} chars)")
    
    # اختبار التحميل
    print(f"   ⬇️ محاولة التحميل...")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{API_URL}/attachments/{attachment_id}/download", headers=headers)
    
    print(f"   📊 Status Code: {response.status_code}")
    print(f"   📋 Headers: {dict(response.headers)}")
    
    if response.status_code == 200:
        content_length = len(response.content)
        content_type = response.headers.get('content-type', 'unknown')
        
        print(f"   ✅ تحميل ناجح!")
        print(f"   📏 حجم المحتوى: {content_length} bytes")
        print(f"   🎭 Content-Type: {content_type}")
        
        if content_length > 0:
            return True
        else:
            print(f"   ⚠️ المحتوى فارغ!")
            return False
    else:
        print(f"   ❌ فشل التحميل: {response.status_code}")
        try:
            error_detail = response.json().get("detail", "خطأ غير محدد")
            print(f"   📝 تفاصيل الخطأ: {error_detail}")
        except:
            print(f"   📝 نص الاستجابة: {response.text[:200]}")
        return False

def create_test_post_with_attachment(token):
    """إنشاء منشور جديد مع مرفق للاختبار"""
    headers = {"Authorization": f"Bearer {token}"}
    
    # إنشاء منشور
    post_data = {
        "title": "اختبار تحميل المرفقات - تشخيص المشكلة",
        "body_markdown": "هذا منشور لاختبار مشكلة تحميل المرفقات المبلغ عنها في المراجعة",
        "post_type": "post",
        "visibility": "members"
    }
    
    response = requests.post(f"{API_URL}/posts", headers=headers, json=post_data)
    if response.status_code != 200:
        print(f"❌ فشل إنشاء المنشور: {response.status_code}")
        return None, None
    
    post_id = response.json()["id"]
    print(f"✅ تم إنشاء منشور جديد: {post_id}")
    
    # رفع صورة اختبار
    print("📤 رفع صورة اختبار...")
    
    # إنشاء صورة PNG صغيرة
    image_data = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChAI9jU77mgAAAABJRU5ErkJggg==")
    
    files = {
        'file': ('test_attachment_debug.png', image_data, 'image/png')
    }
    
    response = requests.post(f"{API_URL}/posts/{post_id}/attachments/upload", headers=headers, files=files)
    if response.status_code == 200:
        attachment_data = response.json()
        attachment_id = attachment_data.get("id")
        print(f"✅ تم رفع المرفق: {attachment_id}")
        return post_id, attachment_id
    else:
        print(f"❌ فشل رفع المرفق: {response.status_code}")
        return post_id, None

def main():
    """الدالة الرئيسية للاختبار"""
    print("🚀 بدء اختبار تشخيص مشكلة تحميل المرفقات")
    print("="*60)
    
    # تسجيل دخول المشرف
    print("🔑 تسجيل دخول المشرف...")
    token = login_admin()
    if not token:
        return
    
    print("✅ تم تسجيل دخول المشرف بنجاح")
    
    # Test 1: جلب المنشورات الموجودة مع المرفقات
    print(f"\n📋 Test 1: جلب المنشورات الموجودة مع المرفقات...")
    posts_with_attachments = get_all_posts_with_attachments(token)
    
    print(f"\n📊 تم العثور على {len(posts_with_attachments)} منشور يحتوي على مرفقات")
    
    # اختبار تحميل المرفقات الموجودة
    successful_downloads = 0
    failed_downloads = 0
    
    for post_data in posts_with_attachments[:3]:  # اختبار أول 3 منشورات فقط
        title = post_data['post_title'] or 'بدون عنوان'
        print(f"\n📄 المنشور: {title[:50]}")
        
        for attachment in post_data['attachments'][:2]:  # أول مرفقين من كل منشور
            attachment_id = attachment['id']
            if test_attachment_download(attachment_id, token):
                successful_downloads += 1
            else:
                failed_downloads += 1
    
    # Test 2: إنشاء منشور جديد مع مرفق واختبار التحميل الفوري
    print(f"\n📝 Test 2: إنشاء منشور جديد مع مرفق...")
    post_id, attachment_id = create_test_post_with_attachment(token)
    
    if attachment_id:
        print(f"\n⚡ اختبار التحميل الفوري للمرفق الجديد...")
        if test_attachment_download(attachment_id, token):
            successful_downloads += 1
        else:
            failed_downloads += 1
    
    # Test 3: فحص مجلد uploads
    print(f"\n📁 Test 3: فحص مجلد /app/backend/uploads/...")
    
    try:
        uploads_dir = Path("/app/backend/uploads")
        if uploads_dir.exists():
            files_in_uploads = list(uploads_dir.glob("*"))
            print(f"✅ مجلد uploads موجود: {len(files_in_uploads)} ملف")
            
            # عرض أول 10 ملفات
            for file_path in files_in_uploads[:10]:
                if file_path.is_file():
                    file_size = file_path.stat().st_size
                    print(f"   📄 {file_path.name}: {file_size} bytes")
        else:
            print(f"❌ مجلد uploads غير موجود: {uploads_dir}")
    except Exception as e:
        print(f"❌ خطأ في فحص مجلد uploads: {str(e)}")
    
    # النتائج النهائية
    print(f"\n📊 ملخص النتائج:")
    print(f"="*40)
    print(f"✅ تحميلات ناجحة: {successful_downloads}")
    print(f"❌ تحميلات فاشلة: {failed_downloads}")
    
    total_tests = successful_downloads + failed_downloads
    if total_tests > 0:
        success_rate = (successful_downloads / total_tests) * 100
        print(f"📊 معدل النجاح: {success_rate:.1f}%")
        
        if failed_downloads == 0:
            print(f"\n🎉 جميع اختبارات التحميل نجحت! لا توجد مشكلة في تحميل المرفقات.")
        else:
            print(f"\n⚠️ يوجد مشاكل في تحميل المرفقات:")
            print(f"   - {failed_downloads} من {total_tests} تحميلات فشلت")
            print(f"   - يُنصح بفحص:")
            print(f"     • وجود الملفات في /app/backend/uploads/")
            print(f"     • صحة بيانات file_data في قاعدة البيانات")
            print(f"     • صلاحيات الوصول للملفات")
    else:
        print(f"⚠️ لم يتم العثور على مرفقات للاختبار")

if __name__ == "__main__":
    main()