# خريطة المشروع الكاملة - منصة المجتمع العربي

## 🎯 نظرة عامة على المشروع

### الهدف
بناء منصة مجتمع عربي تفاعلي متكامل تدعم:
- إدارة المستخدمين بصلاحيات متعددة
- المنشورات والتعليقات والتفاعل
- نظام إعلانات متقدم
- مساعد AI ذكي مع RAG
- قاعدة معرفة
- لوحة تحكم شاملة للأدمن

### اللغة والتوجيه
- **اللغة:** عربية 100%
- **التوجيه:** RTL (من اليمين لليسار)
- **المحتوى:** جميع النصوص والواجهات بالعربية

---

## 🛠️ التقنيات المطلوبة

### Backend
```
Framework: FastAPI (Python 3.11+)
Database: MongoDB (Motor async driver)
Authentication: JWT (PyJWT)
Password Hashing: bcrypt
AI: OpenAI GPT-4
File Upload: FastAPI UploadFile
CORS: Enabled for frontend
```

### Frontend
```
Framework: React.js 18+
Styling: Tailwind CSS
UI Components: Shadcn UI
Icons: Lucide React
HTTP Client: Axios
Routing: React Router DOM v6
State: useState, useContext
Markdown: ReactMarkdown + remark-gfm
```

### إضافات مهمة
```
- Support RTL direction
- Arabic fonts
- Responsive design (mobile + desktop)
- Toast notifications
- Loading spinners
- Error handling
```

---

## 📊 قاعدة البيانات - MongoDB Collections

### 1. users
```javascript
{
  id: String (UUID),
  full_name: String,
  email: String (unique),
  password: String (hashed with bcrypt),
  role: Enum["visitor", "member", "moderator", "admin"],
  status: Enum["pending", "approved", "rejected"],
  bio: String (optional),
  location: String (optional),
  gender: String (optional),
  avatar: String (optional),
  created_at: DateTime,
  last_login: DateTime (optional)
}
```

### 2. categories
```javascript
{
  id: String (UUID),
  name: String (unique),
  description: String,
  icon: String,
  color: String,
  created_at: DateTime
}
```

### 3. tags
```javascript
{
  id: String (UUID),
  name: String (unique),
  created_at: DateTime
}
```

### 4. posts
```javascript
{
  id: String (UUID),
  title: String,
  content: String,
  author_id: String (references users.id),
  category_id: String (references categories.id),
  post_type: Enum["post", "question", "announcement", "job"],
  status: Enum["draft", "published", "archived"],
  is_pinned: Boolean (default: false),
  views_count: Integer (default: 0),
  likes_count: Integer (default: 0),
  comments_count: Integer (default: 0),
  created_at: DateTime,
  updated_at: DateTime
}
```

### 5. comments
```javascript
{
  id: String (UUID),
  post_id: String (references posts.id),
  author_id: String (references users.id),
  content: String,
  parent_comment_id: String (optional, for replies),
  created_at: DateTime
}
```

### 6. reactions
```javascript
{
  id: String (UUID),
  post_id: String (references posts.id),
  user_id: String (references users.id),
  reaction_type: Enum["like", "love", "helpful"],
  created_at: DateTime
}
```

### 7. attachments
```javascript
{
  id: String (UUID),
  post_id: String (references posts.id),
  file_name: String,
  file_path: String,
  file_type: String,
  file_size: Integer,
  uploaded_at: DateTime
}
```

### 8. knowledge_base
```javascript
{
  id: String (UUID),
  title: String,
  content: String (Markdown),
  category: String,
  tags: Array[String],
  author_id: String (references users.id),
  is_published: Boolean,
  views_count: Integer,
  created_at: DateTime,
  updated_at: DateTime
}
```

### 9. document_chunks
```javascript
{
  id: String (UUID),
  kb_article_id: String (references knowledge_base.id),
  chunk_text: String,
  embedding: Array[Float] (OpenAI embeddings),
  chunk_index: Integer,
  created_at: DateTime
}
```

### 10. ai_conversations
```javascript
{
  id: String (UUID),
  user_id: String (references users.id),
  messages: Array[{
    role: Enum["user", "assistant"],
    content: String,
    timestamp: DateTime
  }],
  created_at: DateTime,
  updated_at: DateTime
}
```

### 11. advertisements
```javascript
{
  id: String (UUID),
  title: String,
  description: String (optional),
  image_url: String,
  link_url: String,
  position: Enum["top", "feed", "sidebar"],
  banner_size: Enum["small", "medium", "large"],
  category_ids: Array[String] (empty = all categories),
  show_for: Enum["all", "visitors", "members"],
  is_active: Boolean,
  is_paid: Boolean,
  priority: Integer (1-10),
  start_date: DateTime (optional),
  end_date: DateTime (optional),
  created_at: DateTime,
  updated_at: DateTime,
  expires_at: DateTime (optional)
}
```

### 12. static_pages
```javascript
{
  id: String (UUID),
  slug: String (unique),
  title: String,
  content: String (Markdown),
  is_active: Boolean,
  created_at: DateTime,
  updated_at: DateTime
}
```

### 13. app_settings
```javascript
{
  id: String (UUID),
  site_name: String,
  site_description: String,
  site_logo: String,
  announcement_enabled: Boolean,
  announcement_text: String,
  announcement_color: String,
  social_links: Object {
    facebook: {url: String, enabled: Boolean},
    twitter: {url: String, enabled: Boolean},
    instagram: {url: String, enabled: Boolean},
    linkedin: {url: String, enabled: Boolean},
    youtube: {url: String, enabled: Boolean},
    tiktok: {url: String, enabled: Boolean},
    snapchat: {url: String, enabled: Boolean},
    whatsapp: {url: String, enabled: Boolean}
  },
  updated_at: DateTime
}
```

---

## 🔌 Backend API Endpoints

### Authentication (`/api/auth`)
```
POST   /register              تسجيل مستخدم جديد
POST   /login                 تسجيل الدخول (returns JWT)
GET    /me                    معلومات المستخدم الحالي (requires auth)
POST   /change-password       تغيير كلمة المرور (requires auth)
```

### Users (`/api/users`)
```
GET    /users                 جلب جميع المستخدمين (requires auth)
GET    /users/{id}            معلومات مستخدم محدد
PATCH  /users/{id}            تحديث معلومات المستخدم (requires auth)
```

### Admin - Users (`/api/admin`)
```
GET    /admin/users           جلب جميع المستخدمين (admin only)
GET    /admin/pending-users   المستخدمين قيد الانتظار (admin/moderator)
PATCH  /admin/users/{id}/approve    موافقة على مستخدم (admin/moderator)
PATCH  /admin/users/{id}/reject     رفض مستخدم (admin/moderator)
PATCH  /admin/users/{id}/role       تغيير صلاحية (admin only)
POST   /admin/users/{id}/reset-password  إعادة تعيين كلمة المرور (admin only)
```

### Categories (`/api/categories`)
```
GET    /categories            جلب جميع الأقسام
POST   /categories            إنشاء قسم جديد (admin only)
PATCH  /categories/{id}       تحديث قسم (admin only)
DELETE /categories/{id}       حذف قسم (admin only)
```

### Posts (`/api/posts`)
```
GET    /posts                 جلب المنشورات (مع فلترة وبحث)
                             Query params: category, post_type, search, sort
POST   /posts                 إنشاء منشور (requires member+)
GET    /posts/{id}            تفاصيل منشور
PATCH  /posts/{id}            تحديث منشور (author or admin)
DELETE /posts/{id}            حذف منشور (author or admin)
PATCH  /posts/{id}/pin        تثبيت/إلغاء تثبيت (admin only)
POST   /posts/{id}/view       زيادة عدد المشاهدات
```

### Comments (`/api/posts/{post_id}/comments`)
```
GET    /posts/{post_id}/comments        جلب تعليقات منشور
POST   /posts/{post_id}/comments        إضافة تعليق (requires member+)
PATCH  /posts/{post_id}/comments/{id}  تحديث تعليق (author or admin)
DELETE /posts/{post_id}/comments/{id}  حذف تعليق (author or admin)
```

### Reactions (`/api/posts/{post_id}/reactions`)
```
POST   /posts/{post_id}/reactions       إضافة تفاعل (requires member+)
DELETE /posts/{post_id}/reactions       إزالة تفاعل (requires member+)
GET    /posts/{post_id}/reactions/me    التفاعل الحالي للمستخدم
```

### Attachments (`/api/attachments`)
```
POST   /attachments/upload              رفع ملف (requires member+)
                                        Max size: 15MB
                                        Supports: images, videos, documents
GET    /attachments/{id}/download       تحميل ملف
DELETE /attachments/{id}                حذف ملف (author or admin)
```

### Knowledge Base (`/api/knowledge`)
```
GET    /knowledge             جلب المقالات (published only)
POST   /knowledge             إنشاء مقال (admin only)
GET    /knowledge/{id}        تفاصيل مقال
PATCH  /knowledge/{id}        تحديث مقال (admin only)
DELETE /knowledge/{id}        حذف مقال (admin only)
POST   /knowledge/search      بحث في المقالات
```

### AI Assistant (`/api/ai`)
```
POST   /ai/ask                سؤال للمساعد الذكي (requires member+)
                             Request: {question: String, conversation_id: String (optional)}
                             Response: {answer: String, conversation_id: String}
GET    /ai/conversations      محادثات المستخدم (requires auth)
DELETE /ai/conversations/{id} حذف محادثة (requires auth)
```

### Advertisements (`/api/advertisements`)
```
GET    /advertisements        جلب الإعلانات النشطة
                             Query params: position, category_id, user_type
GET    /admin/advertisements  جلب جميع الإعلانات (admin only)
POST   /admin/advertisements  إنشاء إعلان (admin only)
PATCH  /admin/advertisements/{id}        تحديث إعلان (admin only)
PATCH  /admin/advertisements/{id}/toggle تفعيل/تعطيل (admin only)
DELETE /admin/advertisements/{id}        حذف إعلان (admin only)
POST   /admin/advertisements/upload-image رفع صورة بنر (admin only)
```

### Static Pages (`/api/pages`)
```
GET    /pages                 جلب الصفحات النشطة
POST   /pages                 إنشاء صفحة (admin only)
GET    /pages/{slug}          تفاصيل صفحة
PATCH  /pages/{slug}          تحديث صفحة (admin only)
DELETE /pages/{slug}          حذف صفحة (admin only)
```

### Settings (`/api/settings`)
```
GET    /settings              جلب إعدادات الموقع
PATCH  /settings              تحديث الإعدادات (admin only)
```

### File Serving
```
GET    /api/uploads/{filename}  خدمة الملفات المرفوعة
```

---

## 🎨 Frontend - بنية الصفحات والمكونات

### الصفحات الرئيسية (Pages)

#### 1. Landing Page (`/`)
```
الغرض: الصفحة الرئيسية للزوار غير المسجلين
المحتوى:
  - Header مع Logo واسم الموقع
  - Hero section مع عنوان جذاب ووصف
  - Features section (3-4 ميزات رئيسية)
  - Statistics (عدد الأعضاء، المنشورات، إلخ)
  - Call to Action للتسجيل
  - Footer مع روابط مهمة وشبكات التواصل
التصميم: gradient backgrounds, modern cards, icons
```

#### 2. Auth Page (`/auth`)
```
الغرض: صفحة تسجيل الدخول والتسجيل
المحتوى:
  - Tabs للتبديل بين تسجيل دخول وتسجيل جديد
  - Login form: email, password
  - Register form: full_name, email, password, confirm_password
  - رسالة توضح أن التسجيل يحتاج موافقة أدمن
التصميم: centered card, form validation, loading states
```

#### 3. Home Feed (`/home`)
```
الغرض: التغذية الرئيسية للمنشورات
المحتوى:
  - Announcement Bar (إذا كان مفعل)
  - Top Advertisement Carousel
  - Sidebar: 
    * Quick Post (عنوان، محتوى، نوع المنشور، قسم، ملفات)
    * Filters (الأقسام، نوع المنشور، البحث)
  - Main Feed:
    * Feed Advertisement Carousel (في البداية)
    * Posts list (cards)
    * كل post يحتوي:
      - Author info (name, avatar, date)
      - Badge للنوع (سؤال، إعلان، إلخ)
      - Badge للقسم
      - Title + Content (truncated)
      - Attachments preview
      - Stats (views, likes, comments)
      - Actions (like, comment, view details)
      - Pin badge (للمنشورات المثبتة)
التصميم: responsive grid, cards with hover effects
```

#### 4. Post Detail (`/posts/{id}`)
```
الغرض: عرض تفاصيل منشور كاملة
المحتوى:
  - Back button
  - Full post content
  - Attachments (images, videos)
  - Reactions section
  - Admin actions (pin/unpin, delete) if admin
  - Comments section:
    * Add comment form
    * Comments list (with replies support)
    * Edit/delete for own comments
التصميم: wide content area, image gallery, nested comments
```

#### 5. Create Post (`/posts/create`)
```
الغرض: إنشاء منشور جديد
المحتوى:
  - Form:
    * العنوان (required)
    * المحتوى (required, textarea)
    * نوع المنشور (select)
    * القسم (select - conditional based on post type)
    * رفع ملفات (multiple)
  - Preview section
  - Submit button
التصميم: clean form, file upload with preview, validation
```

#### 6. Profile (`/profile`)
```
الغرض: عرض وتعديل معلومات المستخدم
المحتوى:
  - Tabs:
    * معلوماتي: full_name, email, bio, location, gender
    * منشوراتي: قائمة منشورات المستخدم
    * تغيير كلمة المرور: old, new, confirm
  - Avatar upload
  - Statistics (posts count, comments count)
التصميم: tabbed interface, profile card, forms
```

#### 7. Knowledge Base (`/knowledge`)
```
الغرض: عرض قاعدة المعرفة
المحتوى:
  - Search bar
  - Categories filter
  - Articles grid:
    * Article card (title, excerpt, category, views)
    * Click to view full article
  - Article detail view:
    * Full markdown content
    * Related articles
التصميم: search prominent, article cards, markdown rendering
```

#### 8. AI Assistant (`/ai-assistant`)
```
الغرض: محادثة مع المساعد الذكي
المحتوى:
  - Chat interface:
    * Messages list (user and assistant)
    * Input field
    * Send button
  - Conversations sidebar:
    * Previous conversations list
    * New conversation button
  - Welcome message
التصميم: chat bubbles, loading indicator, scrollable messages
```

#### 9. Admin Dashboard (`/admin`)
```
الغرض: لوحة تحكم شاملة للأدمن
المحتوى:
  - Tabs:
    
    1. المستخدمون:
       - Table: name, email, role, status, actions
       - Filter by role, status
       - Actions: approve, reject, change role, reset password
       - Auto-refresh every 15s
       
    2. المنشورات:
       - Table: title, author, category, type, date, actions
       - Pin/unpin, delete
       - Auto-refresh every 15s
       
    3. الإعلانات:
       - Table: image, title, position, size, status, actions
       - Create dialog:
         * Title, description
         * Upload image OR image URL (with preview)
         * Link URL
         * Position (top/feed/sidebar)
         * Banner size (small/medium/large) with guidelines:
           - Large: 1200x300px
           - Medium: 728x200px
           - Small: 320x100px
         * Target categories (checkboxes)
         * Show for (all/visitors/members)
         * Schedule (datetime-local for start/end) with nice display
         * Priority (1-10)
         * Is paid checkbox
       - Edit, toggle active, delete
       
    4. قاعدة المعرفة:
       - Table: title, category, published, views, actions
       - Create/edit dialog:
         * Title, content (textarea for markdown)
         * Category, tags
         * Publish toggle
       - Delete
       
    5. الصفحات الثابتة:
       - Table: title, slug, active, actions
       - Create/edit dialog:
         * Title, slug, content (markdown)
         * Active toggle
       - Delete
       
    6. الإعدادات:
       - Site info: name, description, logo
       - Announcement bar: enabled, text, color (with color picker)
       - Social media links:
         * Each platform: URL, enabled toggle
         * Platforms: Facebook, Twitter, Instagram, LinkedIn, 
                      YouTube, TikTok, Snapchat, WhatsApp
       - Save button
       
التصميم: tabbed interface, data tables, dialogs, forms with validation
```

#### 10. Pending Approval (`/pending-approval`)
```
الغرض: صفحة للمستخدمين قيد الانتظار
المحتوى:
  - رسالة توضح أن الحساب قيد المراجعة
  - معلومات الاتصال للدعم
  - زر logout
التصميم: centered message, friendly tone
```

#### 11. Static Page Viewer (`/pages/{slug}`)
```
الغرض: عرض الصفحات الثابتة
المحتوى:
  - Page title
  - Markdown content rendered
  - Back button
التصميم: clean typography, wide content area
```

---

### المكونات الرئيسية (Components)

#### 1. AnnouncementBar
```
الغرض: شريط إعلانات في أعلى الصفحة
Props: none (يجلب من API)
الوظيفة:
  - يجلب app_settings من API
  - يعرض فقط إذا announcement_enabled = true
  - يعرض announcement_text مع announcement_color كخلفية
  - يمكن إغلاقه (باستخدام localStorage)
التصميم: fixed top bar, dismissible
```

#### 2. Advertisement
```
الغرض: عرض إعلان واحد
Props: {ad: Object, size: String}
الوظيفة:
  - يعرض الصورة (من image_url)
  - clickable يفتح link_url
  - يتكيف مع size (small/medium/large)
  - responsive للجوال والكمبيوتر
التصميم: card with image, link, responsive sizing
```

#### 3. AdvertisementCarousel
```
الغرض: عرض عدة إعلانات بشكل دوار
Props: {ads: Array, size: String, autoPlay: Boolean, interval: Number}
الوظيفة:
  - carousel متحرك
  - auto-play كل interval milliseconds
  - أزرار تنقل (سابق/تالي) عند hover
  - مؤشرات نقاط (dots)
  - عداد (1/3)
  - إذا إعلان واحد، يعرضه مباشرة بدون carousel
التصميم: smooth transitions, navigation controls
```

#### 4. Footer
```
الغرض: footer الموقع
Props: none
الوظيفة:
  - يجلب social_links من app_settings
  - يعرض الروابط المفعلة فقط
  - روابط للصفحات الثابتة
  - معلومات حقوق النشر
التصميم: multi-column layout, icons for social media
```

#### 5. Header/Navbar
```
الغرض: navigation bar
Props: {user: Object}
الوظيفة:
  - Logo + Site name
  - Links: الصفحة الرئيسية، قاعدة المعرفة، AI Assistant
  - User menu:
    * Profile
    * Admin Dashboard (if admin)
    * Logout
  - Mobile menu (hamburger)
التصميم: sticky header, dropdown menus, mobile responsive
```

#### 6. PostCard
```
الغرض: عرض منشور في القائمة
Props: {post: Object, showActions: Boolean}
الوظيفة:
  - عرض author info
  - badges (type, category, pinned)
  - title + truncated content
  - attachments preview (first image)
  - stats (views, likes, comments)
  - actions (like, view)
التصميم: card with hover effect, icons, badges
```

#### 7. CommentItem
```
الغرض: عرض تعليق واحد
Props: {comment: Object, onReply: Function, onEdit: Function, onDelete: Function}
الوظيفة:
  - author info
  - comment content
  - timestamp
  - actions (reply, edit, delete) if authorized
  - support for nested replies
التصميم: indented for replies, action buttons
```

#### 8. FileUpload
```
الغرض: رفع ملفات
Props: {multiple: Boolean, accept: String, onUpload: Function}
الوظيفة:
  - drag & drop area
  - file input
  - preview للملفات المختارة
  - upload progress
  - support للصور والفيديوهات
التصميم: dashed border, drag indicator, thumbnails
```

#### 9. LoadingSpinner
```
الغرض: مؤشر تحميل
Props: {size: String}
الوظيفة:
  - spinner animation
  - مركز في الصفحة أو inline
التصميم: CSS animation, customizable size
```

#### 10. Toast Notifications
```
الغرض: إشعارات منبثقة
Props: none (يُستخدم عبر hook)
الوظيفة:
  - success, error, info toasts
  - auto dismiss بعد 3-5 ثواني
  - stacked notifications
التصميم: top-right corner, colored backgrounds
```

---

## 🎨 التصميم والـ UI/UX

### نظام الألوان
```css
Primary: #6b8afc (أزرق)
Secondary: #10b981 (أخضر)
Accent: #f59e0b (برتقالي)
Error: #ef4444 (أحمر)
Success: #22c55e (أخضر فاتح)
Gray scale: من #f9fafb إلى #111827
```

### Typography
```css
Font Family: 
  - 'Cairo', 'Tajawal', or 'IBM Plex Sans Arabic'
  - Fallback: system-ui, sans-serif

Font Sizes:
  - xs: 0.75rem
  - sm: 0.875rem
  - base: 1rem
  - lg: 1.125rem
  - xl: 1.25rem
  - 2xl: 1.5rem
  - 3xl: 1.875rem
  - 4xl: 2.25rem
```

### Spacing
```
استخدم Tailwind spacing scale:
  - p-2, p-4, p-6, p-8 للـ padding
  - m-2, m-4, m-6, m-8 للـ margin
  - gap-2, gap-4, gap-6 للـ flex/grid gaps
```

### Components من Shadcn UI
```
استخدم هذه المكونات:
  - Button
  - Card (CardHeader, CardTitle, CardDescription, CardContent, CardFooter)
  - Dialog (DialogTrigger, DialogContent, DialogHeader, DialogTitle, DialogFooter)
  - Input
  - Textarea
  - Select (SelectTrigger, SelectValue, SelectContent, SelectItem)
  - Tabs (TabsList, TabsTrigger, TabsContent)
  - Avatar
  - Badge
  - Label
  - Switch
  - Checkbox
  - Alert
```

### Icons من Lucide React
```
استخدم icons مناسبة لكل action:
  - Users, User, UserPlus
  - Home, FileText, MessageSquare
  - Settings, Edit, Trash2, Plus, Minus
  - Heart, ThumbsUp, Eye, Send
  - Search, Filter, SortAsc, SortDesc
  - Menu, X, ChevronLeft, ChevronRight
  - LogOut, Bell, Calendar
  - Upload, Download, File, Image
  - Check, X, AlertCircle, Info
```

### Responsive Breakpoints
```
Mobile: < 640px
Tablet: 640px - 1024px
Desktop: > 1024px

استخدم Tailwind responsive classes:
  - sm:, md:, lg:, xl:
```

### RTL Support
```html
<html dir="rtl" lang="ar">
  
في CSS/Tailwind:
  - استخدم mr/ml بدلاً من margin-right/left
  - Tailwind يدعم RTL تلقائياً
  - تأكد من أن النصوص والـ alignment صحيح
```

---

## 🔒 الأمان والصلاحيات

### صلاحيات المستخدمين (Roles)

#### 1. Visitor (زائر)
```
- تسجيل حساب جديد
- تصفح المنشورات (قراءة فقط)
- لا يمكن التفاعل أو التعليق
```

#### 2. Member (عضو)
```
- جميع صلاحيات Visitor
- إنشاء منشورات
- التعليق على المنشورات
- التفاعل (like)
- رفع ملفات
- استخدام AI Assistant
- تعديل وحذف منشوراته وتعليقاته فقط
```

#### 3. Moderator (مشرف)
```
- جميع صلاحيات Member
- الموافقة/رفض المستخدمين الجدد
- حذف أي منشور أو تعليق
- تعديل أي منشور
```

#### 4. Admin (أدمن)
```
- جميع الصلاحيات
- الوصول للوحة التحكم
- إدارة المستخدمين (تغيير الصلاحيات، حذف)
- إدارة الأقسام
- إدارة قاعدة المعرفة
- إدارة الإعلانات
- إدارة الصفحات الثابتة
- إدارة إعدادات الموقع
- تثبيت/إلغاء تثبيت المنشورات
- إعادة تعيين كلمات المرور
```

### JWT Authentication
```
- Token يُرسل في Authorization header: Bearer {token}
- Token expiry: 24 hours
- يتم التحقق من الـ token في كل request محمي
- يتم فك تشفير الـ token للحصول على user_id و role
```

### Password Security
```
- تشفير باستخدام bcrypt
- Minimum length: 8 characters
- يجب أن تحتوي على أحرف وأرقام
```

### File Upload Security
```
- Max file size: 15MB
- Allowed types: images (jpg, png, gif, webp), videos (mp4, webm), documents (pdf)
- يتم حفظ الملفات في /uploads مع أسماء UUID
- التحقق من file type على Backend
```

---

## 📝 حسابات افتراضية (Seed Data)

### Users
```python
users = [
    {
        "email": "admin@test.com",
        "password": "admin123",  # hashed
        "full_name": "المدير العام",
        "role": "admin",
        "status": "approved"
    },
    {
        "email": "moderator@test.com",
        "password": "mod123",  # hashed
        "full_name": "المشرف",
        "role": "moderator",
        "status": "approved"
    },
    {
        "email": "user@test.com",
        "password": "user123",  # hashed
        "full_name": "عضو عادي",
        "role": "member",
        "status": "approved"
    }
]
```

### Categories
```python
categories = [
    {
        "name": "عام",
        "description": "مواضيع عامة ومتنوعة",
        "icon": "MessageSquare",
        "color": "blue"
    },
    {
        "name": "تقنية",
        "description": "كل ما يتعلق بالتكنولوجيا والبرمجة",
        "icon": "Code",
        "color": "purple"
    },
    {
        "name": "تجارة إلكترونية",
        "description": "التجارة الإلكترونية والتسويق الرقمي",
        "icon": "ShoppingCart",
        "color": "green"
    },
    {
        "name": "وظائف",
        "description": "فرص العمل والتوظيف",
        "icon": "Briefcase",
        "color": "orange"
    },
    {
        "name": "تعليم",
        "description": "الدورات التعليمية والموارد",
        "icon": "BookOpen",
        "color": "indigo"
    }
]
```

### Sample Posts
```python
# 5-10 منشورات عينة بأنواع وأقسام مختلفة
# مع محتوى عربي واقعي
```

### Default Advertisements
```python
ads = [
    {
        "title": "📚 دورة التجارة الإلكترونية الشاملة",
        "description": "تعلم التجارة الإلكترونية من الصفر",
        "image_url": "https://images.unsplash.com/photo-1556742502-ec7c0e9f34b1?w=1200&h=300",
        "link_url": "#",
        "position": "top",
        "banner_size": "large",
        "category_ids": [],
        "show_for": "all",
        "priority": 10
    }
]
```

### App Settings
```python
settings = {
    "site_name": "منصة المجتمع",
    "site_description": "منصة عربية تفاعلية للمجتمعات",
    "announcement_enabled": True,
    "announcement_text": "🎉 مرحباً بكم في منصة المجتمع العربي!",
    "announcement_color": "#6b8afc",
    "social_links": {
        "facebook": {"url": "https://facebook.com", "enabled": True},
        "twitter": {"url": "https://twitter.com", "enabled": True},
        # ... الخ
    }
}
```

---

## 🚀 ميزات متقدمة

### 1. نظام الإعلانات المتقدم
```
- رفع صورة البنر (upload endpoint)
- مقاسات موضحة (large: 1200x300, medium: 728x200, small: 320x100)
- carousel متحرك للإعلانات المتعددة (auto-play, navigation)
- استهداف حسب الأقسام (category_ids)
- استهداف حسب نوع المستخدم (visitors/members/all)
- جدولة بتواريخ (start_date, end_date) مع عرض جميل بالعربية
- أولويات (priority 1-10)
- ثلاثة مواضع (top, feed, sidebar)
```

### 2. AI Assistant مع RAG
```
الوظيفة:
  - يستخدم OpenAI GPT-4
  - يجلب المعلومات من knowledge base
  - يقوم بـ embedding للأسئلة والمقالات
  - يبحث في document_chunks بالـ cosine similarity
  - يعيد أفضل 3-5 chunks
  - يرسلها مع السؤال للـ GPT-4 كـ context
  - يحفظ المحادثات

Steps:
  1. User يرسل سؤال
  2. Backend يعمل embedding للسؤال (OpenAI embeddings)
  3. يبحث في document_chunks عن أقرب matches
  4. يجمع الـ chunks
  5. يرسل prompt لـ GPT-4:
     """
     أنت مساعد ذكي للمجتمع. استخدم المعلومات التالية للإجابة:
     
     {context from chunks}
     
     السؤال: {user_question}
     
     الرد:
     """
  6. يعيد الرد للمستخدم
```

### 3. Quick Post
```
في Sidebar في HomeFeed:
  - نموذج سريع لإنشاء منشور
  - حقول: عنوان، محتوى، نوع، قسم
  - رفع ملفات (multiple) - دعم الجوال
  - زر "نشر سريع"
  - بعد النشر: تحديث القائمة فوراً (optimistic update)
```

### 4. Auto-refresh
```
في Admin Dashboard:
  - Users list و Posts list يتحدثان تلقائياً كل 15 ثانية
  - باستخدام setInterval في useEffect
```

### 5. Post Pinning
```
- أدمن يقدر يثبت منشورات مهمة
- المنشورات المثبتة تظهر في الأعلى دائماً
- badge خاص للمنشورات المثبتة
```

### 6. Responsive Images Gallery
```
في PostDetail:
  - إذا كان هناك عدة صور، يتم عرضها في grid
  - clickable لفتح lightbox/modal
  - navigation بين الصور
```

---

## 📂 بنية الملفات المطلوبة

```
project/
│
├── backend/
│   ├── server.py                 # Main FastAPI application
│   ├── requirements.txt          # Python dependencies
│   ├── .env                      # Environment variables
│   ├── uploads/                  # Uploaded files directory
│   │   └── .gitkeep
│   └── README.md
│
├── frontend/
│   ├── public/
│   │   ├── index.html
│   │   ├── favicon.ico
│   │   └── robots.txt
│   ├── src/
│   │   ├── App.js               # Main app component
│   │   ├── App.css
│   │   ├── index.js
│   │   ├── index.css
│   │   ├── components/
│   │   │   ├── ui/              # Shadcn UI components
│   │   │   ├── AnnouncementBar.js
│   │   │   ├── Footer.js
│   │   │   ├── Header.js
│   │   │   ├── Advertisement.js
│   │   │   ├── AdvertisementCarousel.js
│   │   │   ├── PostCard.js
│   │   │   ├── CommentItem.js
│   │   │   ├── FileUpload.js
│   │   │   └── LoadingSpinner.js
│   │   ├── pages/
│   │   │   ├── Landing.js
│   │   │   ├── Auth.js
│   │   │   ├── HomeFeed.js
│   │   │   ├── PostDetail.js
│   │   │   ├── CreatePost.js
│   │   │   ├── Profile.js
│   │   │   ├── KnowledgeBase.js
│   │   │   ├── AIAssistant.js
│   │   │   ├── AdminDashboard.js
│   │   │   ├── PendingApproval.js
│   │   │   └── StaticPage.js
│   │   ├── hooks/
│   │   │   ├── use-toast.js
│   │   │   └── useAuth.js
│   │   ├── contexts/
│   │   │   └── AuthContext.js
│   │   └── utils/
│   │       ├── axios.js          # Axios instance with interceptors
│   │       └── constants.js      # Constants (API URLs, etc.)
│   ├── package.json
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   ├── .env
│   └── README.md
│
├── .gitignore
├── README.md                     # Main project readme
├── REPLIT_SETUP.md              # Replit setup guide
└── PROJECT_BLUEPRINT.md         # This file
```

---

## 🔧 متغيرات البيئة

### Backend `.env`
```env
# Database
MONGO_URL=mongodb://localhost:27017
DB_NAME=community_app

# Security
JWT_SECRET=your-super-secret-jwt-key-change-in-production

# OpenAI (for AI Assistant)
OPENAI_API_KEY=sk-your-openai-api-key

# Server
HOST=0.0.0.0
PORT=8001
```

### Frontend `.env`
```env
REACT_APP_BACKEND_URL=http://localhost:8001
```

---

## 📋 قائمة التحقق للتطوير

### Backend
- [ ] إعداد FastAPI project
- [ ] إنشاء جميع Pydantic models
- [ ] إعداد MongoDB connection
- [ ] تنفيذ Authentication (JWT)
- [ ] تنفيذ جميع API endpoints
- [ ] إعداد CORS
- [ ] إعداد file upload
- [ ] إضافة seed data
- [ ] تنفيذ AI Assistant مع RAG
- [ ] معالجة الأخطاء (try/except)

### Frontend
- [ ] إعداد React project
- [ ] تثبيت Tailwind + Shadcn UI
- [ ] إعداد RTL
- [ ] إنشاء AuthContext
- [ ] إنشاء axios instance
- [ ] إنشاء جميع الصفحات
- [ ] إنشاء جميع المكونات
- [ ] تنفيذ routing
- [ ] تنفيذ forms مع validation
- [ ] تنفيذ file upload
- [ ] إضافة toast notifications
- [ ] responsive design
- [ ] loading states
- [ ] error handling

### Testing
- [ ] اختبار تسجيل الدخول/التسجيل
- [ ] اختبار الصلاحيات
- [ ] اختبار CRUD للمنشورات
- [ ] اختبار التعليقات والتفاعلات
- [ ] اختبار رفع الملفات
- [ ] اختبار نظام الإعلانات
- [ ] اختبار AI Assistant
- [ ] اختبار Admin Dashboard
- [ ] اختبار responsive design

---

## 💡 نصائح للتطوير

### Backend Best Practices
```python
1. استخدم async/await لجميع database operations
2. استخدم Pydantic models للـ validation
3. أضف response_model لكل endpoint
4. معالجة الأخطاء بشكل صحيح:
   try:
       # code
   except Exception as e:
       raise HTTPException(status_code=500, detail=str(e))
5. استخدم dependencies للـ authentication
6. احفظ التواريخ كـ ISO strings في MongoDB
```

### Frontend Best Practices
```javascript
1. استخدم useState و useEffect بشكل صحيح
2. استخدم useCallback للـ functions في dependencies
3. أضف loading states لكل API call
4. معالجة الأخطاء مع try/catch
5. استخدم axios interceptors للـ token
6. استخدم React Router للـ navigation
7. استخدم Context API للـ global state (Auth)
8. أضف key prop لكل item في lists
```

### UI/UX Best Practices
```
1. استخدم icons مناسبة من Lucide
2. أضف hover effects للـ interactive elements
3. استخدم animations سلسة (transitions)
4. تأكد من contrast جيد للـ text
5. استخدم spacing متناسق
6. اجعل الـ buttons واضحة وكبيرة بما يكفي
7. أضف loading indicators
8. استخدم toast notifications للـ feedback
9. تأكد من responsive design
10. اختبر على أحجام شاشات مختلفة
```

---

## 🎓 مثال كود

### Backend: Create Post Endpoint
```python
@api_router.post("/posts", dependencies=[Depends(require_member)])
async def create_post(
    title: str = Form(...),
    content: str = Form(...),
    category_id: str = Form(...),
    post_type: str = Form(...),
    files: List[UploadFile] = File(default=[]),
    current_user: dict = Depends(get_current_user)
):
    # Validate post_type
    if post_type not in ["post", "question", "announcement", "job"]:
        raise HTTPException(400, "نوع المنشور غير صحيح")
    
    # Create post
    post_id = str(uuid.uuid4())
    post_dict = {
        "id": post_id,
        "title": title,
        "content": content,
        "author_id": current_user["id"],
        "category_id": category_id,
        "post_type": post_type,
        "status": "published",
        "is_pinned": False,
        "views_count": 0,
        "likes_count": 0,
        "comments_count": 0,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.posts.insert_one(post_dict)
    
    # Handle file uploads
    for file in files:
        # Save file
        file_path = f"uploads/{uuid.uuid4()}_{file.filename}"
        with open(file_path, "wb") as f:
            f.write(await file.read())
        
        # Create attachment record
        attachment = {
            "id": str(uuid.uuid4()),
            "post_id": post_id,
            "file_name": file.filename,
            "file_path": file_path,
            "file_type": file.content_type,
            "file_size": file.size,
            "uploaded_at": datetime.now(timezone.utc).isoformat()
        }
        await db.attachments.insert_one(attachment)
    
    return {"message": "تم إنشاء المنشور بنجاح", "post_id": post_id}
```

### Frontend: HomeFeed Component
```javascript
import React, { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import axios from '../utils/axios';
import PostCard from '../components/PostCard';
import AdvertisementCarousel from '../components/AdvertisementCarousel';

const HomeFeed = () => {
  const { user } = useAuth();
  const [posts, setPosts] = useState([]);
  const [advertisements, setAdvertisements] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchPosts();
    fetchAdvertisements();
  }, []);

  const fetchPosts = async () => {
    try {
      const { data } = await axios.get('/posts');
      setPosts(data);
    } catch (error) {
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const fetchAdvertisements = async () => {
    try {
      const { data } = await axios.get('/advertisements', {
        params: { user_type: user ? 'member' : 'visitor' }
      });
      setAdvertisements(data);
    } catch (error) {
      console.error(error);
    }
  };

  if (loading) return <div>جاري التحميل...</div>;

  return (
    <div className="container mx-auto px-4">
      {/* Top Advertisement */}
      {advertisements.filter(ad => ad.position === 'top').length > 0 && (
        <AdvertisementCarousel 
          ads={advertisements.filter(ad => ad.position === 'top')}
          size="large"
          autoPlay={true}
          interval={5000}
        />
      )}

      {/* Posts */}
      <div className="grid grid-cols-1 gap-4 mt-6">
        {posts.map(post => (
          <PostCard key={post.id} post={post} />
        ))}
      </div>
    </div>
  );
};

export default HomeFeed;
```

---

## ✅ الخلاصة

هذه الوثيقة تحتوي على **كل التفاصيل** اللازمة لبناء المشروع من الصفر. استخدمها مع AI في Replit واطلب منه:

**مثال على الـ prompt:**
```
أريدك أن تبني منصة مجتمع عربي كامل بناءً على المواصفات في PROJECT_BLUEPRINT.md.

ابدأ بـ:
1. إعداد Backend FastAPI مع MongoDB
2. إنشاء جميع Models المطلوبة
3. تنفيذ Authentication مع JWT
4. إنشاء جميع API endpoints
5. ثم Frontend React مع Tailwind و Shadcn UI
6. جميع الصفحات والمكونات المذكورة
7. RTL support كامل
8. responsive design

اتبع المواصفات بدقة في PROJECT_BLUEPRINT.md
```

**جميع التفاصيل موجودة! حظاً موفقاً في البناء! 🚀**
