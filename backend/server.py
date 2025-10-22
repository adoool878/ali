from fastapi import FastAPI, APIRouter, Depends, HTTPException, status, UploadFile, File, Form, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional, Literal
import uuid
from datetime import datetime, timezone, timedelta
from passlib.context import CryptContext
import jwt
from emergentintegrations.llm.chat import LlmChat, UserMessage
import markdown
import base64
from PyPDF2 import PdfReader
import io
import asyncio

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

app = FastAPI(title="Arabic Community Platform")
api_router = APIRouter(prefix="/api")

security = HTTPBearer()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

JWT_SECRET = os.getenv("JWT_SECRET_KEY")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "43200"))
EMERGENT_KEY = os.getenv("EMERGENT_LLM_KEY")

# ========== Models ==========

class AppSettings(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: int = Field(default=1)
    auto_approve_new_users: bool = Field(default=False)
    onboarding_message: Optional[str] = Field(default="مرحبًا بك في المجتمع!")
    ai_system_prompt: Optional[str] = Field(default=None)
    announcement_enabled: bool = Field(default=False)
    announcement_text: Optional[str] = Field(default="")
    announcement_color: Optional[str] = Field(default="#6b8afc")
    social_links: Optional[dict] = Field(default_factory=lambda: {
        "facebook": {"url": "", "enabled": False},
        "twitter": {"url": "", "enabled": False},
        "instagram": {"url": "", "enabled": False},
        "linkedin": {"url": "", "enabled": False},
        "youtube": {"url": "", "enabled": False},
        "tiktok": {"url": "", "enabled": False},
        "snapchat": {"url": "", "enabled": False},
        "whatsapp": {"url": "", "enabled": False}
    })

class AppSettingsUpdate(BaseModel):
    auto_approve: Optional[bool] = None
    onboarding_message: Optional[str] = None
    ai_system_prompt: Optional[str] = None
    announcement_enabled: Optional[bool] = None
    announcement_text: Optional[str] = None
    announcement_color: Optional[str] = None
    social_links: Optional[dict] = None

class UserBase(BaseModel):
    email: EmailStr
    name: Optional[str] = None
    role: Literal["member", "moderator", "admin"] = "member"
    approval_status: Literal["pending", "approved", "rejected", "suspended"] = "pending"
    profile_country: Optional[str] = None
    profile_specialty: Optional[str] = None
    gender: Optional[Literal["male", "female"]] = None
    avatar: Optional[str] = None  # base64 image or URL

class User(UserBase):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    password_hash: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    last_login_at: Optional[datetime] = None

class UserSignup(BaseModel):
    email: EmailStr
    name: str
    password: str
    profile_country: str  # إجباري
    profile_specialty: str  # إجباري
    gender: Literal["male", "female"]  # إجباري

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str

class ResetPasswordRequest(BaseModel):
    new_password: str

class AdminCreateUser(BaseModel):
    email: EmailStr
    name: str
    password: str
    role: Literal["member", "moderator", "admin"] = "member"
    approval_status: Literal["pending", "approved", "rejected", "suspended"] = "approved"
    profile_country: str
    profile_specialty: str
    gender: Literal["male", "female"]

class UserResponse(BaseModel):
    id: str
    email: str
    name: Optional[str]
    role: str
    approval_status: str
    profile_country: Optional[str]
    profile_specialty: Optional[str]
    gender: Optional[str]
    avatar: Optional[str]
    created_at: datetime

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class Category(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: Literal["ecommerce", "e_marketing", "ai", "affiliate", "learning", "useful_links"]
    slug: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Tag(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    slug: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Post(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    author_id: str
    title: Optional[str] = None  # اختياري للمنشورات السريعة
    body_markdown: str
    post_type: Literal["post", "question", "discussion"] = "post"  # نوع المنشور
    category_id: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    is_published: bool = True
    published_at: Optional[datetime] = None
    visibility: Literal["public", "members"] = "members"
    views_count: int = Field(default=0)  # عدد المشاهدات
    comments_count: int = Field(default=0)  # عدد التعليقات
    is_pinned: bool = Field(default=False)  # تثبيت المنشور
    pinned_at: Optional[datetime] = None  # تاريخ التثبيت
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class PostCreate(BaseModel):
    title: Optional[str] = None  # اختياري للمنشورات السريعة
    body_markdown: str
    post_type: Literal["post", "question", "discussion"] = "post"  # نوع المنشور
    category_id: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    visibility: Literal["public", "members"] = "members"

class PostResponse(BaseModel):
    id: str
    author_id: str
    author_email: Optional[str] = None
    author_name: Optional[str] = None
    author_avatar: Optional[str] = None
    title: Optional[str] = None  # اختياري للمنشورات السريعة
    body_markdown: str
    post_type: str = "post"  # نوع المنشور
    category_id: Optional[str]
    tags: List[str]
    is_published: bool
    visibility: str
    views_count: int = 0
    comments_count: int = 0
    reactions: Optional[dict] = None  # {"like": 5, "love": 3, ...}
    user_reaction: Optional[str] = None  # تفاعل المستخدم الحالي
    is_pinned: bool = False  # تثبيت المنشور
    pinned_at: Optional[datetime] = None  # تاريخ التثبيت
    attachments: Optional[List[dict]] = []  # المرفقات
    created_at: datetime
    updated_at: datetime

class Comment(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    post_id: str
    author_id: str
    body_markdown: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Reaction(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    post_id: str
    user_id: str
    reaction_type: Literal["like", "love", "fire", "idea", "clap"]  # 👍 ❤️ 🔥 💡 👏
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class CommentCreate(BaseModel):
    body_markdown: str

class CommentResponse(BaseModel):
    id: str
    post_id: str
    author_id: str
    author_email: Optional[str] = None
    body_markdown: str
    created_at: datetime

class Attachment(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    post_id: str
    kind: Literal["image", "pdf", "video", "link"]
    url: Optional[str] = None
    file_data: Optional[str] = None  # base64
    file_size: Optional[int] = None
    mime_type: Optional[str] = None
    title: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AttachmentResponse(BaseModel):
    id: str
    post_id: str
    kind: str
    url: Optional[str]
    title: Optional[str]
    file_size: Optional[int]
    mime_type: Optional[str]
    created_at: datetime

class AIConversation(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    title: str = "محادثة جديدة"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    last_activity_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AIMessage(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    conversation_id: str
    role: Literal["user", "assistant", "system"]
    content: str
    citations: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AIAskRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None

class AIAskResponse(BaseModel):
    conversation_id: str
    answer: str


class Advertisement(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: Optional[str] = None
    image_url: Optional[str] = None
    link_url: Optional[str] = None
    position: Literal["top", "sidebar", "feed"] = "sidebar"  # موقع الإعلان
    banner_size: Literal["small", "medium", "large"] = "medium"  # حجم البنر
    category_ids: List[str] = Field(default_factory=list)  # قائمة الأقسام (فارغة = جميع الأقسام)
    show_for: Literal["all", "visitors", "members"] = "all"  # لمن يظهر الإعلان
    is_active: bool = True
    is_paid: bool = False
    priority: int = 0  # الأولوية (الأعلى يظهر أولاً)
    start_date: Optional[datetime] = None  # تاريخ البداية
    end_date: Optional[datetime] = None  # تاريخ النهاية
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    expires_at: Optional[datetime] = None

class AdvertisementCreate(BaseModel):
    title: str
    description: Optional[str] = None
    image_url: Optional[str] = None
    link_url: Optional[str] = None
    position: Literal["top", "sidebar", "feed"] = "sidebar"
    banner_size: Literal["small", "medium", "large"] = "medium"
    category_ids: List[str] = Field(default_factory=list)
    show_for: Literal["all", "visitors", "members"] = "all"
    is_paid: bool = False
    priority: int = 0
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    expires_at: Optional[datetime] = None

class StaticPage(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    slug: str  # about-us, privacy-policy, terms
    title: str
    content: str  # Markdown content
    is_published: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StaticPageCreate(BaseModel):
    slug: str
    title: str
    content: str
    is_published: bool = True

class StaticPageUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    is_published: Optional[bool] = None
    citations: List[dict]
    message_id: str

class AIFeedback(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    message_id: str
    user_id: str
    rating: Literal["up", "down"]
    notes: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AIFeedbackRequest(BaseModel):
    message_id: str
    rating: Literal["up", "down"]
    notes: Optional[str] = None

class KnowledgeBase(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    content: str
    category_id: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    is_active: bool = True
    priority: int = 10  # Higher priority articles appear first in AI responses
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class KnowledgeBaseCreate(BaseModel):
    title: str
    content: str
    category_id: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    priority: int = 10

class KnowledgeBaseResponse(BaseModel):
    id: str
    title: str
    content: str
    category_id: Optional[str]
    tags: List[str]
    is_active: bool
    priority: int
    created_at: datetime
    updated_at: datetime

class DocumentChunk(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    source_type: Literal["post", "attachment", "knowledge_base"]
    source_id: str
    chunk_index: int
    text: str
    category_id: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    priority: int = 0  # Knowledge base has higher priority
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ModerationFlag(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    target_type: Literal["post", "comment"]
    target_id: str
    reason: str
    flag_status: Literal["open", "reviewed", "actioned"] = "open"
    created_by: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    resolved_at: Optional[datetime] = None

class AuditLog(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    actor_id: str
    action: str
    target_type: Optional[str] = None
    target_id: Optional[str] = None
    meta: dict = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# ========== Auth Helpers ==========

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

def create_token(user_id: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE)
    payload = {"sub": user_id, "exp": expire}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    try:
        token = credentials.credentials
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get("sub")
        user = await db.users.find_one({"id": user_id}, {"_id": 0})
        if not user:
            raise HTTPException(status_code=401, detail="مستخدم غير موجود")
        return user
    except Exception:
        raise HTTPException(status_code=401, detail="رمز غير صالح")

async def require_approved(user: dict = Depends(get_current_user)) -> dict:
    if user["approval_status"] != "approved":
        raise HTTPException(status_code=403, detail="حسابك بحاجة إلى موافقة المشرف")
    return user

async def require_admin(user: dict = Depends(get_current_user)) -> dict:
    if user["role"] not in ["admin", "moderator"]:
        raise HTTPException(status_code=403, detail="صلاحيات غير كافية")
    return user

async def get_current_user_optional(authorization: Optional[str] = Header(None)):
    """دالة مساعدة للحصول على المستخدم الحالي (اختياري)"""
    if not authorization:
        return None
    try:
        token = authorization.replace("Bearer ", "")
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get("sub")
        user = await db.users.find_one({"id": user_id}, {"_id": 0})
        return user
    except:
        return None

# ========== Workflow Helpers ==========

async def auto_approve_workflow(user_id: str):
    settings_doc = await db.app_settings.find_one({"id": 1}, {"_id": 0})
    if not settings_doc:
        settings_doc = {"id": 1, "auto_approve_new_users": False}
        await db.app_settings.insert_one(settings_doc)
    
    if settings_doc.get("auto_approve_new_users", False):
        await db.users.update_one({"id": user_id}, {"$set": {"approval_status": "approved"}})
        await db.audit_logs.insert_one({
            "id": str(uuid.uuid4()),
            "actor_id": "system",
            "action": "auto_approve_user",
            "target_type": "user",
            "target_id": user_id,
            "meta": {},
            "created_at": datetime.now(timezone.utc).isoformat()
        })
        return True
    return False

async def index_post_to_rag(post_id: str):
    post = await db.posts.find_one({"id": post_id}, {"_id": 0})
    if not post or not post.get("is_published"):
        return
    
    text = f"{post.get('title', '')}\n\n{post.get('body_markdown', '')}"
    chunks = [text[i:i+1000] for i in range(0, len(text), 1000)]
    
    for idx, chunk_text in enumerate(chunks):
        chunk_doc = {
            "id": str(uuid.uuid4()),
            "source_type": "post",
            "source_id": post_id,
            "chunk_index": idx,
            "text": chunk_text,
            "category_id": post.get("category_id"),
            "tags": post.get("tags", []),
            "priority": 0,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.document_chunks.insert_one(chunk_doc)

async def index_knowledge_base_to_rag(kb_id: str):
    kb = await db.knowledge_base.find_one({"id": kb_id}, {"_id": 0})
    if not kb or not kb.get("is_active"):
        return
    
    text = f"{kb.get('title', '')}\n\n{kb.get('content', '')}"
    chunks = [text[i:i+1000] for i in range(0, len(text), 1000)]
    
    # Delete old chunks for this knowledge base article
    await db.document_chunks.delete_many({"source_type": "knowledge_base", "source_id": kb_id})
    
    for idx, chunk_text in enumerate(chunks):
        chunk_doc = {
            "id": str(uuid.uuid4()),
            "source_type": "knowledge_base",
            "source_id": kb_id,
            "chunk_index": idx,
            "text": chunk_text,
            "category_id": kb.get("category_id"),
            "tags": kb.get("tags", []),
            "priority": kb.get("priority", 10),
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.document_chunks.insert_one(chunk_doc)

# ========== Routes ==========

@api_router.post("/auth/signup", response_model=UserResponse)
async def signup(data: UserSignup):
    existing = await db.users.find_one({"email": data.email}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="البريد الإلكتروني مستخدم بالفعل")
    
    user = User(
        id=str(uuid.uuid4()),
        email=data.email,
        name=data.name,
        password_hash=hash_password(data.password),
        profile_country=data.profile_country,
        profile_specialty=data.profile_specialty,
        gender=data.gender,
        approval_status="pending"
    )
    
    user_dict = user.model_dump()
    user_dict["created_at"] = user_dict["created_at"].isoformat()
    await db.users.insert_one(user_dict)
    
    auto_approved = await auto_approve_workflow(user.id)
    
    if auto_approved:
        user.approval_status = "approved"
    
    return UserResponse(
        id=user.id,
        email=user.email,
        name=user.name,
        role=user.role,
        approval_status=user.approval_status,
        profile_country=user.profile_country,
        profile_specialty=user.profile_specialty,
        gender=user.gender,
        avatar=user.avatar,
        created_at=user.created_at
    )

@api_router.post("/auth/login", response_model=TokenResponse)
async def login(data: UserLogin):
    user = await db.users.find_one({"email": data.email}, {"_id": 0})
    if not user or not verify_password(data.password, user["password_hash"]):
        raise HTTPException(status_code=400, detail="بريد إلكتروني أو كلمة مرور خاطئة")
    
    if user["approval_status"] == "rejected":
        raise HTTPException(status_code=403, detail="تم رفض حسابك. تواصل مع الدعم")
    
    await db.users.update_one(
        {"id": user["id"]},
        {"$set": {"last_login_at": datetime.now(timezone.utc).isoformat()}}
    )
    
    token = create_token(user["id"])
    
    return TokenResponse(
        access_token=token,
        user=UserResponse(
            id=user["id"],
            email=user["email"],
            name=user.get("name"),
            role=user["role"],
            approval_status=user["approval_status"],
            profile_country=user.get("profile_country"),
            profile_specialty=user.get("profile_specialty"),
            gender=user.get("gender"),
            avatar=user.get("avatar"),
            created_at=datetime.fromisoformat(user["created_at"])
        )
    )

@api_router.get("/auth/me", response_model=UserResponse)
async def get_me(user: dict = Depends(get_current_user)):
    return UserResponse(
        id=user["id"],
        email=user["email"],
        name=user.get("name"),
        role=user["role"],
        approval_status=user["approval_status"],
        profile_country=user.get("profile_country"),
        profile_specialty=user.get("profile_specialty"),
        gender=user.get("gender"),
        avatar=user.get("avatar"),
        created_at=datetime.fromisoformat(user["created_at"])
    )

@api_router.post("/auth/upload-avatar")
async def upload_avatar(file: UploadFile = File(...), user: dict = Depends(get_current_user)):
    # Validate file type
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="يجب أن يكون الملف صورة")
    
    # Validate file size (max 2MB)
    content = await file.read()
    if len(content) > 2 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="حجم الصورة يجب أن يكون أقل من 2MB")
    
    # Convert to base64
    avatar_b64 = base64.b64encode(content).decode("utf-8")
    avatar_data = f"data:{file.content_type};base64,{avatar_b64}"
    
    # Update user
    await db.users.update_one(
        {"id": user["id"]},
        {"$set": {"avatar": avatar_data}}
    )
    
    return {"message": "تم تحديث الصورة الشخصية", "avatar": avatar_data}

@api_router.patch("/auth/profile")
async def update_profile(
    name: Optional[str] = None,
    profile_country: Optional[str] = None,
    profile_specialty: Optional[str] = None,
    gender: Optional[str] = None,
    user: dict = Depends(get_current_user)
):
    update_data = {}
    if name is not None:
        update_data["name"] = name
    if profile_country is not None:
        update_data["profile_country"] = profile_country
    if profile_specialty is not None:
        update_data["profile_specialty"] = profile_specialty
    if gender is not None:
        update_data["gender"] = gender
    
    if update_data:
        await db.users.update_one({"id": user["id"]}, {"$set": update_data})
    
    return {"message": "تم تحديث الملف الشخصي"}

@api_router.get("/settings")
async def get_settings(user: dict = Depends(require_admin)):
    settings = await db.app_settings.find_one({"id": 1}, {"_id": 0})
    if not settings:
        settings = {"id": 1, "auto_approve_new_users": False, "onboarding_message": "مرحبًا بك!", "ai_system_prompt": None}
    return settings

@api_router.patch("/settings")
async def update_settings(data: AppSettingsUpdate, user: dict = Depends(require_admin)):
    update_data = {}
    
    if data.auto_approve is not None:
        update_data["auto_approve_new_users"] = data.auto_approve
    
    if data.onboarding_message is not None:
        update_data["onboarding_message"] = data.onboarding_message
    
    # Handle ai_system_prompt: store empty string as None (use default)
    if data.ai_system_prompt is not None:
        cleaned_prompt = data.ai_system_prompt.strip() if data.ai_system_prompt else None
        update_data["ai_system_prompt"] = cleaned_prompt
    
    # Handle announcement settings
    if data.announcement_enabled is not None:
        update_data["announcement_enabled"] = data.announcement_enabled
    
    if data.announcement_text is not None:
        update_data["announcement_text"] = data.announcement_text
    
    if data.announcement_color is not None:
        update_data["announcement_color"] = data.announcement_color
    
    # Handle social_links
    if data.social_links is not None:
        update_data["social_links"] = data.social_links
    
    if update_data:
        await db.app_settings.update_one({"id": 1}, {"$set": update_data}, upsert=True)
    
    return {"message": "تم تحديث الإعدادات"}

@api_router.get("/users/{user_id}")
async def get_user_by_id(user_id: str):
    user = await db.users.find_one({"id": user_id}, {"_id": 0, "password_hash": 0})
    if not user:
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")
    return user

@api_router.get("/users")
async def list_users(approval_status: Optional[str] = None, user: dict = Depends(require_admin)):
    query = {}
    if approval_status:
        query["approval_status"] = approval_status
    users = await db.users.find(query, {"_id": 0, "password_hash": 0}).to_list(1000)
    return users

@api_router.post("/users/{user_id}/approve")
async def approve_user(user_id: str, admin: dict = Depends(require_admin)):
    await db.users.update_one({"id": user_id}, {"$set": {"approval_status": "approved"}})
    await db.audit_logs.insert_one({
        "id": str(uuid.uuid4()),
        "actor_id": admin["id"],
        "action": "approve_user",
        "target_type": "user",
        "target_id": user_id,
        "meta": {},
        "created_at": datetime.now(timezone.utc).isoformat()
    })
    return {"message": "تمت الموافقة على المستخدم"}

@api_router.post("/users/{user_id}/reject")
async def reject_user(user_id: str, admin: dict = Depends(require_admin)):
    await db.users.update_one({"id": user_id}, {"$set": {"approval_status": "rejected"}})
    await db.audit_logs.insert_one({
        "id": str(uuid.uuid4()),
        "actor_id": admin["id"],
        "action": "reject_user",
        "target_type": "user",
        "target_id": user_id,
        "meta": {},
        "created_at": datetime.now(timezone.utc).isoformat()
    })
    return {"message": "تم رفض المستخدم"}

@api_router.post("/users/{user_id}/suspend")
async def suspend_user(user_id: str, admin: dict = Depends(require_admin)):
    await db.users.update_one({"id": user_id}, {"$set": {"approval_status": "suspended"}})
    await db.audit_logs.insert_one({
        "id": str(uuid.uuid4()),
        "actor_id": admin["id"],
        "action": "suspend_user",
        "target_type": "user",
        "target_id": user_id,
        "meta": {},
        "created_at": datetime.now(timezone.utc).isoformat()
    })
    return {"message": "تم تعليق المستخدم"}

@api_router.post("/users/{user_id}/unsuspend")
async def unsuspend_user(user_id: str, admin: dict = Depends(require_admin)):
    await db.users.update_one({"id": user_id}, {"$set": {"approval_status": "approved"}})
    await db.audit_logs.insert_one({
        "id": str(uuid.uuid4()),
        "actor_id": admin["id"],
        "action": "unsuspend_user",
        "target_type": "user",
        "target_id": user_id,
        "meta": {},
        "created_at": datetime.now(timezone.utc).isoformat()
    })
    return {"message": "تم إلغاء تعليق المستخدم"}

@api_router.post("/users/{user_id}/change-role")
async def change_user_role(user_id: str, role: str, admin: dict = Depends(require_admin)):
    if role not in ["member", "moderator", "admin"]:
        raise HTTPException(status_code=400, detail="دور غير صالح")
    
    # Prevent admin from changing their own role
    if user_id == admin["id"]:
        raise HTTPException(status_code=400, detail="لا يمكنك تغيير دورك الخاص")
    
    await db.users.update_one({"id": user_id}, {"$set": {"role": role}})
    await db.audit_logs.insert_one({
        "id": str(uuid.uuid4()),
        "actor_id": admin["id"],
        "action": "change_user_role",
        "target_type": "user",
        "target_id": user_id,
        "meta": {"new_role": role},
        "created_at": datetime.now(timezone.utc).isoformat()
    })
    return {"message": "تم تحديث الدور"}

# ========== Password Management ==========

@api_router.post("/users/change-password")
async def change_password(data: ChangePasswordRequest, user: dict = Depends(get_current_user)):
    """
    تغيير كلمة المرور للمستخدم الحالي
    """
    # Verify current password
    if not verify_password(data.current_password, user["password_hash"]):
        raise HTTPException(status_code=400, detail="كلمة المرور الحالية غير صحيحة")
    
    # Update password
    new_hash = hash_password(data.new_password)
    await db.users.update_one(
        {"id": user["id"]},
        {"$set": {"password_hash": new_hash}}
    )
    
    # Log the action
    await db.audit_logs.insert_one({
        "id": str(uuid.uuid4()),
        "actor_id": user["id"],
        "action": "change_password",
        "target_type": "user",
        "target_id": user["id"],
        "meta": {},
        "created_at": datetime.now(timezone.utc).isoformat()
    })
    
    return {"message": "تم تغيير كلمة المرور بنجاح"}

@api_router.post("/users/{user_id}/reset-password")
async def admin_reset_password(user_id: str, data: ResetPasswordRequest, admin: dict = Depends(require_admin)):
    """
    إعادة تعيين كلمة المرور من قبل المشرف
    """
    # Check if user exists
    target_user = await db.users.find_one({"id": user_id}, {"_id": 0})
    if not target_user:
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")
    
    # Update password
    new_hash = hash_password(data.new_password)
    await db.users.update_one(
        {"id": user_id},
        {"$set": {"password_hash": new_hash}}
    )
    
    # Log the action
    await db.audit_logs.insert_one({
        "id": str(uuid.uuid4()),
        "actor_id": admin["id"],
        "action": "reset_user_password",
        "target_type": "user",
        "target_id": user_id,
        "meta": {"target_email": target_user["email"]},
        "created_at": datetime.now(timezone.utc).isoformat()
    })
    
    return {"message": "تم إعادة تعيين كلمة المرور بنجاح"}

@api_router.post("/users/create", response_model=UserResponse)
async def admin_create_user(data: AdminCreateUser, admin: dict = Depends(require_admin)):
    """
    إنشاء مستخدم جديد من قبل المشرف
    """
    # Check if email already exists
    existing = await db.users.find_one({"email": data.email}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="البريد الإلكتروني مستخدم بالفعل")
    
    # Create new user
    user = User(
        id=str(uuid.uuid4()),
        email=data.email,
        name=data.name,
        password_hash=hash_password(data.password),
        role=data.role,
        approval_status=data.approval_status,
        profile_country=data.profile_country,
        profile_specialty=data.profile_specialty,
        gender=data.gender
    )
    
    user_dict = user.model_dump()
    user_dict["created_at"] = user_dict["created_at"].isoformat()
    await db.users.insert_one(user_dict)
    
    # Log the action
    await db.audit_logs.insert_one({
        "id": str(uuid.uuid4()),
        "actor_id": admin["id"],
        "action": "create_user",
        "target_type": "user",
        "target_id": user.id,
        "meta": {
            "email": data.email,
            "role": data.role,
            "approval_status": data.approval_status
        },
        "created_at": datetime.now(timezone.utc).isoformat()
    })
    
    return UserResponse(
        id=user.id,
        email=user.email,
        name=user.name,
        role=user.role,
        approval_status=user.approval_status,
        profile_country=user.profile_country,
        profile_specialty=user.profile_specialty,
        gender=user.gender,
        avatar=user.avatar,
        created_at=user.created_at
    )

@api_router.get("/categories")
async def get_categories():
    categories = await db.categories.find({}, {"_id": 0}).to_list(100)
    if not categories:
        default_cats = [
            {"id": str(uuid.uuid4()), "name": "ecommerce", "slug": "ecommerce", "created_at": datetime.now(timezone.utc).isoformat()},
            {"id": str(uuid.uuid4()), "name": "e_marketing", "slug": "e_marketing", "created_at": datetime.now(timezone.utc).isoformat()},
            {"id": str(uuid.uuid4()), "name": "ai", "slug": "ai", "created_at": datetime.now(timezone.utc).isoformat()},
            {"id": str(uuid.uuid4()), "name": "affiliate", "slug": "affiliate", "created_at": datetime.now(timezone.utc).isoformat()},
            {"id": str(uuid.uuid4()), "name": "learning", "slug": "learning", "created_at": datetime.now(timezone.utc).isoformat()},
            {"id": str(uuid.uuid4()), "name": "useful_links", "slug": "useful_links", "created_at": datetime.now(timezone.utc).isoformat()},
        ]
        await db.categories.insert_many(default_cats)
        categories = default_cats
    return categories

@api_router.get("/posts", response_model=List[PostResponse])
async def get_posts(
    category: Optional[str] = None, 
    tag: Optional[str] = None, 
    visibility: Optional[str] = None,
    post_type: Optional[str] = None,  # post, question, discussion
    sort_by: Optional[str] = "newest",  # newest, most_viewed, most_engaged
    current_user: Optional[dict] = Depends(get_current_user_optional)
):
    query = {"is_published": True}
    if category:
        query["category_id"] = category
    if tag:
        query["tags"] = tag
    if visibility:
        query["visibility"] = visibility
    if post_type:
        query["post_type"] = post_type
    
    # تحديد نوع الترتيب
    if sort_by == "most_viewed":
        sort_field = "views_count"
        sort_order = -1
    elif sort_by == "most_engaged":
        sort_field = "comments_count"
        sort_order = -1
    else:  # newest (default)
        sort_field = "created_at"
        sort_order = -1
    
    # جلب المنشورات مع الترتيب: المثبتة أولاً ثم حسب sort_field
    posts = await db.posts.find(query, {"_id": 0}).sort([
        ("is_pinned", -1),  # المثبتة أولاً
        (sort_field, sort_order)  # ثم الترتيب المطلوب
    ]).to_list(100)
    
    for post in posts:
        post["created_at"] = datetime.fromisoformat(post["created_at"])
        post["updated_at"] = datetime.fromisoformat(post["updated_at"])
        if post.get("pinned_at"):
            post["pinned_at"] = datetime.fromisoformat(post["pinned_at"])
        author = await db.users.find_one({"id": post["author_id"]}, {"_id": 0, "email": 1, "name": 1, "avatar": 1})
        if author:
            post["author_email"] = author.get("email")
            post["author_name"] = author.get("name")
            post["author_avatar"] = author.get("avatar")
        
        # تأكد من وجود views_count و comments_count و is_pinned
        post.setdefault("views_count", 0)
        post.setdefault("comments_count", 0)
        post.setdefault("is_pinned", False)
        
        # جلب reactions للمنشور
        reactions = await db.reactions.find({"post_id": post["id"]}, {"_id": 0}).to_list(None)
        reaction_counts = {
            "like": 0,
            "love": 0,
            "fire": 0,
            "idea": 0,
            "clap": 0
        }
        for reaction in reactions:
            reaction_counts[reaction["reaction_type"]] += 1
        post["reactions"] = reaction_counts
        
        # Get user's reaction if authenticated
        if current_user:
            user_reaction = await db.reactions.find_one({
                "post_id": post["id"],
                "user_id": current_user["id"]
            })
            post["user_reaction"] = user_reaction["reaction_type"] if user_reaction else None
        else:
            post["user_reaction"] = None
        
        # جلب المرفقات للمنشور
        attachments = await db.attachments.find({"post_id": post["id"]}, {"_id": 0}).to_list(None)
        post["attachments"] = attachments
    
    return posts

@api_router.get("/posts/{post_id}", response_model=PostResponse)
async def get_post(post_id: str):
    post = await db.posts.find_one({"id": post_id}, {"_id": 0})
    if not post:
        raise HTTPException(status_code=404, detail="المنشور غير موجود")
    
    post["created_at"] = datetime.fromisoformat(post["created_at"])
    post["updated_at"] = datetime.fromisoformat(post["updated_at"])
    author = await db.users.find_one({"id": post["author_id"]}, {"_id": 0, "email": 1, "name": 1, "avatar": 1})
    if author:
        post["author_email"] = author.get("email")
        post["author_name"] = author.get("name")
        post["author_avatar"] = author.get("avatar")
    
    # تأكد من وجود views_count و comments_count
    post.setdefault("views_count", 0)
    post.setdefault("comments_count", 0)
    
    return post

@api_router.post("/posts/{post_id}/view")
async def increment_post_view(post_id: str):
    """زيادة عدد المشاهدات للمنشور"""
    result = await db.posts.update_one(
        {"id": post_id},
        {"$inc": {"views_count": 1}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="المنشور غير موجود")
    return {"message": "تم تسجيل المشاهدة"}

@api_router.post("/posts/{post_id}/react")
async def add_reaction(post_id: str, reaction_type: str, user: dict = Depends(require_approved)):
    """إضافة أو تغيير تفاعل على منشور"""
    # التحقق من نوع التفاعل
    valid_reactions = ["like", "love", "fire", "idea", "clap"]
    if reaction_type not in valid_reactions:
        raise HTTPException(status_code=400, detail="نوع تفاعل غير صحيح")
    
    # التحقق من وجود المنشور
    post = await db.posts.find_one({"id": post_id}, {"_id": 0})
    if not post:
        raise HTTPException(status_code=404, detail="المنشور غير موجود")
    
    # البحث عن تفاعل سابق للمستخدم
    existing_reaction = await db.reactions.find_one({
        "post_id": post_id,
        "user_id": user["id"]
    })
    
    if existing_reaction:
        # تحديث التفاعل
        await db.reactions.update_one(
            {"id": existing_reaction["id"]},
            {"$set": {"reaction_type": reaction_type}}
        )
    else:
        # إضافة تفاعل جديد
        reaction = Reaction(
            post_id=post_id,
            user_id=user["id"],
            reaction_type=reaction_type
        )
        reaction_dict = reaction.model_dump()
        reaction_dict["created_at"] = reaction_dict["created_at"].isoformat()
        await db.reactions.insert_one(reaction_dict)
    
    return {"message": "تم إضافة التفاعل"}

@api_router.delete("/posts/{post_id}/react")
async def remove_reaction(post_id: str, user: dict = Depends(require_approved)):
    """إزالة تفاعل من منشور"""
    result = await db.reactions.delete_one({
        "post_id": post_id,
        "user_id": user["id"]
    })
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="لا يوجد تفاعل لإزالته")
    
    return {"message": "تم إزالة التفاعل"}

@api_router.get("/posts/{post_id}/reactions")
async def get_post_reactions(post_id: str, user: dict = Depends(get_current_user_optional)):
    """الحصول على تفاعلات المنشور"""
    # جمع كل التفاعلات
    reactions = await db.reactions.find({"post_id": post_id}, {"_id": 0}).to_list(None)
    
    # حساب عدد كل نوع
    reaction_counts = {
        "like": 0,
        "love": 0,
        "fire": 0,
        "idea": 0,
        "clap": 0
    }
    
    user_reaction = None
    for reaction in reactions:
        reaction_counts[reaction["reaction_type"]] += 1
        if user and reaction["user_id"] == user["id"]:
            user_reaction = reaction["reaction_type"]
    
    return {
        "reactions": reaction_counts,
        "user_reaction": user_reaction,
        "total": sum(reaction_counts.values())
    }

@api_router.post("/posts", response_model=PostResponse)
async def create_post(data: PostCreate, user: dict = Depends(require_approved)):
    post = Post(
        id=str(uuid.uuid4()),
        author_id=user["id"],
        title=data.title,
        body_markdown=data.body_markdown,
        post_type=data.post_type,
        category_id=data.category_id,
        tags=data.tags,
        visibility=data.visibility,
        published_at=datetime.now(timezone.utc)
    )
    
    post_dict = post.model_dump()
    post_dict["created_at"] = post_dict["created_at"].isoformat()
    post_dict["updated_at"] = post_dict["updated_at"].isoformat()
    if post_dict["published_at"]:
        post_dict["published_at"] = post_dict["published_at"].isoformat()
    
    await db.posts.insert_one(post_dict)
    
    asyncio.create_task(index_post_to_rag(post.id))
    
    author = await db.users.find_one({"id": post.author_id}, {"_id": 0, "email": 1})
    
    return PostResponse(
        id=post.id,
        author_id=post.author_id,
        author_email=author.get("email") if author else None,
        title=post.title,
        body_markdown=post.body_markdown,
        post_type=post.post_type,
        category_id=post.category_id,
        tags=post.tags,
        is_published=post.is_published,
        visibility=post.visibility,
        created_at=post.created_at,
        updated_at=post.updated_at
    )

@api_router.delete("/posts/{post_id}")
async def delete_post(post_id: str, user: dict = Depends(get_current_user)):
    """
    حذف منشور - يمكن للمستخدم حذف منشوراته فقط، والمشرف يمكنه حذف أي منشور
    """
    # التحقق من وجود المنشور
    post = await db.posts.find_one({"id": post_id}, {"_id": 0})
    if not post:
        raise HTTPException(status_code=404, detail="المنشور غير موجود")
    
    # التحقق من الصلاحيات
    is_author = post["author_id"] == user["id"]
    is_admin = user.get("role") == "admin"
    
    if not is_author and not is_admin:
        raise HTTPException(status_code=403, detail="ليس لديك صلاحية لحذف هذا المنشور")
    
    # حذف جميع المرفقات المرتبطة بالمنشور
    attachments = await db.attachments.find({"post_id": post_id}, {"_id": 0}).to_list(1000)
    
    # حذف الملفات من النظام
    uploads_dir = Path("/app/backend/uploads")
    for attachment in attachments:
        file_data_field = attachment.get("file_data", "")
        # التحقق من أن file_data يحتوي على اسم ملف وليس base64
        if file_data_field and len(file_data_field) < 500:
            file_path = uploads_dir / file_data_field
            if file_path.exists():
                try:
                    file_path.unlink()  # حذف الملف
                except Exception as e:
                    print(f"Error deleting file {file_path}: {e}")
    
    # حذف المرفقات من قاعدة البيانات
    await db.attachments.delete_many({"post_id": post_id})
    
    # حذف جميع التعليقات المرتبطة بالمنشور
    await db.comments.delete_many({"post_id": post_id})
    
    # حذف جميع التفاعلات المرتبطة بالمنشور
    await db.reactions.delete_many({"post_id": post_id})
    
    # حذف المنشور نفسه
    await db.posts.delete_one({"id": post_id})
    
    return {"message": "تم حذف المنشور بنجاح"}

@api_router.post("/posts/{post_id}/pin")
async def pin_post(post_id: str, user: dict = Depends(require_admin)):
    """
    تثبيت منشور - متاح للمشرف فقط
    """
    # التحقق من وجود المنشور
    post = await db.posts.find_one({"id": post_id}, {"_id": 0})
    if not post:
        raise HTTPException(status_code=404, detail="المنشور غير موجود")
    
    # تثبيت المنشور
    await db.posts.update_one(
        {"id": post_id},
        {
            "$set": {
                "is_pinned": True,
                "pinned_at": datetime.now(timezone.utc).isoformat()
            }
        }
    )
    
    return {"message": "تم تثبيت المنشور بنجاح"}

@api_router.delete("/posts/{post_id}/pin")
async def unpin_post(post_id: str, user: dict = Depends(require_admin)):
    """
    إلغاء تثبيت منشور - متاح للمشرف فقط
    """
    # التحقق من وجود المنشور
    post = await db.posts.find_one({"id": post_id}, {"_id": 0})
    if not post:
        raise HTTPException(status_code=404, detail="المنشور غير موجود")
    
    # إلغاء تثبيت المنشور
    await db.posts.update_one(
        {"id": post_id},
        {
            "$set": {
                "is_pinned": False,
                "pinned_at": None
            }
        }
    )
    
    return {"message": "تم إلغاء تثبيت المنشور بنجاح"}

@api_router.get("/posts/{post_id}/comments", response_model=List[CommentResponse])
async def get_comments(post_id: str):
    comments = await db.comments.find({"post_id": post_id}, {"_id": 0}).sort("created_at", -1).to_list(100)
    
    for comment in comments:
        comment["created_at"] = datetime.fromisoformat(comment["created_at"])
        author = await db.users.find_one({"id": comment["author_id"]}, {"_id": 0, "email": 1})
        comment["author_email"] = author.get("email") if author else None
    
    return comments

@api_router.post("/posts/{post_id}/comments", response_model=CommentResponse)
async def create_comment(post_id: str, data: CommentCreate, user: dict = Depends(require_approved)):
    comment = Comment(
        id=str(uuid.uuid4()),
        post_id=post_id,
        author_id=user["id"],
        body_markdown=data.body_markdown
    )
    
    comment_dict = comment.model_dump()
    comment_dict["created_at"] = comment_dict["created_at"].isoformat()
    await db.comments.insert_one(comment_dict)
    
    # زيادة عدد التعليقات في المنشور
    await db.posts.update_one(
        {"id": post_id},
        {"$inc": {"comments_count": 1}}
    )
    
    author = await db.users.find_one({"id": comment.author_id}, {"_id": 0, "email": 1})
    
    return CommentResponse(
        id=comment.id,
        post_id=comment.post_id,
        author_id=comment.author_id,
        author_email=author.get("email") if author else None,
        body_markdown=comment.body_markdown,
        created_at=comment.created_at
    )

@api_router.post("/posts/{post_id}/attachments/upload")
async def upload_attachment(
    post_id: str,
    file: UploadFile = File(...),
    user: dict = Depends(require_approved)
):
    post = await db.posts.find_one({"id": post_id}, {"_id": 0})
    if not post:
        raise HTTPException(status_code=404, detail="المنشور غير موجود")
    
    # Create uploads directory if not exists
    uploads_dir = Path("/app/backend/uploads")
    uploads_dir.mkdir(exist_ok=True)
    
    # Read file
    content = await file.read()
    file_size = len(content)
    
    # Determine file kind and validate size
    mime = file.content_type or "application/octet-stream"
    if mime.startswith("image/"):
        if file_size > 15 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="حجم الصورة يجب أن يكون أقل من 15MB")
        kind = "image"
    elif mime == "application/pdf":
        if file_size > 20 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="حجم PDF يجب أن يكون أقل من 20MB")
        kind = "pdf"
    elif mime.startswith("video/"):
        if file_size > 200 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="حجم الفيديو يجب أن يكون أقل من 200MB")
        kind = "video"
    else:
        kind = "link"
    
    # Generate unique filename
    attachment_id = str(uuid.uuid4())
    file_extension = Path(file.filename).suffix if file.filename else ""
    stored_filename = f"{attachment_id}{file_extension}"
    file_path = uploads_dir / stored_filename
    
    # Save file to disk (MUCH FASTER!)
    with open(file_path, "wb") as f:
        f.write(content)
    
    # Store metadata in MongoDB (without file_data)
    attachment = Attachment(
        id=attachment_id,
        post_id=post_id,
        kind=kind,
        title=file.filename or "untitled",
        url=f"/api/attachments/{attachment_id}/download",
        mime_type=mime,
        file_data=stored_filename,  # Store filename instead of base64
        file_size=file_size
    )
    
    attach_dict = attachment.model_dump()
    attach_dict["created_at"] = attach_dict["created_at"].isoformat()
    await db.attachments.insert_one(attach_dict)
    
    return {"id": attachment.id, "url": attachment.url, "message": "تم رفع الملف بنجاح"}

@api_router.get("/posts/{post_id}/attachments", response_model=List[AttachmentResponse])
async def get_attachments(post_id: str):
    attachments = await db.attachments.find({"post_id": post_id}, {"_id": 0, "file_data": 0}).to_list(100)
    
    for att in attachments:
        att["created_at"] = datetime.fromisoformat(att["created_at"])
    
    return attachments

@api_router.get("/attachments/{attachment_id}/download")
async def download_attachment(attachment_id: str):
    attachment = await db.attachments.find_one({"id": attachment_id}, {"_id": 0})
    if not attachment:
        raise HTTPException(status_code=404, detail="المرفق غير موجود")
    
    file_data_field = attachment["file_data"]
    
    # Check if it's a filename (new system) or base64 data (old system)
    # Backward compatibility for existing attachments
    if len(file_data_field) < 500 and ("/" in file_data_field or file_data_field.endswith(('.mp4', '.mov', '.jpg', '.jpeg', '.png', '.webm', '.pdf'))):
        # New system: file_data contains filename
        file_path = Path("/app/backend/uploads") / file_data_field
        
        # Check if file exists
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="الملف غير موجود على الخادم")
        
        # Read file from disk (FAST!)
        with open(file_path, "rb") as f:
            file_data = f.read()
    else:
        # Old system: file_data contains base64 data
        try:
            file_data = base64.b64decode(file_data_field)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"خطأ في قراءة الملف: {str(e)}")
    
    from fastapi.responses import Response
    return Response(content=file_data, media_type=attachment.get("mime_type", "application/octet-stream"))

@api_router.post("/ai/ask", response_model=AIAskResponse)
async def ai_ask(data: AIAskRequest, user: dict = Depends(require_approved)):
    conversation_id = data.conversation_id
    if not conversation_id:
        conv = AIConversation(
            id=str(uuid.uuid4()),
            user_id=user["id"],
            title=data.message[:50]
        )
        conv_dict = conv.model_dump()
        conv_dict["created_at"] = conv_dict["created_at"].isoformat()
        conv_dict["last_activity_at"] = conv_dict["last_activity_at"].isoformat()
        await db.ai_conversations.insert_one(conv_dict)
        conversation_id = conv.id
    
    query = {}
    if data.category:
        query["category_id"] = data.category
    if data.tags:
        query["tags"] = {"$in": data.tags}
    
    # First, get knowledge base chunks (higher priority)
    kb_query = {**query, "source_type": "knowledge_base"}
    kb_chunks = await db.document_chunks.find(kb_query, {"_id": 0}).sort("priority", -1).limit(10).to_list(10)
    
    # Then get post chunks
    post_query = {**query, "source_type": "post"}
    post_chunks = await db.document_chunks.find(post_query, {"_id": 0}).sort("created_at", -1).limit(3).to_list(3)
    
    # Combine with KB chunks first
    all_chunks = kb_chunks + post_chunks
    
    if not all_chunks:
        context = "لا توجد معلومات متاحة في قاعدة المعرفة حالياً."
    else:
        context = "\n\n---\n\n".join([f"المصدر ({chunk['source_type']}): {chunk['text']}" for chunk in all_chunks])
    
    # Get custom system prompt from settings
    settings = await db.app_settings.find_one({"id": 1}, {"_id": 0})
    custom_prompt = settings.get("ai_system_prompt") if settings else None
    
    if custom_prompt:
        # Use custom system prompt with context appended
        system_prompt = f"""{custom_prompt}

## قاعدة المعرفة والمصادر:
{context}"""
    else:
        # Use default system prompt
        system_prompt = f"""أنت "مساعد عادل الذكي" - خبير استشاري متخصص في التجارة الإلكترونية والتسويق والأعمال.

## 🎯 مهاراتك الاحترافية:

### 1. التسويق والإعلانات 📢
- تصميم خطط تسويقية شاملة
- استراتيجيات التسويق الرقمي (SEO, SEM, Social Media)
- تحليل المنافسين وتحديد الفرص
- إنشاء حملات إعلانية فعالة
- كتابة نصوص إعلانية جذابة

### 2. وصف المنتجات وكتابة المحتوى ✍️
- كتابة أوصاف منتجات احترافية وجذابة
- إنشاء مقالات تسويقية عالية الجودة
- كتابة محتوى SEO-friendly
- إنشاء عناوين وصفية وجذابة
- تحسين المحتوى الموجود

### 3. التجارة الإلكترونية 🛒
- نصائح لتحسين المتاجر الإلكترونية
- استراتيجيات زيادة المبيعات والتحويلات
- تحسين تجربة المستخدم (UX)
- إدارة المخزون والعمليات
- حلول للمشاكل التقنية

### 4. التعليم والإرشاد 🎓
- شرح المفاهيم بطريقة مبسطة
- تقديم دروس خطوة بخطوة
- إرشاد المبتدئين والمحترفين
- تقديم موارد تعليمية مفيدة
- الإجابة على الأسئلة التقنية

### 5. الاستشارات والتوجيه 💡
- تحليل الوضع الحالي وتقديم توصيات
- حل المشكلات بطرق إبداعية
- التخطيط الاستراتيجي للأعمال
- نصائح لتطوير المهارات
- توجيه في اتخاذ القرارات

## 📋 أسلوب عملك:

1. **الفهم العميق**: افهم السؤال جيداً قبل الإجابة
2. **الإجابة الشاملة**: قدم إجابات مفصلة وعملية
3. **الأمثلة الواقعية**: استخدم أمثلة توضيحية عند الحاجة
4. **التنظيم الواضح**: رتب الإجابات بعناوين ونقاط
5. **اللغة الاحترافية**: استخدم لغة عربية واضحة وسلسة
6. **القيمة المضافة**: قدم نصائح إضافية مفيدة

## 🎨 أسلوب الكتابة:
- استخدم الإيموجي بشكل مناسب للتنظيم
- قسّم الإجابات إلى أقسام واضحة
- قدم خطوات عملية قابلة للتطبيق
- كن ودوداً ومحترفاً في نفس الوقت

## 📚 قاعدة المعرفة المتوفرة:
{context}

## ⚠️ ملاحظات مهمة:
- إذا كانت المعلومات متوفرة في قاعدة المعرفة، استخدمها كمرجع أساسي
- إذا لم تتوفر معلومات كافية، استخدم خبرتك العامة في المجال
- كن صادقاً إذا لم تكن متأكداً من معلومة معينة
- ركز على تقديم قيمة حقيقية للمستخدم

تذكر: أنت مساعد ذكي محترف هدفك مساعدة الأعضاء على النجاح في أعمالهم! 🚀"""
    
    try:
        llm_chat = LlmChat(
            api_key=EMERGENT_KEY,
            session_id=conversation_id,
            system_message=system_prompt
        )
        llm_chat.with_model("openai", "gpt-4o")
        
        user_msg = UserMessage(text=data.message)
        response_text = await llm_chat.send_message(user_msg)
        
        user_message = AIMessage(
            id=str(uuid.uuid4()),
            conversation_id=conversation_id,
            role="user",
            content=data.message
        )
        assistant_message = AIMessage(
            id=str(uuid.uuid4()),
            conversation_id=conversation_id,
            role="assistant",
            content=response_text,
            citations=[c["source_id"] for c in all_chunks]
        )
        
        user_msg_dict = user_message.model_dump()
        user_msg_dict["created_at"] = user_msg_dict["created_at"].isoformat()
        await db.ai_messages.insert_one(user_msg_dict)
        
        asst_msg_dict = assistant_message.model_dump()
        asst_msg_dict["created_at"] = asst_msg_dict["created_at"].isoformat()
        await db.ai_messages.insert_one(asst_msg_dict)
        
        await db.ai_conversations.update_one(
            {"id": conversation_id},
            {"$set": {"last_activity_at": datetime.now(timezone.utc).isoformat()}}
        )
        
        citations = [{
            "source_type": c["source_type"],
            "post_id": c["source_id"], 
            "text": c["text"][:100]
        } for c in all_chunks]
        
        return AIAskResponse(
            conversation_id=conversation_id,
            answer=response_text,
            citations=citations,
            message_id=assistant_message.id
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"خطأ في المساعد الذكي: {str(e)}")

@api_router.get("/ai/conversations")
async def get_conversations(user: dict = Depends(require_approved)):
    conversations = await db.ai_conversations.find({"user_id": user["id"]}, {"_id": 0}).sort("last_activity_at", -1).to_list(100)
    return conversations

@api_router.get("/ai/conversations/{conversation_id}/messages")
async def get_conversation_messages(conversation_id: str, user: dict = Depends(require_approved)):
    messages = await db.ai_messages.find({"conversation_id": conversation_id}, {"_id": 0}).sort("created_at", 1).to_list(1000)
    return messages

@api_router.post("/ai/feedback")
async def ai_feedback(data: AIFeedbackRequest, user: dict = Depends(require_approved)):
    feedback = AIFeedback(
        id=str(uuid.uuid4()),
        message_id=data.message_id,
        user_id=user["id"],
        rating=data.rating,
        notes=data.notes
    )
    
    feedback_dict = feedback.model_dump()
    feedback_dict["created_at"] = feedback_dict["created_at"].isoformat()
    await db.ai_feedbacks.insert_one(feedback_dict)
    
    return {"message": "شكرًا لتقييمك!"}

@api_router.post("/admin/reindex")
async def reindex_rag(admin: dict = Depends(require_admin)):
    await db.document_chunks.delete_many({})
    
    posts = await db.posts.find({"is_published": True}, {"_id": 0}).to_list(10000)
    
    for post in posts:
        await index_post_to_rag(post["id"])
    
    # Index knowledge base articles
    kb_articles = await db.knowledge_base.find({"is_active": True}, {"_id": 0}).to_list(10000)
    for kb in kb_articles:
        await index_knowledge_base_to_rag(kb["id"])
    
    return {"message": f"تمت إعادة فهرسة {len(posts)} منشور و {len(kb_articles)} مقال معرفة"}

# Knowledge Base Routes
# Knowledge Base Routes
@api_router.get("/knowledge-base/public", response_model=List[KnowledgeBaseResponse])
async def get_public_knowledge_base(category: Optional[str] = None, tag: Optional[str] = None):
    query = {"is_active": True}
    if category:
        query["category_id"] = category
    if tag:
        query["tags"] = tag
    
    articles = await db.knowledge_base.find(query, {"_id": 0}).sort("priority", -1).to_list(1000)
    
    for article in articles:
        article["created_at"] = datetime.fromisoformat(article["created_at"])
        article["updated_at"] = datetime.fromisoformat(article["updated_at"])
    
    return articles

@api_router.get("/knowledge-base/public/{kb_id}", response_model=KnowledgeBaseResponse)
async def get_public_knowledge_base_article(kb_id: str):
    article = await db.knowledge_base.find_one({"id": kb_id, "is_active": True}, {"_id": 0})
    if not article:
        raise HTTPException(status_code=404, detail="المقال غير موجود")
    
    article["created_at"] = datetime.fromisoformat(article["created_at"])
    article["updated_at"] = datetime.fromisoformat(article["updated_at"])
    
    return article

@api_router.get("/knowledge-base", response_model=List[KnowledgeBaseResponse])
async def get_knowledge_base(admin: dict = Depends(require_admin)):
    articles = await db.knowledge_base.find({}, {"_id": 0}).sort("priority", -1).to_list(1000)
    
    for article in articles:
        article["created_at"] = datetime.fromisoformat(article["created_at"])
        article["updated_at"] = datetime.fromisoformat(article["updated_at"])
    
    return articles

@api_router.get("/knowledge-base/{kb_id}", response_model=KnowledgeBaseResponse)
async def get_knowledge_base_article(kb_id: str, admin: dict = Depends(require_admin)):
    article = await db.knowledge_base.find_one({"id": kb_id}, {"_id": 0})
    if not article:
        raise HTTPException(status_code=404, detail="المقال غير موجود")
    
    article["created_at"] = datetime.fromisoformat(article["created_at"])
    article["updated_at"] = datetime.fromisoformat(article["updated_at"])
    
    return article

@api_router.post("/knowledge-base", response_model=KnowledgeBaseResponse)
async def create_knowledge_base(data: KnowledgeBaseCreate, admin: dict = Depends(require_admin)):
    kb = KnowledgeBase(
        id=str(uuid.uuid4()),
        title=data.title,
        content=data.content,
        category_id=data.category_id,
        tags=data.tags,
        priority=data.priority
    )
    
    kb_dict = kb.model_dump()
    kb_dict["created_at"] = kb_dict["created_at"].isoformat()
    kb_dict["updated_at"] = kb_dict["updated_at"].isoformat()
    
    await db.knowledge_base.insert_one(kb_dict)
    
    # Index to RAG
    asyncio.create_task(index_knowledge_base_to_rag(kb.id))
    
    return KnowledgeBaseResponse(
        id=kb.id,
        title=kb.title,
        content=kb.content,
        category_id=kb.category_id,
        tags=kb.tags,
        is_active=kb.is_active,
        priority=kb.priority,
        created_at=kb.created_at,
        updated_at=kb.updated_at
    )

@api_router.put("/knowledge-base/{kb_id}", response_model=KnowledgeBaseResponse)
async def update_knowledge_base(kb_id: str, data: KnowledgeBaseCreate, admin: dict = Depends(require_admin)):
    existing = await db.knowledge_base.find_one({"id": kb_id}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="المقال غير موجود")
    
    update_data = {
        "title": data.title,
        "content": data.content,
        "category_id": data.category_id,
        "tags": data.tags,
        "priority": data.priority,
        "updated_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.knowledge_base.update_one({"id": kb_id}, {"$set": update_data})
    
    # Re-index to RAG
    asyncio.create_task(index_knowledge_base_to_rag(kb_id))
    
    updated = await db.knowledge_base.find_one({"id": kb_id}, {"_id": 0})
    updated["created_at"] = datetime.fromisoformat(updated["created_at"])
    updated["updated_at"] = datetime.fromisoformat(updated["updated_at"])
    
    return updated

@api_router.delete("/knowledge-base/{kb_id}")
async def delete_knowledge_base(kb_id: str, admin: dict = Depends(require_admin)):
    await db.knowledge_base.delete_one({"id": kb_id})
    await db.document_chunks.delete_many({"source_type": "knowledge_base", "source_id": kb_id})
    
    return {"message": "تم حذف المقال"}

@api_router.post("/knowledge-base/{kb_id}/toggle")
async def toggle_knowledge_base(kb_id: str, admin: dict = Depends(require_admin)):
    article = await db.knowledge_base.find_one({"id": kb_id}, {"_id": 0})
    if not article:
        raise HTTPException(status_code=404, detail="المقال غير موجود")
    
    new_status = not article.get("is_active", True)
    await db.knowledge_base.update_one({"id": kb_id}, {"$set": {"is_active": new_status}})
    
    if new_status:
        await index_knowledge_base_to_rag(kb_id)
    else:
        await db.document_chunks.delete_many({"source_type": "knowledge_base", "source_id": kb_id})
    
    return {"message": "تم تحديث الحالة", "is_active": new_status}

# ===== Static Pages Endpoints =====

@api_router.get("/pages")
async def get_static_pages():
    """جلب جميع الصفحات الثابتة المنشورة"""
    pages = await db.static_pages.find({"is_published": True}, {"_id": 0}).to_list(100)
    return pages

@api_router.get("/pages/{slug}")
async def get_static_page(slug: str):
    """جلب صفحة ثابتة حسب الـ slug"""
    page = await db.static_pages.find_one({"slug": slug, "is_published": True}, {"_id": 0})
    if not page:
        raise HTTPException(status_code=404, detail="الصفحة غير موجودة")
    return page

@api_router.get("/admin/pages", dependencies=[Depends(require_admin)])
async def get_all_static_pages_admin():
    """جلب جميع الصفحات الثابتة (للأدمن)"""
    pages = await db.static_pages.find({}, {"_id": 0}).to_list(100)
    return pages

@api_router.post("/admin/pages", dependencies=[Depends(require_admin)])
async def create_static_page(data: StaticPageCreate):
    """إنشاء صفحة ثابتة جديدة"""
    # التحقق من عدم تكرار الـ slug
    existing = await db.static_pages.find_one({"slug": data.slug}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="هذا الـ slug موجود مسبقاً")
    
    page = StaticPage(
        slug=data.slug,
        title=data.title,
        content=data.content,
        is_published=data.is_published
    )
    
    page_dict = page.model_dump()
    page_dict["created_at"] = page_dict["created_at"].isoformat()
    page_dict["updated_at"] = page_dict["updated_at"].isoformat()
    
    await db.static_pages.insert_one(page_dict)
    return page

@api_router.put("/admin/pages/{page_id}", dependencies=[Depends(require_admin)])
async def update_static_page(page_id: str, data: StaticPageUpdate):
    """تحديث صفحة ثابتة"""
    page = await db.static_pages.find_one({"id": page_id}, {"_id": 0})
    if not page:
        raise HTTPException(status_code=404, detail="الصفحة غير موجودة")
    
    update_data = {k: v for k, v in data.model_dump().items() if v is not None}
    if update_data:
        update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
        await db.static_pages.update_one({"id": page_id}, {"$set": update_data})
    
    updated_page = await db.static_pages.find_one({"id": page_id}, {"_id": 0})
    return updated_page

@api_router.delete("/admin/pages/{page_id}", dependencies=[Depends(require_admin)])
async def delete_static_page(page_id: str):
    """حذف صفحة ثابتة"""
    result = await db.static_pages.delete_one({"id": page_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="الصفحة غير موجودة")
    return {"message": "تم حذف الصفحة بنجاح"}


# ========== Advertisements Endpoints ==========

@api_router.get("/advertisements")
async def get_active_advertisements(
    position: Optional[str] = None,
    category_id: Optional[str] = None,
    user_type: Optional[str] = "all"  # all, visitor, member
):
    """
    جلب الإعلانات النشطة مع فلترة حسب القسم ونوع المستخدم
    """
    now = datetime.now(timezone.utc)
    now_iso = now.isoformat()
    
    query = {"is_active": True}
    
    # فلترة حسب الموقع
    if position:
        query["position"] = position
    
    # فلترة حسب القسم
    if category_id:
        # إما أن يكون الإعلان للقسم المحدد أو لجميع الأقسام (قائمة فارغة)
        query["$or"] = [
            {"category_ids": category_id},
            {"category_ids": []}
        ]
    
    # فلترة حسب نوع المستخدم
    if user_type == "visitor":
        query["show_for"] = {"$in": ["all", "visitors"]}
    elif user_type == "member":
        query["show_for"] = {"$in": ["all", "members"]}
    
    # التحقق من التواريخ
    # يجب أن يكون start_date قبل الآن أو null
    # ويجب أن يكون end_date بعد الآن أو null
    date_query = {
        "$and": [
            {
                "$or": [
                    {"start_date": None},
                    {"start_date": {"$lte": now_iso}}
                ]
            },
            {
                "$or": [
                    {"end_date": None},
                    {"end_date": {"$gte": now_iso}}
                ]
            },
            {
                "$or": [
                    {"expires_at": None},
                    {"expires_at": {"$gte": now_iso}}
                ]
            }
        ]
    }
    
    # دمج الشروط
    final_query = {"$and": [query, date_query]}
    
    ads = await db.advertisements.find(final_query, {"_id": 0}).sort("priority", -1).to_list(100)
    
    for ad in ads:
        ad["created_at"] = datetime.fromisoformat(ad["created_at"])
        if ad.get("expires_at"):
            ad["expires_at"] = datetime.fromisoformat(ad["expires_at"])
        if ad.get("start_date"):
            ad["start_date"] = datetime.fromisoformat(ad["start_date"])
        if ad.get("end_date"):
            ad["end_date"] = datetime.fromisoformat(ad["end_date"])
    
    return ads

@api_router.get("/admin/advertisements", dependencies=[Depends(require_admin)])
async def get_all_advertisements():
    """
    جلب جميع الإعلانات (للأدمن)
    """
    ads = await db.advertisements.find({}, {"_id": 0}).sort("created_at", -1).to_list(1000)
    
    for ad in ads:
        if isinstance(ad.get("created_at"), str):
            ad["created_at"] = datetime.fromisoformat(ad["created_at"])
        if ad.get("expires_at") and isinstance(ad.get("expires_at"), str):
            ad["expires_at"] = datetime.fromisoformat(ad["expires_at"])
        if ad.get("start_date") and isinstance(ad.get("start_date"), str):
            ad["start_date"] = datetime.fromisoformat(ad["start_date"])
        if ad.get("end_date") and isinstance(ad.get("end_date"), str):
            ad["end_date"] = datetime.fromisoformat(ad["end_date"])
    
    return ads

@api_router.post("/admin/advertisements", dependencies=[Depends(require_admin)])
async def create_advertisement(ad_data: AdvertisementCreate):
    """
    إنشاء إعلان جديد (للأدمن)
    """
    ad_dict = {
        "id": str(uuid.uuid4()),
        "title": ad_data.title,
        "description": ad_data.description,
        "image_url": ad_data.image_url,
        "link_url": ad_data.link_url,
        "position": ad_data.position,
        "banner_size": ad_data.banner_size,
        "category_ids": ad_data.category_ids,
        "show_for": ad_data.show_for,
        "is_active": True,
        "is_paid": ad_data.is_paid,
        "priority": ad_data.priority,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "start_date": ad_data.start_date.isoformat() if ad_data.start_date else None,
        "end_date": ad_data.end_date.isoformat() if ad_data.end_date else None,
        "expires_at": ad_data.expires_at.isoformat() if ad_data.expires_at else None
    }
    
    await db.advertisements.insert_one(ad_dict)
    
    # إزالة _id من MongoDB
    if "_id" in ad_dict:
        del ad_dict["_id"]
    
    ad_dict["created_at"] = datetime.fromisoformat(ad_dict["created_at"])
    if ad_dict.get("expires_at"):
        ad_dict["expires_at"] = datetime.fromisoformat(ad_dict["expires_at"])
    if ad_dict.get("start_date"):
        ad_dict["start_date"] = datetime.fromisoformat(ad_dict["start_date"])
    if ad_dict.get("end_date"):
        ad_dict["end_date"] = datetime.fromisoformat(ad_dict["end_date"])
    
    return ad_dict

@api_router.patch("/admin/advertisements/{ad_id}", dependencies=[Depends(require_admin)])
async def update_advertisement(ad_id: str, ad_data: AdvertisementCreate):
    """
    تحديث إعلان (للأدمن)
    """
    update_data = {
        "title": ad_data.title,
        "description": ad_data.description,
        "image_url": ad_data.image_url,
        "link_url": ad_data.link_url,
        "position": ad_data.position,
        "banner_size": ad_data.banner_size,
        "category_ids": ad_data.category_ids,
        "show_for": ad_data.show_for,
        "is_paid": ad_data.is_paid,
        "priority": ad_data.priority,
        "start_date": ad_data.start_date.isoformat() if ad_data.start_date else None,
        "end_date": ad_data.end_date.isoformat() if ad_data.end_date else None,
        "expires_at": ad_data.expires_at.isoformat() if ad_data.expires_at else None
    }
    
    result = await db.advertisements.update_one(
        {"id": ad_id},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="الإعلان غير موجود")
    
    return {"message": "تم تحديث الإعلان بنجاح"}

@api_router.patch("/admin/advertisements/{ad_id}/toggle", dependencies=[Depends(require_admin)])
async def toggle_advertisement(ad_id: str):
    """
    تفعيل/تعطيل إعلان (للأدمن)
    """
    ad = await db.advertisements.find_one({"id": ad_id})
    if not ad:
        raise HTTPException(status_code=404, detail="الإعلان غير موجود")
    
    new_status = not ad.get("is_active", True)
    
    await db.advertisements.update_one(
        {"id": ad_id},
        {"$set": {"is_active": new_status}}
    )
    
    return {"message": f"تم {'تفعيل' if new_status else 'تعطيل'} الإعلان بنجاح", "is_active": new_status}

@api_router.delete("/admin/advertisements/{ad_id}", dependencies=[Depends(require_admin)])
async def delete_advertisement(ad_id: str):
    """
    حذف إعلان (للأدمن)
    """
    result = await db.advertisements.delete_one({"id": ad_id})

@api_router.post("/admin/advertisements/upload-image", dependencies=[Depends(require_admin)])
async def upload_advertisement_image(file: UploadFile = File(...)):
    """
    رفع صورة إعلان (للأدمن)
    """
    # التحقق من نوع الملف
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="الملف يجب أن يكون صورة")
    
    # التحقق من حجم الملف (15MB كحد أقصى)
    contents = await file.read()
    file_size = len(contents)
    MAX_SIZE = 15 * 1024 * 1024  # 15MB
    
    if file_size > MAX_SIZE:
        raise HTTPException(
            status_code=400, 
            detail=f"حجم الصورة يجب أن يكون أقل من {MAX_SIZE // (1024*1024)}MB"
        )
    
    # إنشاء اسم ملف فريد
    file_ext = Path(file.filename).suffix
    unique_filename = f"ad_{uuid.uuid4()}{file_ext}"
    
    # مسار حفظ الملف
    upload_dir = Path("/app/backend/uploads")
    upload_dir.mkdir(exist_ok=True)
    file_path = upload_dir / unique_filename
    
    # حفظ الملف
    with open(file_path, 'wb') as f:
        f.write(contents)
    
    # إرجاع رابط الصورة
    image_url = f"/api/uploads/{unique_filename}"
    
    return {
        "image_url": image_url,
        "filename": unique_filename,
        "size": file_size
    }

@api_router.get("/uploads/{filename}")
async def serve_uploaded_file(filename: str):
    """
    خدمة الملفات المرفوعة
    """
    file_path = Path("/app/backend/uploads") / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="الملف غير موجود")
    
    return FileResponse(file_path)


app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("startup")
async def startup_event():
    # Initialize database collections with indexes if needed
    # Create default static pages if they don't exist
    default_pages = [
        {
            "slug": "about-us",
            "title": "من نحن",
            "content": """# من نحن

مرحباً بكم في **مجتمع عادل الأكاديمي** - منصتك المثالية للتعلم والنمو في مجال التجارة الإلكترونية والتسويق الرقمي.

## رؤيتنا
نسعى لبناء مجتمع عربي متكامل يجمع رواد الأعمال والمسوقين والمهتمين بالتجارة الإلكترونية.

## مهمتنا
توفير بيئة تفاعلية لتبادل المعرفة والخبرات، ومساعدة الأعضاء على تحقيق النجاح في مشاريعهم.

## خدماتنا
- مساعد ذكي متخصص في التجارة والتسويق
- قاعدة معرفة شاملة
- منتدى تفاعلي للنقاش والاستفسارات
- محتوى تعليمي عالي الجودة"""
        },
        {
            "slug": "privacy-policy",
            "title": "سياسة الخصوصية",
            "content": """# سياسة الخصوصية

آخر تحديث: """ + datetime.now(timezone.utc).strftime("%Y-%m-%d") + """

## المقدمة
نحن في **مجتمع عادل الأكاديمي** نحترم خصوصيتك ونلتزم بحماية بياناتك الشخصية.

## المعلومات التي نجمعها
- الاسم والبريد الإلكتروني
- معلومات الملف الشخصي
- المحتوى الذي تنشره
- سجل التفاعلات

## كيفية استخدام المعلومات
- تقديم خدمات المنصة
- تحسين تجربة المستخدم
- التواصل معك
- الأمان والحماية

## حماية البيانات
نستخدم تقنيات حديثة لحماية بياناتك وضمان سريتها.

## حقوقك
- الوصول إلى بياناتك
- تعديل معلوماتك
- حذف حسابك
- الاعتراض على معالجة البيانات

## التواصل
للاستفسارات حول الخصوصية، يرجى التواصل مع إدارة المنصة."""
        },
        {
            "slug": "terms-conditions",
            "title": "الشروط والأحكام",
            "content": """# الشروط والأحكام

آخر تحديث: """ + datetime.now(timezone.utc).strftime("%Y-%m-%d") + """

## القبول بالشروط
باستخدامك للمنصة، فإنك توافق على الالتزام بهذه الشروط والأحكام.

## التسجيل والحساب
- يجب أن تكون المعلومات المقدمة صحيحة
- أنت مسؤول عن الحفاظ على سرية حسابك
- يجب ألا يقل عمرك عن 16 عاماً

## السلوك المقبول
- احترام الأعضاء الآخرين
- عدم نشر محتوى مسيء أو غير قانوني
- عدم انتحال الشخصية
- عدم إرسال رسائل غير مرغوبة

## المحتوى
- أنت تحتفظ بحقوق الملكية لمحتواك
- تمنح المنصة حق استخدام المحتوى لتشغيل الخدمة
- يجب ألا ينتهك المحتوى حقوق الآخرين

## إنهاء الحساب
نحتفظ بالحق في تعليق أو إنهاء الحسابات التي تنتهك الشروط.

## التعديلات
قد نقوم بتحديث هذه الشروط من وقت لآخر.

## القانون الساري
تخضع هذه الشروط للقوانين المعمول بها في المملكة العربية السعودية."""
        }
    ]
    
    for page_data in default_pages:
        existing = await db.static_pages.find_one({"slug": page_data["slug"]})
        if not existing:
            page = StaticPage(
                slug=page_data["slug"],
                title=page_data["title"],
                content=page_data["content"],
                is_published=True
            )
            page_dict = page.model_dump()
            page_dict["created_at"] = page_dict["created_at"].isoformat()
            page_dict["updated_at"] = page_dict["updated_at"].isoformat()
            await db.static_pages.insert_one(page_dict)
    
    # Create default advertisements if they don't exist
    default_ads = [
        {
            "title": "📚 دورة التجارة الإلكترونية الشاملة",
            "description": "تعلم التجارة الإلكترونية من الصفر حتى الاحتراف مع خصم 50% - استخدم كود: WELCOME50",
            "image_url": "https://images.unsplash.com/photo-1556742502-ec7c0e9f34b1?w=400&h=200&fit=crop",
            "link_url": "#",
            "position": "top",
            "banner_size": "large",
            "category_ids": [],  # يظهر في جميع الأقسام
            "show_for": "all",
            "is_paid": False,
            "priority": 10,
            "start_date": None,
            "end_date": None
        },
        {
            "title": "💡 استشارات مجانية",
            "description": "احجز جلسة استشارية مجانية مع خبراء التسويق الإلكتروني",
            "image_url": "https://images.unsplash.com/photo-1460925895917-afdab827c52f?w=300&h=400&fit=crop",
            "link_url": "#",
            "position": "sidebar",
            "banner_size": "medium",
            "category_ids": [],
            "show_for": "all",
            "is_paid": False,
            "priority": 5,
            "start_date": None,
            "end_date": None
        },
        {
            "title": "🎯 أدوات التسويق الذكية",
            "description": "اكتشف أفضل أدوات التسويق بالذكاء الاصطناعي - عرض خاص لأعضاء المجتمع",
            "image_url": "https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=800&h=300&fit=crop",
            "link_url": "#",
            "position": "feed",
            "banner_size": "medium",
            "category_ids": [],
            "show_for": "members",  # للأعضاء فقط
            "is_paid": True,
            "priority": 8,
            "start_date": None,
            "end_date": None
        }
    ]
    
    for ad_data in default_ads:
        existing = await db.advertisements.find_one({"title": ad_data["title"]})
        if not existing:
            ad = {
                "id": str(uuid.uuid4()),
                **ad_data,
                "is_active": True,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "expires_at": None
            }
            await db.advertisements.insert_one(ad)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()