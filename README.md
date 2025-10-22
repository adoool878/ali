# منصة المجتمع العربي - Community Platform

منصة تفاعلية عربية متكاملة لإدارة المحتوى والمجتمعات مع نظام إدارة متقدم.

## 🌟 الميزات الرئيسية

### 👥 إدارة المستخدمين
- أربعة مستويات صلاحيات: زائر، عضو، مشرف، أدمن
- نظام موافقة على العضويات الجديدة
- إدارة كاملة للمستخدمين من لوحة التحكم

### 📝 المنشورات والمحتوى
- إنشاء منشورات متعددة الأنواع (عادي، سؤال، إعلان، فرصة عمل)
- دعم الفئات والأقسام
- رفع ملفات وصور متعددة (حتى 15MB)
- نظام التفاعل (إعجاب، تعليقات)
- تثبيت المنشورات (Admin only)

### 🎯 نظام الإعلانات المتقدم
- إنشاء إعلانات بثلاثة مواضع (أعلى، تغذية، جانبي)
- ثلاثة أحجام للبنرات (صغير، متوسط، كبير)
- رفع صور البنرات مباشرة
- استهداف حسب الأقسام
- جدولة التواريخ (بداية ونهاية)
- عرض للزوار/الأعضاء/الجميع
- carousel متحرك للإعلانات المتعددة

### 🤖 مساعد AI ذكي
- محادثات تفاعلية بالعربية
- RAG (Retrieval Augmented Generation)
- يعتمد على قاعدة المعرفة

### 📚 قاعدة المعرفة
- مقالات وأدلة إرشادية
- بحث متقدم
- إدارة من لوحة التحكم

### 🎨 واجهة المستخدم
- دعم كامل للغة العربية RTL
- تصميم responsive للجوال والكمبيوتر
- Shadcn UI + Tailwind CSS
- شريط إعلانات قابل للتخصيص
- روابط التواصل الاجتماعي

### 🔐 الأمان
- JWT Authentication
- تشفير كلمات المرور (bcrypt)
- صلاحيات متعددة المستويات

## 🛠️ التقنيات المستخدمة

### Backend
- **FastAPI** - Python web framework
- **MongoDB** - قاعدة بيانات NoSQL
- **Motor** - MongoDB async driver
- **PyJWT** - JSON Web Tokens
- **OpenAI** - AI Assistant

### Frontend
- **React.js** - مكتبة واجهة المستخدم
- **Tailwind CSS** - تنسيق الواجهة
- **Shadcn UI** - مكونات جاهزة
- **Axios** - HTTP requests
- **Lucide React** - الأيقونات

## 📦 التثبيت والتشغيل

### المتطلبات
- Python 3.11+
- Node.js 18+
- MongoDB (أو MongoDB Atlas)
- Yarn

### خطوات التثبيت

#### 1. Backend
```bash
cd backend
pip install -r requirements.txt

# إنشاء ملف .env
cat > .env << EOF
MONGO_URL=mongodb://localhost:27017
DB_NAME=community_app
JWT_SECRET=your-secret-key
EOF

# تشغيل الخادم
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

#### 2. Frontend
```bash
cd frontend
yarn install

# إنشاء ملف .env
cat > .env << EOF
REACT_APP_BACKEND_URL=http://localhost:8001
EOF

# تشغيل التطبيق
yarn start
```

## 🚀 النشر على Replit

راجع ملف [REPLIT_SETUP.md](./REPLIT_SETUP.md) للتعليمات التفصيلية.

## 👤 حسابات الاختبار

```
Admin:
Email: admin@test.com
Password: admin123

Moderator:
Email: moderator@test.com
Password: mod123
```

## 📖 الوثائق

- [SEO_GUIDE.md](./SEO_GUIDE.md) - دليل تحسين محركات البحث
- [VIDEO_UPLOAD_GUIDE.md](./VIDEO_UPLOAD_GUIDE.md) - دليل رفع الفيديوهات
- [REPLIT_SETUP.md](./REPLIT_SETUP.md) - دليل النشر على Replit

## 📁 هيكل المشروع

```
/
├── backend/
│   ├── server.py          # الخادم الرئيسي
│   ├── requirements.txt   # المكتبات
│   ├── .env              # متغيرات البيئة
│   └── uploads/          # الملفات المرفوعة
├── frontend/
│   ├── src/
│   │   ├── pages/        # صفحات التطبيق
│   │   ├── components/   # المكونات
│   │   └── hooks/        # React hooks
│   ├── package.json
│   └── .env
└── README.md
```

## 🎯 API Endpoints

### Authentication
- `POST /api/auth/register` - تسجيل مستخدم جديد
- `POST /api/auth/login` - تسجيل الدخول
- `GET /api/auth/me` - معلومات المستخدم الحالي

### Posts
- `GET /api/posts` - جلب المنشورات
- `POST /api/posts` - إنشاء منشور
- `GET /api/posts/{id}` - تفاصيل منشور
- `PATCH /api/posts/{id}/pin` - تثبيت منشور (Admin)

### Advertisements
- `GET /api/advertisements` - جلب الإعلانات النشطة
- `POST /api/admin/advertisements` - إنشاء إعلان (Admin)
- `PATCH /api/admin/advertisements/{id}` - تحديث إعلان (Admin)
- `POST /api/admin/advertisements/upload-image` - رفع صورة إعلان (Admin)

### Admin
- `GET /api/admin/users` - جلب المستخدمين
- `PATCH /api/admin/users/{id}/role` - تغيير صلاحية
- `GET /api/admin/pending-users` - المستخدمين المعلقين

## 📝 License

MIT License - استخدم المشروع بحرية!

## 🤝 المساهمة

المشروع مفتوح للتطوير والمساهمات.
