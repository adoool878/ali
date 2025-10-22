# دليل نقل المشروع إلى Replit

## 📋 متطلبات المشروع

### Backend (FastAPI + Python)
- Python 3.11+
- FastAPI
- MongoDB
- المكتبات في `/app/backend/requirements.txt`

### Frontend (React)
- Node.js 18+
- Yarn
- المكتبات في `/app/frontend/package.json`

## 🚀 خطوات الإعداد في Replit

### 1️⃣ إعداد MongoDB
```bash
# استخدم MongoDB Atlas (مجاني)
# 1. انتقل إلى https://www.mongodb.com/cloud/atlas
# 2. أنشئ حساب مجاني
# 3. أنشئ Cluster جديد
# 4. احصل على Connection String
# مثال: mongodb+srv://username:password@cluster.mongodb.net/dbname
```

### 2️⃣ إعداد Backend

```bash
# الانتقال إلى مجلد Backend
cd backend

# تثبيت المتطلبات
pip install -r requirements.txt

# إنشاء ملف .env
cat > .env << EOF
MONGO_URL=mongodb+srv://your-connection-string
DB_NAME=community_app
JWT_SECRET=your-secret-key-here-change-in-production
OPENAI_API_KEY=your-openai-key-if-needed
EOF

# تشغيل Backend
uvicorn server:app --host 0.0.0.0 --port 8001
```

### 3️⃣ إعداد Frontend

```bash
# في terminal جديد، انتقل إلى Frontend
cd frontend

# تثبيت المكتبات
yarn install

# إنشاء ملف .env
cat > .env << EOF
REACT_APP_BACKEND_URL=https://your-replit-backend-url.repl.co
EOF

# تشغيل Frontend
yarn start
```

### 4️⃣ إعداد Replit (ملف .replit)

أنشئ ملف `.replit` في الجذر:

```toml
run = "bash start.sh"

[nix]
channel = "stable-22_11"

[env]
PATH = "/home/runner/$REPL_SLUG/.config/poetry/bin:/home/runner/$REPL_SLUG/venv/bin:${PATH}"

[languages.python]
pattern = "**/*.py"

[languages.javascript]
pattern = "**/{*.js,*.jsx,*.ts,*.tsx}"
```

### 5️⃣ سكريبت التشغيل (start.sh)

أنشئ ملف `start.sh` في الجذر:

```bash
#!/bin/bash

# تشغيل Backend في الخلفية
cd backend
pip install -r requirements.txt
uvicorn server:app --host 0.0.0.0 --port 8001 &

# الانتظار قليلاً لبدء Backend
sleep 5

# تشغيل Frontend
cd ../frontend
yarn install
yarn start
```

## 🔧 متغيرات البيئة المطلوبة

### Backend (.env في /backend)
```
MONGO_URL=mongodb+srv://...
DB_NAME=community_app
JWT_SECRET=random-secret-key-here
OPENAI_API_KEY=sk-... (اختياري للـ AI Assistant)
```

### Frontend (.env في /frontend)
```
REACT_APP_BACKEND_URL=https://your-backend-url
```

## 📝 ملاحظات مهمة

1. **MongoDB**: استخدم MongoDB Atlas (مجاني) بدلاً من MongoDB محلي
2. **Ports**: Replit يوفر ports تلقائياً - استخدم المتغيرات البيئية
3. **CORS**: تأكد من إضافة URL الخاص بـ Replit في إعدادات CORS
4. **Files Upload**: قد تحتاج لتغيير مسار حفظ الملفات من `/app/backend/uploads` إلى مسار مناسب في Replit

## 🔍 استكشاف الأخطاء

### Backend لا يعمل:
```bash
# تحقق من Logs
cd backend
python server.py
```

### Frontend لا يتصل بـ Backend:
- تأكد من `REACT_APP_BACKEND_URL` صحيح
- تحقق من إعدادات CORS في Backend

### قاعدة البيانات:
- تحقق من صحة `MONGO_URL` في .env
- تأكد من السماح بالوصول من أي IP في MongoDB Atlas (0.0.0.0/0)

## 📦 الملفات الأساسية

```
/
├── backend/
│   ├── server.py (الخادم الرئيسي)
│   ├── requirements.txt (المكتبات)
│   ├── .env (متغيرات البيئة)
│   └── uploads/ (الملفات المرفوعة)
├── frontend/
│   ├── src/
│   ├── package.json
│   ├── .env
│   └── public/
├── .replit (إعدادات Replit)
└── start.sh (سكريبت التشغيل)
```

## 🎯 الميزات الرئيسية

- ✅ نظام المستخدمين والصلاحيات
- ✅ المنشورات والتعليقات
- ✅ نظام الإعلانات المتقدم
- ✅ AI Assistant مع RAG
- ✅ قاعدة المعرفة
- ✅ رفع الملفات والصور
- ✅ لوحة تحكم الأدمن

## 👤 حسابات الاختبار

```
Admin:
Email: admin@test.com
Password: admin123

Moderator:
Email: moderator@test.com
Password: mod123
```

## 📞 الدعم

إذا واجهت أي مشاكل:
1. تحقق من Logs في Console
2. تأكد من متغيرات البيئة
3. تحقق من اتصال قاعدة البيانات
