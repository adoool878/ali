import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth, axiosInstance } from '../App';
import { Button } from '../components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { Switch } from '../components/ui/switch';
import { Label } from '../components/ui/label';
import { Input } from '../components/ui/input';
import { Textarea } from '../components/ui/textarea.jsx';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger, DialogFooter } from '../components/ui/dialog';
import { ArrowLeft, Users, Settings, RefreshCw, BookOpen, Plus, Edit, Trash2, Power, FileText, File, Megaphone, Calendar, Image as ImageIcon } from 'lucide-react';
import { toast } from 'sonner';

const CATEGORY_LABELS = {
  ecommerce: 'التجارة الإلكترونية',
  e_marketing: 'التسويق الإلكتروني',
  ai: 'الذكاء الاصطناعي',
  affiliate: 'التسويق بالعمولة',
  learning: 'التعلم والتطوير',
  useful_links: 'روابط مفيدة',
};

// قائمة الدول
const COUNTRIES = [
  'السعودية', 'الإمارات', 'الكويت', 'قطر', 'البحرين', 'عمان',
  'مصر', 'الأردن', 'لبنان', 'سوريا', 'العراق', 'فلسطين',
  'اليمن', 'ليبيا', 'تونس', 'الجزائر', 'المغرب', 'السودان',
  'الصومال', 'جيبوتي', 'موريتانيا', 'جزر القمر', 'دول أخرى'
];

// قائمة التخصصات
const SPECIALTIES = [
  'التجارة الإلكترونية', 'التسويق الرقمي', 'التسويق بالعمولة',
  'الذكاء الاصطناعي', 'تطوير البرمجيات', 'تصميم جرافيك',
  'إدارة أعمال', 'المحتوى والكتابة', 'تصوير وفيديو',
  'خدمات مالية', 'استشارات', 'تعليم وتدريب',
  'تصميم مواقع', 'إدارة مشاريع', 'تحليل بيانات',
  'دعم فني', 'موارد بشرية', 'مبيعات', 'خدمة عملاء', 'تخصصات أخرى'
];

const AdminDashboard = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [users, setUsers] = useState([]);
  const [posts, setPosts] = useState([]);
  const [settings, setSettings] = useState({
    auto_approve_new_users: false,
    onboarding_message: '',
    ai_system_prompt: null,
    announcement_enabled: false,
    announcement_text: '',
    announcement_color: '#6b8afc',
    social_links: {
      facebook: { url: '', enabled: false },
      twitter: { url: '', enabled: false },
      instagram: { url: '', enabled: false },
      linkedin: { url: '', enabled: false },
      youtube: { url: '', enabled: false },
      tiktok: { url: '', enabled: false },
      snapchat: { url: '', enabled: false },
      whatsapp: { url: '', enabled: false }
    }
  });
  const [searchEmail, setSearchEmail] = useState('');
  const [loading, setLoading] = useState(false);
  
  // Knowledge Base states
  const [knowledgeBase, setKnowledgeBase] = useState([]);
  const [categories, setCategories] = useState([]);
  const [isKbDialogOpen, setIsKbDialogOpen] = useState(false);
  const [editingKb, setEditingKb] = useState(null);
  const [kbForm, setKbForm] = useState({
    title: '',
    content: '',
    category_id: '',
    tags: '',
    priority: 10,
  });

  // Create User states
  const [isCreateUserDialogOpen, setIsCreateUserDialogOpen] = useState(false);
  const [newUserForm, setNewUserForm] = useState({
    email: '',
    name: '',
    password: '',
    role: 'member',
    approval_status: 'approved',
    profile_country: '',
    profile_specialty: '',
    gender: 'male'
  });

  // Static Pages states
  const [staticPages, setStaticPages] = useState([]);
  const [isStaticPageDialogOpen, setIsStaticPageDialogOpen] = useState(false);
  const [editingStaticPage, setEditingStaticPage] = useState(null);
  const [staticPageForm, setStaticPageForm] = useState({
    title: '',
    content: '',
    slug: '',
    is_active: true
  });

  // Advertisements states
  const [advertisements, setAdvertisements] = useState([]);
  const [isAdDialogOpen, setIsAdDialogOpen] = useState(false);
  const [editingAd, setEditingAd] = useState(null);
  const [adForm, setAdForm] = useState({
    title: '',
    description: '',
    image_url: '',
    link_url: '',
    position: 'feed',
    banner_size: 'medium',
    category_ids: [],
    show_for: 'all',
    is_paid: false,
    priority: 5,
    start_date: '',
    end_date: ''
  });

  // Reset Password states
  const [isResetPasswordDialogOpen, setIsResetPasswordDialogOpen] = useState(false);
  const [resetPasswordUserId, setResetPasswordUserId] = useState(null);
  const [resetPasswordUserEmail, setResetPasswordUserEmail] = useState('');
  const [newPassword, setNewPassword] = useState('');

  useEffect(() => {
    if (user?.role !== 'admin' && user?.role !== 'moderator') {
      toast.error('لا تملك صلاحية الوصول');
      navigate('/home');
      return;
    }
    fetchUsers();
    fetchPosts();
    fetchSettings();
    fetchKnowledgeBase();
    fetchCategories();
    fetchStaticPages();
    fetchAdvertisements();
    
    // Auto-refresh every 15 seconds
    const interval = setInterval(() => {
      fetchUsers();
      fetchPosts();
    }, 15000);
    
    return () => clearInterval(interval);
  }, [user, navigate]);

  const fetchUsers = async (status = '') => {
    try {
      const { data } = await axiosInstance.get('/users', {
        params: status ? { approval_status: status } : {},
      });
      setUsers(data);
    } catch (error) {
      toast.error('حدث خطأ في تحميل المستخدمين');
    }
  };

  const fetchPosts = async () => {
    try {
      const { data } = await axiosInstance.get('/posts');
      setPosts(data);
    } catch (error) {
      toast.error('حدث خطأ في تحميل المنشورات');
    }
  };

  const handleDeletePost = async (postId) => {
    if (!window.confirm('هل أنت متأكد من حذف هذا المنشور؟ لا يمكن التراجع عن هذا الإجراء.')) {
      return;
    }

    try {
      await axiosInstance.delete(`/posts/${postId}`);
      toast.success('تم حذف المنشور بنجاح');
      fetchPosts();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'حدث خطأ في حذف المنشور');
    }
  };

  const handlePinPost = async (postId, isPinned) => {
    try {
      if (isPinned) {
        await axiosInstance.delete(`/posts/${postId}/pin`);
        toast.success('تم إلغاء تثبيت المنشور');
      } else {
        await axiosInstance.post(`/posts/${postId}/pin`);
        toast.success('تم تثبيت المنشور بنجاح');
      }
      fetchPosts();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'حدث خطأ في تثبيت المنشور');
    }
  };

  const fetchSettings = async () => {
    try {
      const { data } = await axiosInstance.get('/settings');
      setSettings(data);
    } catch (error) {
      console.error(error);
    }
  };

  const handleApprove = async (userId) => {
    try {
      await axiosInstance.post(`/users/${userId}/approve`);
      toast.success('تمت الموافقة على المستخدم');
      fetchUsers();
    } catch (error) {
      toast.error('حدث خطأ');
    }
  };

  const handleReject = async (userId) => {
    try {
      await axiosInstance.post(`/users/${userId}/reject`);
      toast.success('تم رفض المستخدم');
      fetchUsers();
    } catch (error) {
      toast.error('حدث خطأ');
    }
  };

  const handleSuspend = async (userId) => {
    try {
      await axiosInstance.post(`/users/${userId}/suspend`);
      toast.success('تم تعليق المستخدم');
      fetchUsers();
    } catch (error) {
      toast.error('حدث خطأ');
    }
  };

  const handleUnsuspend = async (userId) => {
    try {
      await axiosInstance.post(`/users/${userId}/unsuspend`);
      toast.success('تم إلغاء تعليق المستخدم');
      fetchUsers();
    } catch (error) {
      toast.error('حدث خطأ');
    }
  };

  const handleCreateUser = async (e) => {
    e.preventDefault();
    
    // Validate form
    if (!newUserForm.email || !newUserForm.name || !newUserForm.password || 
        !newUserForm.profile_country || !newUserForm.profile_specialty) {
      toast.error('يرجى ملء جميع الحقول المطلوبة');
      return;
    }

    try {
      await axiosInstance.post('/users/create', newUserForm);
      toast.success('تم إنشاء المستخدم بنجاح');
      setIsCreateUserDialogOpen(false);
      
      // Reset form
      setNewUserForm({
        email: '',
        name: '',
        password: '',
        role: 'member',
        approval_status: 'approved',
        profile_country: '',
        profile_specialty: '',
        gender: 'male'
      });
      
      fetchUsers();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'حدث خطأ في إنشاء المستخدم');
    }
  };

  const handleResetPassword = async (e) => {
    e.preventDefault();
    
    if (!newPassword || newPassword.length < 6) {
      toast.error('كلمة المرور يجب أن تكون 6 أحرف على الأقل');
      return;
    }

    try {
      await axiosInstance.post(`/users/${resetPasswordUserId}/reset-password`, {
        new_password: newPassword
      });
      toast.success('تم إعادة تعيين كلمة المرور بنجاح');
      setIsResetPasswordDialogOpen(false);
      setNewPassword('');
      setResetPasswordUserId(null);
      setResetPasswordUserEmail('');
    } catch (error) {
      toast.error(error.response?.data?.detail || 'حدث خطأ في إعادة تعيين كلمة المرور');
    }
  };

  const openResetPasswordDialog = (userId, userEmail) => {
    setResetPasswordUserId(userId);
    setResetPasswordUserEmail(userEmail);
    setIsResetPasswordDialogOpen(true);
  };

  const handleUpdateSettings = async () => {
    try {
      await axiosInstance.patch('/settings', {
        auto_approve: settings.auto_approve_new_users,
        onboarding_message: settings.onboarding_message,
        ai_system_prompt: settings.ai_system_prompt,
        announcement_enabled: settings.announcement_enabled,
        announcement_text: settings.announcement_text,
        announcement_color: settings.announcement_color,
      });
      toast.success('تم تحديث الإعدادات بنجاح');
      // Reload settings to confirm save
      await fetchSettings();
    } catch (error) {
      toast.error('حدث خطأ في حفظ الإعدادات');
      console.error('Settings update error:', error);
    }
  };

  const handleReindex = async () => {
    setLoading(true);
    try {
      const { data } = await axiosInstance.post('/admin/reindex');
      toast.success(data.message);
    } catch (error) {
      toast.error('حدث خطأ في إعادة الفهرسة');
    } finally {
      setLoading(false);
    }
  };

  const filteredUsers = searchEmail
    ? users.filter((u) => u.email.toLowerCase().includes(searchEmail.toLowerCase()))
    : users;

  // Knowledge Base Functions
  const fetchKnowledgeBase = async () => {
    try {
      const { data } = await axiosInstance.get('/knowledge-base');
      setKnowledgeBase(data);
    } catch (error) {
      console.error(error);
    }
  };

  const fetchCategories = async () => {
    try {
      const { data } = await axiosInstance.get('/categories');
      setCategories(data);
    } catch (error) {
      console.error(error);
    }
  };

  const handleCreateKb = () => {
    setEditingKb(null);
    setKbForm({
      title: '',
      content: '',
      category_id: '',
      tags: '',
      priority: 10,
    });
    setIsKbDialogOpen(true);
  };

  const handleEditKb = (kb) => {
    setEditingKb(kb);
    setKbForm({
      title: kb.title,
      content: kb.content,
      category_id: kb.category_id || '',
      tags: kb.tags.join(', '),
      priority: kb.priority,
    });
    setIsKbDialogOpen(true);
  };

  const handleSaveKb = async () => {
    try {
      const tagsArray = kbForm.tags.split(',').map((t) => t.trim()).filter((t) => t);
      const payload = {
        title: kbForm.title,
        content: kbForm.content,
        category_id: kbForm.category_id || null,
        tags: tagsArray,
        priority: parseInt(kbForm.priority),
      };

      if (editingKb) {
        await axiosInstance.put(`/knowledge-base/${editingKb.id}`, payload);
        toast.success('تم تحديث المقال');
      } else {
        await axiosInstance.post('/knowledge-base', payload);
        toast.success('تم إنشاء المقال');
      }

      fetchKnowledgeBase();
      setIsKbDialogOpen(false);
    } catch (error) {
      toast.error('حدث خطأ');
    }
  };

  const handleDeleteKb = async (kbId) => {
    if (!window.confirm('هل أنت متأكد من حذف هذا المقال؟')) return;
    
    try {
      await axiosInstance.delete(`/knowledge-base/${kbId}`);
      toast.success('تم حذف المقال');
      fetchKnowledgeBase();
    } catch (error) {
      toast.error('حدث خطأ');
    }
  };

  const handleToggleKb = async (kbId) => {
    try {
      const { data } = await axiosInstance.post(`/knowledge-base/${kbId}/toggle`);
      toast.success(data.is_active ? 'تم تفعيل المقال' : 'تم إلغاء تفعيل المقال');
      fetchKnowledgeBase();
    } catch (error) {
      toast.error('حدث خطأ');
    }
  };

  const handleChangeRole = async (userId, newRole) => {
    try {
      await axiosInstance.post(`/users/${userId}/change-role`, null, {
        params: { role: newRole }
      });
      toast.success('تم تحديث الدور');
      fetchUsers();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'حدث خطأ');
    }
  };

  // Static Pages Functions
  const fetchStaticPages = async () => {
    try {
      const { data } = await axiosInstance.get('/admin/pages');
      setStaticPages(data);
    } catch (error) {
      console.error(error);
    }
  };

  const handleCreateStaticPage = () => {
    setEditingStaticPage(null);
    setStaticPageForm({
      title: '',
      content: '',
      slug: '',
      is_active: true
    });
    setIsStaticPageDialogOpen(true);
  };

  const handleEditStaticPage = (page) => {
    setEditingStaticPage(page);
    setStaticPageForm({
      title: page.title,
      content: page.content,
      slug: page.slug,
      is_active: page.is_published || page.is_active
    });
    setIsStaticPageDialogOpen(true);
  };

  const handleSaveStaticPage = async () => {
    try {
      const payload = {
        title: staticPageForm.title,
        content: staticPageForm.content,
        slug: staticPageForm.slug,
        is_published: staticPageForm.is_active
      };

      if (editingStaticPage) {
        await axiosInstance.put(`/admin/pages/${editingStaticPage.id}`, payload);
        toast.success('تم تحديث الصفحة');
      } else {
        await axiosInstance.post('/admin/pages', payload);
        toast.success('تم إنشاء الصفحة');
      }

      fetchStaticPages();
      setIsStaticPageDialogOpen(false);
    } catch (error) {
      const errorMsg = typeof error.response?.data?.detail === 'string' 
        ? error.response.data.detail 
        : 'حدث خطأ في حفظ الصفحة';
      toast.error(errorMsg);
      console.error('Save error:', error);
    }
  };

  const handleDeleteStaticPage = async (pageId) => {
    if (!window.confirm('هل أنت متأكد من حذف هذه الصفحة؟')) return;
    
    try {
      await axiosInstance.delete(`/admin/pages/${pageId}`);
      toast.success('تم حذف الصفحة');
      fetchStaticPages();
    } catch (error) {
      toast.error('حدث خطأ');
    }
  };

  // Advertisements Management Functions
  const fetchAdvertisements = async () => {
    try {
      const { data } = await axiosInstance.get('/admin/advertisements');
      setAdvertisements(data);
    } catch (error) {
      console.error(error);
      toast.error('حدث خطأ في جلب الإعلانات');
    }
  };

  const handleCreateAd = () => {
    setEditingAd(null);
    setAdForm({
      title: '',
      description: '',
      image_url: '',
      link_url: '',
      position: 'feed',
      banner_size: 'medium',
      category_ids: [],
      show_for: 'all',
      is_paid: false,
      priority: 5,
      start_date: '',
      end_date: ''
    });
    setIsAdDialogOpen(true);
  };

  const handleEditAd = (ad) => {
    setEditingAd(ad);
    setAdForm({
      title: ad.title,
      description: ad.description || '',
      image_url: ad.image_url || '',
      link_url: ad.link_url || '',
      position: ad.position,
      banner_size: ad.banner_size || 'medium',
      category_ids: ad.category_ids || [],
      show_for: ad.show_for || 'all',
      is_paid: ad.is_paid || false,
      priority: ad.priority || 5,
      start_date: ad.start_date ? new Date(ad.start_date).toISOString().split('T')[0] : '',
      end_date: ad.end_date ? new Date(ad.end_date).toISOString().split('T')[0] : ''
    });
    setIsAdDialogOpen(true);
  };

  const handleSaveAd = async () => {
    try {
      const payload = {
        ...adForm,
        start_date: adForm.start_date ? new Date(adForm.start_date).toISOString() : null,
        end_date: adForm.end_date ? new Date(adForm.end_date).toISOString() : null
      };

      if (editingAd) {
        await axiosInstance.patch(`/admin/advertisements/${editingAd.id}`, payload);
        toast.success('تم تحديث الإعلان');
      } else {
        await axiosInstance.post('/admin/advertisements', payload);
        toast.success('تم إنشاء الإعلان');
      }

      fetchAdvertisements();
      setIsAdDialogOpen(false);
    } catch (error) {
      const errorMsg = typeof error.response?.data?.detail === 'string' 
        ? error.response.data.detail 
        : 'حدث خطأ في حفظ الإعلان';
      toast.error(errorMsg);
      console.error('Save error:', error);
    }
  };

  const handleToggleAd = async (adId) => {
    try {
      await axiosInstance.patch(`/admin/advertisements/${adId}/toggle`);
      toast.success('تم تحديث حالة الإعلان');
      fetchAdvertisements();
    } catch (error) {
      toast.error('حدث خطأ');
    }
  };

  const handleDeleteAd = async (adId) => {
    if (!window.confirm('هل أنت متأكد من حذف هذا الإعلان؟')) return;
    
    try {
      await axiosInstance.delete(`/admin/advertisements/${adId}`);
      toast.success('تم حذف الإعلان');
      fetchAdvertisements();
    } catch (error) {
      toast.error('حدث خطأ');
    }
  };

  const handleUploadAdImage = async (file) => {
    try {
      const formData = new FormData();
      formData.append('file', file);
      
      const { data } = await axiosInstance.post('/admin/advertisements/upload-image', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      
      // تحديث image_url في النموذج
      setAdForm({ ...adForm, image_url: data.image_url });
      toast.success('تم رفع الصورة بنجاح');
    } catch (error) {
      const errorMsg = typeof error.response?.data?.detail === 'string' 
        ? error.response.data.detail 
        : 'حدث خطأ في رفع الصورة';
      toast.error(errorMsg);
    }
  };



  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-yellow-50" data-testid="admin-dashboard">
      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="flex items-center gap-3 mb-6">
          <Button
            onClick={() => navigate(-1)}
            data-testid="back-button"
            variant="ghost"
            className="gap-2"
          >
            <ArrowLeft className="w-4 h-4" />
            عودة
          </Button>
          <h1 className="text-3xl font-bold text-[#6b8afc]">لوحة التحكم - مجتمع عادل الأكاديمي</h1>
        </div>

        <Tabs defaultValue="users" className="space-y-6">
          <TabsList className="grid w-full md:w-auto md:inline-grid grid-cols-3 sm:grid-cols-6 gap-2">
            <TabsTrigger value="users" data-testid="tab-users">
              <Users className="w-4 h-4 ml-2" />
              المستخدمون
            </TabsTrigger>
            <TabsTrigger value="posts" data-testid="tab-posts">
              <FileText className="w-4 h-4 ml-2" />
              المنشورات
            </TabsTrigger>
            <TabsTrigger value="ads" data-testid="tab-ads">
              <Megaphone className="w-4 h-4 ml-2" />
              الإعلانات
            </TabsTrigger>
            <TabsTrigger value="knowledge" data-testid="tab-knowledge">
              <BookOpen className="w-4 h-4 ml-2" />
              قاعدة المعرفة
            </TabsTrigger>
            <TabsTrigger value="static-pages" data-testid="tab-static-pages">
              <File className="w-4 h-4 ml-2" />
              الصفحات الثابتة
            </TabsTrigger>
            <TabsTrigger value="settings" data-testid="tab-settings">
              <Settings className="w-4 h-4 ml-2" />
              الإعدادات
            </TabsTrigger>
          </TabsList>

          {/* Users Management */}
          <TabsContent value="users" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>إدارة المستخدمين</CardTitle>
                <CardDescription>موافقة أو رفض أو تعليق المستخدمين</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex gap-2 justify-between items-center">
                  <div className="flex gap-2">
                    <Input
                      data-testid="search-email-input"
                      placeholder="بحث بالبريد الإلكتروني"
                      value={searchEmail}
                      onChange={(e) => setSearchEmail(e.target.value)}
                      className="max-w-xs"
                    />
                    <Button
                      onClick={() => fetchUsers('pending')}
                      data-testid="filter-pending-btn"
                      variant="outline"
                    >
                      بانتظار الموافقة
                    </Button>
                    <Button
                      onClick={() => fetchUsers()}
                      data-testid="filter-all-btn"
                      variant="outline"
                    >
                      الكل
                    </Button>
                  </div>
                  
                  <Button
                    onClick={() => setIsCreateUserDialogOpen(true)}
                    data-testid="create-user-btn"
                    className="gap-2 bg-[#6b8afc] hover:bg-[#5a7aec] text-white"
                  >
                    <Plus className="w-4 h-4" />
                    إضافة مستخدم
                  </Button>
                </div>

                <div className="border rounded-lg overflow-hidden">
                  <table className="w-full">
                    <thead className="bg-gray-50">
                      <tr>
                        <th className="px-4 py-3 text-right text-sm font-semibold">البريد</th>
                        <th className="px-4 py-3 text-right text-sm font-semibold">الاسم</th>
                        <th className="px-4 py-3 text-right text-sm font-semibold">الدور</th>
                        <th className="px-4 py-3 text-right text-sm font-semibold">الحالة</th>
                        <th className="px-4 py-3 text-right text-sm font-semibold">الإجراءات</th>
                      </tr>
                    </thead>
                    <tbody>
                      {filteredUsers.map((u) => (
                        <tr key={u.id} className="border-t" data-testid={`user-row-${u.id}`}>
                          <td className="px-4 py-3 text-sm">{u.email}</td>
                          <td className="px-4 py-3 text-sm">{u.name || '-'}</td>
                          <td className="px-4 py-3 text-sm">
                            <Select
                              value={u.role}
                              onValueChange={(value) => handleChangeRole(u.id, value)}
                              disabled={u.id === user.id}
                            >
                              <SelectTrigger className="w-32" data-testid={`role-select-${u.id}`}>
                                <SelectValue />
                              </SelectTrigger>
                              <SelectContent>
                                <SelectItem value="member">عضو</SelectItem>
                                <SelectItem value="moderator">مراقب</SelectItem>
                                <SelectItem value="admin">مشرف</SelectItem>
                              </SelectContent>
                            </Select>
                          </td>
                          <td className="px-4 py-3 text-sm">
                            <span
                              className={`px-2 py-1 rounded-full text-xs ${
                                u.approval_status === 'approved'
                                  ? 'bg-green-100 text-green-800'
                                  : u.approval_status === 'pending'
                                  ? 'bg-yellow-100 text-yellow-800'
                                  : u.approval_status === 'suspended'
                                  ? 'bg-orange-100 text-orange-800'
                                  : 'bg-red-100 text-red-800'
                              }`}
                            >
                              {u.approval_status}
                            </span>
                          </td>
                          <td className="px-4 py-3">
                            <div className="flex gap-2">
                              {u.approval_status === 'pending' && (
                                <>
                                  <Button
                                    onClick={() => handleApprove(u.id)}
                                    data-testid={`approve-${u.id}`}
                                    size="sm"
                                    variant="default"
                                    className="bg-green-600 hover:bg-green-700 text-white"
                                  >
                                    موافقة
                                  </Button>
                                  <Button
                                    onClick={() => handleReject(u.id)}
                                    data-testid={`reject-${u.id}`}
                                    size="sm"
                                    variant="destructive"
                                  >
                                    رفض
                                  </Button>
                                </>
                              )}
                              {u.approval_status === 'approved' && (
                                <Button
                                  onClick={() => handleSuspend(u.id)}
                                  data-testid={`suspend-${u.id}`}
                                  size="sm"
                                  variant="outline"
                                  className="text-orange-600"
                                >
                                  تعليق
                                </Button>
                              )}
                              {u.approval_status === 'suspended' && (
                                <Button
                                  onClick={() => handleUnsuspend(u.id)}
                                  data-testid={`unsuspend-${u.id}`}
                                  size="sm"
                                  variant="default"
                                >
                                  إلغاء التعليق
                                </Button>
                              )}
                              <Button
                                onClick={() => openResetPasswordDialog(u.id, u.email)}
                                data-testid={`reset-password-${u.id}`}
                                size="sm"
                                variant="outline"
                                className="gap-1"
                                title="إعادة تعيين كلمة المرور"
                              >
                                <Power className="w-3 h-3" />
                                كلمة المرور
                              </Button>
                            </div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Posts Management Tab */}
          <TabsContent value="posts" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>إدارة المنشورات</CardTitle>
                <CardDescription>عرض وحذف المنشورات</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="overflow-x-auto">
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="border-b">
                        <th className="text-right py-2 px-4">العنوان</th>
                        <th className="text-right py-2 px-4">الكاتب</th>
                        <th className="text-right py-2 px-4">التاريخ</th>
                        <th className="text-right py-2 px-4">المشاهدات</th>
                        <th className="text-right py-2 px-4">التعليقات</th>
                        <th className="text-right py-2 px-4">الإجراءات</th>
                      </tr>
                    </thead>
                    <tbody>
                      {posts.length === 0 ? (
                        <tr>
                          <td colSpan="6" className="text-center py-8 text-gray-500">
                            لا توجد منشورات
                          </td>
                        </tr>
                      ) : (
                        posts.map((post) => (
                          <tr key={post.id} className="border-b hover:bg-gray-50">
                            <td className="py-3 px-4">
                              <button
                                onClick={() => navigate(`/post/${post.id}`)}
                                className="text-blue-600 hover:underline text-right"
                              >
                                {post.title || 'بدون عنوان'}
                              </button>
                            </td>
                            <td className="py-3 px-4">{post.author_email || 'غير معروف'}</td>
                            <td className="py-3 px-4">
                              {new Date(post.created_at).toLocaleDateString('ar-EG')}
                            </td>
                            <td className="py-3 px-4">{post.views_count || 0}</td>
                            <td className="py-3 px-4">{post.comments_count || 0}</td>
                            <td className="py-3 px-4">
                              <div className="flex gap-2">
                                <Button
                                  onClick={() => handlePinPost(post.id, post.is_pinned)}
                                  variant="outline"
                                  size="sm"
                                  className="gap-2"
                                  data-testid={`pin-post-${post.id}`}
                                >
                                  {post.is_pinned ? (
                                    <>
                                      <Trash2 className="w-4 h-4" />
                                      إلغاء
                                    </>
                                  ) : (
                                    <>
                                      📌
                                      تثبيت
                                    </>
                                  )}
                                </Button>
                                <Button
                                  onClick={() => handleDeletePost(post.id)}
                                  variant="destructive"
                                  size="sm"
                                  className="gap-2"
                                  data-testid={`delete-post-${post.id}`}
                                >
                                  <Trash2 className="w-4 h-4" />
                                  حذف
                                </Button>
                              </div>
                            </td>
                          </tr>
                        ))
                      )}
                    </tbody>
                  </table>
                </div>
              </CardContent>
            </Card>
          </TabsContent>


          {/* Advertisements Management Tab */}
          <TabsContent value="ads" className="space-y-4">
            <Card>
              <CardHeader>
                <div className="flex justify-between items-center">
                  <div>
                    <CardTitle>إدارة الإعلانات</CardTitle>
                    <CardDescription>إنشاء وإدارة الإعلانات المعروضة في الموقع</CardDescription>
                  </div>
                  <Dialog open={isAdDialogOpen} onOpenChange={setIsAdDialogOpen}>
                    <DialogTrigger asChild>
                      <Button
                        onClick={handleCreateAd}
                        className="gap-2 bg-[#6b8afc] hover:bg-[#5a7aec] text-white"
                      >
                        <Plus className="w-4 h-4" />
                        إعلان جديد
                      </Button>
                    </DialogTrigger>
                    <DialogContent className="max-w-3xl max-h-[80vh] overflow-y-auto">
                      <DialogHeader>
                        <DialogTitle>{editingAd ? 'تعديل الإعلان' : 'إعلان جديد'}</DialogTitle>
                        <DialogDescription>
                          {editingAd ? 'تعديل بيانات الإعلان' : 'إضافة إعلان جديد للموقع'}
                        </DialogDescription>
                      </DialogHeader>
                      
                      <div className="space-y-4 mt-4">
                        <div className="space-y-2">
                          <Label>العنوان *</Label>
                          <Input
                            value={adForm.title}
                            onChange={(e) => setAdForm({ ...adForm, title: e.target.value })}
                            placeholder="عنوان الإعلان"
                          />
                        </div>

                        <div className="space-y-2">
                          <Label>الوصف</Label>
                          <Textarea
                            value={adForm.description}
                            onChange={(e) => setAdForm({ ...adForm, description: e.target.value })}
                            placeholder="وصف الإعلان (اختياري)"
                            rows={3}
                          />
                        </div>

                        <div className="space-y-2">
                          <Label>صورة البنر</Label>
                          <div className="space-y-2">
                            {/* زر رفع الصورة */}
                            <div className="flex gap-2">
                              <input
                                type="file"
                                accept="image/*"
                                onChange={(e) => {
                                  const file = e.target.files[0];
                                  if (file) handleUploadAdImage(file);
                                }}
                                className="hidden"
                                id="ad-image-upload"
                              />
                              <label
                                htmlFor="ad-image-upload"
                                className="flex-1 cursor-pointer inline-flex items-center justify-center gap-2 px-4 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600 transition-colors"
                              >
                                <ImageIcon className="w-4 h-4" />
                                رفع صورة
                              </label>
                              <span className="text-xs text-gray-500 flex items-center">أو</span>
                            </div>
                            
                            {/* حقل رابط الصورة */}
                            <Input
                              value={adForm.image_url}
                              onChange={(e) => setAdForm({ ...adForm, image_url: e.target.value })}
                              placeholder="https://example.com/image.jpg"
                            />
                            
                            {/* معاينة الصورة */}
                            {adForm.image_url && (
                              <div className="relative w-full h-32 bg-gray-100 rounded-lg overflow-hidden">
                                <img
                                  src={adForm.image_url.startsWith('/') ? `${process.env.REACT_APP_BACKEND_URL}${adForm.image_url}` : adForm.image_url}
                                  alt="معاينة"
                                  className="w-full h-full object-cover"
                                  onError={(e) => {
                                    e.target.src = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNDAwIiBoZWlnaHQ9IjIwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iNDAwIiBoZWlnaHQ9IjIwMCIgZmlsbD0iI2VlZSIvPjx0ZXh0IHg9IjUwJSIgeT0iNTAlIiBmb250LXNpemU9IjE4IiBmaWxsPSIjOTk5IiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBkeT0iLjNlbSI+2LXZiNix2Kkg2LrZitixINmF2KrYp9it2Kk8L3RleHQ+PC9zdmc+';
                                  }}
                                />
                              </div>
                            )}
                            
                            {/* المقاسات المقترحة */}
                            <div className="bg-blue-50 border border-blue-200 rounded-lg p-3 text-xs">
                              <p className="font-semibold text-blue-900 mb-1">📐 المقاسات المناسبة للبنرات:</p>
                              <ul className="text-blue-800 space-y-1">
                                <li>• <strong>كبير:</strong> 1200x300 بكسل (أعلى الصفحة)</li>
                                <li>• <strong>متوسط:</strong> 728x200 بكسل (في التغذية)</li>
                                <li>• <strong>صغير:</strong> 320x100 بكسل (الشريط الجانبي)</li>
                              </ul>
                              <p className="text-blue-700 mt-2">💡 الحد الأقصى لحجم الملف: 15MB</p>
                            </div>
                          </div>
                        </div>

                        <div className="space-y-2">
                          <Label>رابط الوجهة</Label>
                          <Input
                            value={adForm.link_url}
                            onChange={(e) => setAdForm({ ...adForm, link_url: e.target.value })}
                            placeholder="https://example.com"
                          />
                        </div>

                        <div className="grid grid-cols-2 gap-4">
                          <div className="space-y-2">
                            <Label>موضع الإعلان</Label>
                            <Select value={adForm.position} onValueChange={(value) => setAdForm({ ...adForm, position: value })}>
                              <SelectTrigger>
                                <SelectValue />
                              </SelectTrigger>
                              <SelectContent>
                                <SelectItem value="top">أعلى الصفحة</SelectItem>
                                <SelectItem value="feed">في التغذية</SelectItem>
                                <SelectItem value="sidebar">الشريط الجانبي</SelectItem>
                              </SelectContent>
                            </Select>
                          </div>

                          <div className="space-y-2">
                            <Label>حجم البنر</Label>
                            <Select value={adForm.banner_size} onValueChange={(value) => setAdForm({ ...adForm, banner_size: value })}>
                              <SelectTrigger>
                                <SelectValue />
                              </SelectTrigger>
                              <SelectContent>
                                <SelectItem value="small">صغير</SelectItem>
                                <SelectItem value="medium">متوسط</SelectItem>
                                <SelectItem value="large">كبير</SelectItem>
                              </SelectContent>
                            </Select>
                          </div>
                        </div>

                        <div className="space-y-2">
                          <Label>عرض للمستخدمين</Label>
                          <Select value={adForm.show_for} onValueChange={(value) => setAdForm({ ...adForm, show_for: value })}>
                            <SelectTrigger>
                              <SelectValue />
                            </SelectTrigger>
                            <SelectContent>
                              <SelectItem value="all">الجميع</SelectItem>
                              <SelectItem value="visitors">الزوار فقط</SelectItem>
                              <SelectItem value="members">الأعضاء فقط</SelectItem>
                            </SelectContent>
                          </Select>
                        </div>

                        <div className="space-y-2">
                          <Label>الأقسام المستهدفة</Label>
                          <div className="grid grid-cols-2 gap-2 p-4 border rounded-lg bg-gray-50">
                            <div className="flex items-center space-x-2 space-x-reverse">
                              <input
                                type="checkbox"
                                id="all-categories"
                                checked={adForm.category_ids.length === 0}
                                onChange={(e) => {
                                  if (e.target.checked) {
                                    setAdForm({ ...adForm, category_ids: [] });
                                  }
                                }}
                                className="w-4 h-4"
                              />
                              <label htmlFor="all-categories" className="text-sm font-medium">
                                جميع الأقسام
                              </label>
                            </div>
                            {categories.map((cat) => (
                              <div key={cat.id} className="flex items-center space-x-2 space-x-reverse">
                                <input
                                  type="checkbox"
                                  id={`cat-${cat.id}`}
                                  checked={adForm.category_ids.includes(cat.id)}
                                  onChange={(e) => {
                                    if (e.target.checked) {
                                      setAdForm({ ...adForm, category_ids: [...adForm.category_ids, cat.id] });
                                    } else {
                                      setAdForm({ ...adForm, category_ids: adForm.category_ids.filter(id => id !== cat.id) });
                                    }
                                  }}
                                  className="w-4 h-4"
                                />
                                <label htmlFor={`cat-${cat.id}`} className="text-sm">
                                  {CATEGORY_LABELS[cat.name] || cat.name}
                                </label>
                              </div>
                            ))}
                          </div>
                        </div>

                        <div className="space-y-3 p-4 border rounded-lg bg-gradient-to-br from-green-50 to-blue-50">
                          <div className="flex items-center gap-2 text-sm font-semibold text-gray-700">
                            <Calendar className="w-5 h-5 text-green-600" />
                            <span>جدولة الإعلان (اختياري)</span>
                          </div>
                          
                          <div className="grid grid-cols-2 gap-4">
                            <div className="space-y-2">
                              <Label className="text-sm flex items-center gap-2">
                                <span className="text-green-600">🟢</span>
                                تاريخ البداية
                              </Label>
                              <Input
                                type="datetime-local"
                                value={adForm.start_date}
                                onChange={(e) => setAdForm({ ...adForm, start_date: e.target.value })}
                                className="bg-white"
                              />
                              <p className="text-xs text-gray-500">
                                {adForm.start_date ? `يبدأ: ${new Date(adForm.start_date).toLocaleDateString('ar-EG', { weekday: 'short', year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })}` : 'يبدأ فوراً'}
                              </p>
                            </div>

                            <div className="space-y-2">
                              <Label className="text-sm flex items-center gap-2">
                                <span className="text-red-600">🔴</span>
                                تاريخ النهاية
                              </Label>
                              <Input
                                type="datetime-local"
                                value={adForm.end_date}
                                onChange={(e) => setAdForm({ ...adForm, end_date: e.target.value })}
                                className="bg-white"
                              />
                              <p className="text-xs text-gray-500">
                                {adForm.end_date ? `ينتهي: ${new Date(adForm.end_date).toLocaleDateString('ar-EG', { weekday: 'short', year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })}` : 'بدون نهاية'}
                              </p>
                            </div>
                          </div>
                          
                          {adForm.start_date && adForm.end_date && (
                            <div className="bg-white p-2 rounded border border-blue-200 text-sm">
                              <span className="font-semibold text-blue-700">⏱️ المدة:</span>
                              <span className="text-gray-700 mr-2">
                                {Math.ceil((new Date(adForm.end_date) - new Date(adForm.start_date)) / (1000 * 60 * 60 * 24))} يوم
                              </span>
                            </div>
                          )}
                        </div>

                        <div className="grid grid-cols-2 gap-4">
                          <div className="space-y-2">
                            <Label>الأولوية (1-10)</Label>
                            <Input
                              type="number"
                              min="1"
                              max="10"
                              value={adForm.priority}
                              onChange={(e) => setAdForm({ ...adForm, priority: parseInt(e.target.value) || 5 })}
                            />
                          </div>

                          <div className="flex items-center space-x-2 space-x-reverse pt-8">
                            <input
                              type="checkbox"
                              id="is-paid"
                              checked={adForm.is_paid}
                              onChange={(e) => setAdForm({ ...adForm, is_paid: e.target.checked })}
                              className="w-4 h-4"
                            />
                            <label htmlFor="is-paid" className="text-sm font-medium">
                              إعلان مدفوع
                            </label>
                          </div>
                        </div>
                      </div>

                      <DialogFooter>
                        <Button variant="outline" onClick={() => setIsAdDialogOpen(false)}>
                          إلغاء
                        </Button>
                        <Button 
                          onClick={handleSaveAd}
                          className="bg-[#6b8afc] hover:bg-[#5a7aec]"
                        >
                          {editingAd ? 'تحديث' : 'إنشاء'}
                        </Button>
                      </DialogFooter>
                    </DialogContent>
                  </Dialog>
                </div>
              </CardHeader>
              <CardContent>
                <div className="overflow-x-auto">
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="border-b">
                        <th className="text-right py-2 px-4">الصورة</th>
                        <th className="text-right py-2 px-4">العنوان</th>
                        <th className="text-right py-2 px-4">الموضع</th>
                        <th className="text-right py-2 px-4">الحجم</th>
                        <th className="text-right py-2 px-4">المستهدفون</th>
                        <th className="text-right py-2 px-4">الحالة</th>
                        <th className="text-right py-2 px-4">الإجراءات</th>
                      </tr>
                    </thead>
                    <tbody>
                      {advertisements.length === 0 ? (
                        <tr>
                          <td colSpan="7" className="text-center py-8 text-gray-500">
                            لا توجد إعلانات
                          </td>
                        </tr>
                      ) : (
                        advertisements.map((ad) => (
                          <tr key={ad.id} className="border-b hover:bg-gray-50">
                            <td className="py-3 px-4">
                              {ad.image_url ? (
                                <img src={ad.image_url} alt={ad.title} className="w-16 h-10 object-cover rounded" />
                              ) : (
                                <div className="w-16 h-10 bg-gray-200 rounded flex items-center justify-center">
                                  <ImageIcon className="w-6 h-6 text-gray-400" />
                                </div>
                              )}
                            </td>
                            <td className="py-3 px-4 max-w-xs">
                              <div className="font-medium truncate">{ad.title}</div>
                              <div className="text-xs text-gray-500 truncate">{ad.description}</div>
                            </td>
                            <td className="py-3 px-4">
                              <span className="text-xs px-2 py-1 bg-blue-100 text-blue-700 rounded">
                                {ad.position === 'top' ? 'أعلى' : ad.position === 'feed' ? 'تغذية' : 'جانبي'}
                              </span>
                            </td>
                            <td className="py-3 px-4">
                              <span className="text-xs px-2 py-1 bg-purple-100 text-purple-700 rounded">
                                {ad.banner_size === 'small' ? 'صغير' : ad.banner_size === 'large' ? 'كبير' : 'متوسط'}
                              </span>
                            </td>
                            <td className="py-3 px-4">
                              <span className="text-xs">
                                {ad.show_for === 'all' ? 'الجميع' : ad.show_for === 'visitors' ? 'زوار' : 'أعضاء'}
                              </span>
                            </td>
                            <td className="py-3 px-4">
                              <span className={`text-xs px-2 py-1 rounded ${ad.is_active ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-700'}`}>
                                {ad.is_active ? 'نشط' : 'معطل'}
                              </span>
                            </td>
                            <td className="py-3 px-4">
                              <div className="flex gap-2">
                                <Button
                                  onClick={() => handleToggleAd(ad.id)}
                                  variant="outline"
                                  size="sm"
                                  className="gap-2"
                                >
                                  <Power className="w-4 h-4" />
                                  {ad.is_active ? 'تعطيل' : 'تفعيل'}
                                </Button>
                                <Button
                                  onClick={() => handleEditAd(ad)}
                                  variant="outline"
                                  size="sm"
                                  className="gap-2"
                                >
                                  <Edit className="w-4 h-4" />
                                  تعديل
                                </Button>
                                <Button
                                  onClick={() => handleDeleteAd(ad.id)}
                                  variant="destructive"
                                  size="sm"
                                  className="gap-2"
                                >
                                  <Trash2 className="w-4 h-4" />
                                  حذف
                                </Button>
                              </div>
                            </td>
                          </tr>
                        ))
                      )}
                    </tbody>
                  </table>
                </div>
              </CardContent>
            </Card>
          </TabsContent>


          {/* Knowledge Base Tab */}
          <TabsContent value="knowledge" className="space-y-4">
            <Card>
              <CardHeader>
                <div className="flex justify-between items-center">
                  <div>
                    <CardTitle>قاعدة المعرفة</CardTitle>
                    <CardDescription>دَرِّب الذكاء الاصطناعي على الرد بمحتوى مخصص</CardDescription>
                  </div>
                  <Dialog open={isKbDialogOpen} onOpenChange={setIsKbDialogOpen}>
                    <DialogTrigger asChild>
                      <Button
                        onClick={handleCreateKb}
                        data-testid="create-kb-btn"
                        className="gap-2 bg-[#6b8afc] hover:bg-[#5a7aec] text-white"
                      >
                        <Plus className="w-4 h-4" />
                        مقال جديد
                      </Button>
                    </DialogTrigger>
                    <DialogContent className="max-w-3xl max-h-[80vh] overflow-y-auto">
                      <DialogHeader>
                        <DialogTitle>{editingKb ? 'تعديل المقال' : 'مقال جديد'}</DialogTitle>
                        <DialogDescription>
                          أضف محتوى معرفي لتدريب المساعد الذكي على الرد بشكل دقيق
                        </DialogDescription>
                      </DialogHeader>
                      <div className="space-y-4 py-4">
                        <div>
                          <Label htmlFor="kb-title">العنوان *</Label>
                          <Input
                            id="kb-title"
                            data-testid="kb-title-input"
                            value={kbForm.title}
                            onChange={(e) => setKbForm({ ...kbForm, title: e.target.value })}
                            placeholder="مثال: كيف تبدأ في التجارة الإلكترونية"
                            className="mt-2"
                          />
                        </div>

                        <div>
                          <Label htmlFor="kb-content">المحتوى (Markdown) *</Label>
                          <Textarea
                            id="kb-content"
                            data-testid="kb-content-input"
                            value={kbForm.content}
                            onChange={(e) => setKbForm({ ...kbForm, content: e.target.value })}
                            placeholder="اكتب المحتوى بصيغة Markdown..."
                            rows={10}
                            className="mt-2"
                          />
                        </div>

                        <div>
                          <Label htmlFor="kb-category">الفئة</Label>
                          <Select
                            value={kbForm.category_id || "none"}
                            onValueChange={(value) => setKbForm({ ...kbForm, category_id: value === "none" ? "" : value })}
                          >
                            <SelectTrigger className="mt-2" data-testid="kb-category-select">
                              <SelectValue placeholder="اختر فئة" />
                            </SelectTrigger>
                            <SelectContent>
                              <SelectItem value="none">بدون فئة</SelectItem>
                              {categories.map((cat) => (
                                <SelectItem key={cat.id} value={cat.id}>
                                  {CATEGORY_LABELS[cat.name] || cat.name}
                                </SelectItem>
                              ))}
                            </SelectContent>
                          </Select>
                        </div>

                        <div>
                          <Label htmlFor="kb-tags">الوسوم</Label>
                          <Input
                            id="kb-tags"
                            data-testid="kb-tags-input"
                            value={kbForm.tags}
                            onChange={(e) => setKbForm({ ...kbForm, tags: e.target.value })}
                            placeholder="وسم1, وسم2, وسم3"
                            className="mt-2"
                          />
                        </div>

                        <div>
                          <Label htmlFor="kb-priority">الأولوية (أعلى = يظهر أولاً)</Label>
                          <Input
                            id="kb-priority"
                            data-testid="kb-priority-input"
                            type="number"
                            value={kbForm.priority}
                            onChange={(e) => setKbForm({ ...kbForm, priority: e.target.value })}
                            min="0"
                            max="100"
                            className="mt-2"
                          />
                          <p className="text-xs text-gray-500 mt-1">
                            القيمة الافتراضية: 10 (المنشورات = 0)
                          </p>
                        </div>
                      </div>
                      <DialogFooter>
                        <Button variant="outline" onClick={() => setIsKbDialogOpen(false)}>
                          إلغاء
                        </Button>
                        <Button
                          onClick={handleSaveKb}
                          data-testid="save-kb-btn"
                          className="bg-[#6b8afc] hover:bg-[#5a7aec] text-white"
                        >
                          حفظ
                        </Button>
                      </DialogFooter>
                    </DialogContent>
                  </Dialog>
                </div>
              </CardHeader>
              <CardContent>
                {knowledgeBase.length === 0 ? (
                  <div className="text-center py-12 text-gray-500">
                    <BookOpen className="w-12 h-12 mx-auto mb-3 text-gray-300" />
                    <p>لا توجد مقالات في قاعدة المعرفة</p>
                    <p className="text-sm mt-2">ابدأ بإضافة محتوى لتدريب المساعد الذكي</p>
                  </div>
                ) : (
                  <div className="space-y-4">
                    {knowledgeBase.map((kb) => (
                      <Card key={kb.id} className={!kb.is_active ? 'opacity-50' : ''} data-testid={`kb-${kb.id}`}>
                        <CardContent className="py-4">
                          <div className="flex justify-between items-start">
                            <div className="flex-1">
                              <div className="flex items-center gap-3 mb-2">
                                <h3 className="text-lg font-semibold">{kb.title}</h3>
                                <span className="text-xs bg-blue-100 text-blue-800 px-2 py-1 rounded">
                                  أولوية: {kb.priority}
                                </span>
                                {!kb.is_active && (
                                  <span className="text-xs bg-gray-100 text-gray-600 px-2 py-1 rounded">
                                    غير مفعّل
                                  </span>
                                )}
                              </div>
                              <p className="text-sm text-gray-600 line-clamp-2">{kb.content.substring(0, 150)}...</p>
                              {kb.tags.length > 0 && (
                                <div className="flex gap-2 mt-3">
                                  {kb.tags.map((tag, idx) => (
                                    <span key={idx} className="text-xs bg-gray-100 px-2 py-1 rounded">
                                      {tag}
                                    </span>
                                  ))}
                                </div>
                              )}
                            </div>
                            <div className="flex gap-2 mr-4">
                              <Button
                                variant="ghost"
                                size="sm"
                                onClick={() => handleToggleKb(kb.id)}
                                data-testid={`toggle-kb-${kb.id}`}
                              >
                                <Power className={`w-4 h-4 ${kb.is_active ? 'text-green-600' : 'text-gray-400'}`} />
                              </Button>
                              <Button
                                variant="ghost"
                                size="sm"
                                onClick={() => handleEditKb(kb)}
                                data-testid={`edit-kb-${kb.id}`}
                              >
                                <Edit className="w-4 h-4 text-blue-600" />
                              </Button>
                              <Button
                                variant="ghost"
                                size="sm"
                                onClick={() => handleDeleteKb(kb.id)}
                                data-testid={`delete-kb-${kb.id}`}
                              >
                                <Trash2 className="w-4 h-4 text-red-600" />
                              </Button>
                            </div>
                          </div>
                        </CardContent>
                      </Card>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          {/* Static Pages Tab */}
          <TabsContent value="static-pages" className="space-y-4">
            <Card>
              <CardHeader>
                <div className="flex justify-between items-center">
                  <div>
                    <CardTitle>الصفحات الثابتة</CardTitle>
                    <CardDescription>إدارة صفحات الموقع الثابتة مثل سياسة الخصوصية وشروط الاستخدام</CardDescription>
                  </div>
                  <Dialog open={isStaticPageDialogOpen} onOpenChange={setIsStaticPageDialogOpen}>
                    <DialogTrigger asChild>
                      <Button
                        onClick={handleCreateStaticPage}
                        data-testid="create-static-page-btn"
                        className="gap-2 bg-[#6b8afc] hover:bg-[#5a7aec] text-white"
                      >
                        <Plus className="w-4 h-4" />
                        صفحة جديدة
                      </Button>
                    </DialogTrigger>
                    <DialogContent className="max-w-4xl max-h-[80vh] overflow-y-auto">
                      <DialogHeader>
                        <DialogTitle>{editingStaticPage ? 'تعديل الصفحة' : 'صفحة جديدة'}</DialogTitle>
                        <DialogDescription>
                          إنشاء أو تعديل صفحة ثابتة في الموقع
                        </DialogDescription>
                      </DialogHeader>
                      <div className="space-y-4 py-4">
                        <div>
                          <Label htmlFor="static-page-title">عنوان الصفحة *</Label>
                          <Input
                            id="static-page-title"
                            data-testid="static-page-title-input"
                            value={staticPageForm.title}
                            onChange={(e) => setStaticPageForm({ ...staticPageForm, title: e.target.value })}
                            placeholder="مثال: سياسة الخصوصية"
                            className="mt-2"
                          />
                        </div>

                        <div>
                          <Label htmlFor="static-page-slug">الرابط (Slug) *</Label>
                          <Input
                            id="static-page-slug"
                            data-testid="static-page-slug-input"
                            value={staticPageForm.slug}
                            onChange={(e) => setStaticPageForm({ ...staticPageForm, slug: e.target.value })}
                            placeholder="مثال: privacy-policy"
                            className="mt-2"
                          />
                          <p className="text-xs text-gray-500 mt-1">
                            سيكون الرابط: /page/{staticPageForm.slug}
                          </p>
                        </div>

                        <div>
                          <Label htmlFor="static-page-content">المحتوى (Markdown) *</Label>
                          <Textarea
                            id="static-page-content"
                            data-testid="static-page-content-input"
                            value={staticPageForm.content}
                            onChange={(e) => setStaticPageForm({ ...staticPageForm, content: e.target.value })}
                            placeholder="اكتب محتوى الصفحة بصيغة Markdown..."
                            rows={15}
                            className="mt-2"
                          />
                        </div>

                        <div className="flex items-center space-x-2">
                          <Switch
                            id="static-page-active"
                            checked={staticPageForm.is_active}
                            onCheckedChange={(checked) => setStaticPageForm({ ...staticPageForm, is_active: checked })}
                          />
                          <Label htmlFor="static-page-active">صفحة مفعلة</Label>
                        </div>
                      </div>
                      <DialogFooter>
                        <Button variant="outline" onClick={() => setIsStaticPageDialogOpen(false)}>
                          إلغاء
                        </Button>
                        <Button
                          onClick={handleSaveStaticPage}
                          data-testid="save-static-page-btn"
                          className="bg-[#6b8afc] hover:bg-[#5a7aec] text-white"
                        >
                          حفظ
                        </Button>
                      </DialogFooter>
                    </DialogContent>
                  </Dialog>
                </div>
              </CardHeader>
              <CardContent>
                {staticPages.length === 0 ? (
                  <div className="text-center py-12 text-gray-500">
                    <File className="w-12 h-12 mx-auto mb-3 text-gray-300" />
                    <p>لا توجد صفحات ثابتة</p>
                    <p className="text-sm mt-2">ابدأ بإضافة صفحات مثل سياسة الخصوصية وشروط الاستخدام</p>
                  </div>
                ) : (
                  <div className="space-y-4">
                    {staticPages.map((page) => (
                      <Card key={page.id} className={!page.is_published ? 'opacity-50' : ''} data-testid={`static-page-${page.id}`}>
                        <CardContent className="py-4">
                          <div className="flex justify-between items-start">
                            <div className="flex-1">
                              <div className="flex items-center gap-3 mb-2">
                                <h3 className="text-lg font-semibold">{page.title}</h3>
                                <span className="text-xs bg-blue-100 text-blue-800 px-2 py-1 rounded">
                                  /{page.slug}
                                </span>
                                {!page.is_published && (
                                  <span className="text-xs bg-gray-100 text-gray-600 px-2 py-1 rounded">
                                    غير مفعّل
                                  </span>
                                )}
                              </div>
                              <p className="text-sm text-gray-600 line-clamp-2">{page.content.substring(0, 150)}...</p>
                              <p className="text-xs text-gray-400 mt-2">
                                آخر تحديث: {new Date(page.updated_at).toLocaleDateString('ar-EG')}
                              </p>
                            </div>
                            <div className="flex gap-2 mr-4">
                              <Button
                                variant="ghost"
                                size="sm"
                                onClick={() => window.open(`/page/${page.slug}`, '_blank')}
                                title="معاينة"
                                className="text-[#6b8afc]"
                              >
                                <FileText className="w-4 h-4" />
                              </Button>
                              <Button
                                variant="ghost"
                                size="sm"
                                onClick={() => handleEditStaticPage(page)}
                                data-testid={`edit-static-page-${page.id}`}
                              >
                                <Edit className="w-4 h-4 text-blue-600" />
                              </Button>
                              <Button
                                variant="ghost"
                                size="sm"
                                onClick={() => handleDeleteStaticPage(page.id)}
                                data-testid={`delete-static-page-${page.id}`}
                              >
                                <Trash2 className="w-4 h-4 text-red-600" />
                              </Button>
                            </div>
                          </div>
                        </CardContent>
                      </Card>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          {/* Settings */}
          <TabsContent value="settings" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>إعدادات المنصة</CardTitle>
                <CardDescription>تحكم في إعدادات المجتمع</CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="flex items-center justify-between">
                  <div className="space-y-1">
                    <Label htmlFor="auto-approve">موافقة تلقائية على المستخدمين الجدد</Label>
                    <p className="text-sm text-gray-500">
                      تفعيل هذا الخيار يمنح الصلاحيات فورًا للأعضاء الجدد
                    </p>
                  </div>
                  <Switch
                    id="auto-approve"
                    data-testid="auto-approve-toggle"
                    checked={settings.auto_approve_new_users}
                    onCheckedChange={(checked) =>
                      setSettings({ ...settings, auto_approve_new_users: checked })
                    }
                  />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="onboarding-message">رسالة الترحيب</Label>
                  <Input
                    id="onboarding-message"
                    data-testid="onboarding-message-input"
                    value={settings.onboarding_message}
                    onChange={(e) =>
                      setSettings({ ...settings, onboarding_message: e.target.value })
                    }
                    placeholder="مرحبًا بك في مجتمعنا"
                  />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="ai-system-prompt">تعليمات المساعد الذكي (System Prompt)</Label>
                  <Textarea
                    id="ai-system-prompt"
                    data-testid="ai-system-prompt-input"
                    value={settings.ai_system_prompt || ''}
                    onChange={(e) =>
                      setSettings({ ...settings, ai_system_prompt: e.target.value })
                    }
                    placeholder="اكتب التعليمات المخصصة للمساعد الذكي هنا... (اتركه فارغاً لاستخدام التعليمات الافتراضية)"
                    rows={6}
                    className="resize-none"
                  />
                  <p className="text-sm text-gray-500">
                    هذه التعليمات ستحدد كيفية تصرف المساعد الذكي وأسلوب إجاباته. سيتم إضافة قاعدة المعرفة تلقائياً.
                  </p>
                </div>

                <div className="border-t pt-6 mt-6">
                  <h3 className="text-lg font-semibold mb-4">🎯 شريط الإعلانات</h3>
                  
                  <div className="flex items-center justify-between mb-4">
                    <div className="space-y-1">
                      <Label htmlFor="announcement-enabled">تفعيل شريط الإعلانات</Label>
                      <p className="text-sm text-gray-500">
                        عرض شريط إعلان متحرك في أعلى جميع الصفحات
                      </p>
                    </div>
                    <Switch
                      id="announcement-enabled"
                      checked={settings.announcement_enabled}
                      onCheckedChange={(checked) =>
                        setSettings({ ...settings, announcement_enabled: checked })
                      }
                    />
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="announcement-text">نص الإعلان</Label>
                    <Input
                      id="announcement-text"
                      value={settings.announcement_text || ''}
                      onChange={(e) =>
                        setSettings({ ...settings, announcement_text: e.target.value })
                      }
                      placeholder="مثال: 🎉 خصم 50% على جميع الدورات - استخدم كود: SAVE50"
                      disabled={!settings.announcement_enabled}
                    />
                    <p className="text-sm text-gray-500">
                      سيظهر هذا النص متحركاً في شريط الإعلانات. يمكنك استخدام الإيموجي ✨
                    </p>
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="announcement-color">لون الخلفية</Label>
                    <div className="flex gap-3 items-center">
                      <input
                        type="color"
                        id="announcement-color"
                        value={settings.announcement_color || '#6b8afc'}
                        onChange={(e) =>
                          setSettings({ ...settings, announcement_color: e.target.value })
                        }
                        className="w-16 h-10 rounded border border-gray-300 cursor-pointer"
                        disabled={!settings.announcement_enabled}
                      />
                      <Input
                        type="text"
                        value={settings.announcement_color || '#6b8afc'}
                        onChange={(e) =>
                          setSettings({ ...settings, announcement_color: e.target.value })
                        }
                        placeholder="#6b8afc"
                        className="flex-1"
                        disabled={!settings.announcement_enabled}
                      />
                      <div className="flex gap-2">
                        {['#6b8afc', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899'].map((color) => (
                          <button
                            key={color}
                            type="button"
                            onClick={() => setSettings({ ...settings, announcement_color: color })}
                            className="w-8 h-8 rounded-full border-2 border-gray-300 hover:border-gray-500 transition-colors"
                            style={{ backgroundColor: color }}
                            disabled={!settings.announcement_enabled}
                            title={color}
                          />
                        ))}
                      </div>
                    </div>
                    <p className="text-sm text-gray-500">
                      اختر لون الخلفية للشريط. يمكنك استخدام Color Picker أو الألوان الجاهزة 🎨
                    </p>
                  </div>
                </div>

                {/* Social Media Links Section */}
                <div className="space-y-4 pt-6 border-t">
                  <h3 className="text-lg font-semibold flex items-center gap-2">
                    📱 روابط التواصل الاجتماعي
                  </h3>
                  <p className="text-sm text-gray-600">
                    أضف روابط حساباتك على منصات التواصل الاجتماعي. سيتم عرض الروابط المُفعّلة في أسفل الموقع.
                  </p>
                  
                  {['facebook', 'twitter', 'instagram', 'linkedin', 'youtube', 'tiktok', 'snapchat', 'whatsapp'].map((platform) => {
                    const platformLabels = {
                      facebook: 'Facebook',
                      twitter: 'Twitter (X)',
                      instagram: 'Instagram',
                      linkedin: 'LinkedIn',
                      youtube: 'YouTube',
                      tiktok: 'TikTok',
                      snapchat: 'Snapchat',
                      whatsapp: 'WhatsApp'
                    };
                    
                    const socialData = settings.social_links?.[platform] || { url: '', enabled: false };
                    
                    return (
                      <div key={platform} className="flex items-center gap-3 p-3 border rounded-lg">
                        <Switch
                          checked={socialData.enabled}
                          onCheckedChange={(checked) =>
                            setSettings({
                              ...settings,
                              social_links: {
                                ...settings.social_links,
                                [platform]: { ...socialData, enabled: checked }
                              }
                            })
                          }
                        />
                        <div className="flex-1">
                          <Label className="text-sm font-medium">{platformLabels[platform]}</Label>
                          <Input
                            value={socialData.url}
                            onChange={(e) =>
                              setSettings({
                                ...settings,
                                social_links: {
                                  ...settings.social_links,
                                  [platform]: { ...socialData, url: e.target.value }
                                }
                              })
                            }
                            placeholder={`https://...`}
                            className="mt-1"
                            disabled={!socialData.enabled}
                          />
                        </div>
                      </div>
                    );
                  })}
                </div>

                <Button
                  onClick={handleUpdateSettings}
                  data-testid="save-settings-btn"
                  className="w-full bg-[#6b8afc] hover:bg-[#5a7aec] text-white shadow-lg"
                >
                  حفظ الإعدادات
                </Button>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>إدارة الذكاء الاصطناعي</CardTitle>
                <CardDescription>إعادة فهرسة محتوى المجتمع للمساعد الذكي</CardDescription>
              </CardHeader>
              <CardContent>
                <Button
                  onClick={handleReindex}
                  data-testid="reindex-btn"
                  disabled={loading}
                  className="w-full gap-2"
                  variant="outline"
                >
                  <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
                  {loading ? 'جاري إعادة الفهرسة...' : 'إعادة فهرسة المحتوى'}
                </Button>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>

      {/* Create User Dialog */}
      <Dialog open={isCreateUserDialogOpen} onOpenChange={setIsCreateUserDialogOpen}>
        <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle className="text-[#6b8afc]">إضافة مستخدم جديد</DialogTitle>
            <DialogDescription>قم بإنشاء حساب مستخدم جديد في النظام</DialogDescription>
          </DialogHeader>
          
          <form onSubmit={handleCreateUser} className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="create-email">البريد الإلكتروني *</Label>
                <Input
                  id="create-email"
                  type="email"
                  value={newUserForm.email}
                  onChange={(e) => setNewUserForm({ ...newUserForm, email: e.target.value })}
                  required
                />
              </div>
              
              <div className="space-y-2">
                <Label htmlFor="create-name">الاسم الكامل *</Label>
                <Input
                  id="create-name"
                  type="text"
                  value={newUserForm.name}
                  onChange={(e) => setNewUserForm({ ...newUserForm, name: e.target.value })}
                  required
                />
              </div>
            </div>

            <div className="space-y-2">
              <Label htmlFor="create-password">كلمة المرور *</Label>
              <Input
                id="create-password"
                type="password"
                value={newUserForm.password}
                onChange={(e) => setNewUserForm({ ...newUserForm, password: e.target.value })}
                required
                minLength={6}
              />
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="create-country">الدولة *</Label>
                <Select
                  value={newUserForm.profile_country}
                  onValueChange={(value) => setNewUserForm({ ...newUserForm, profile_country: value })}
                  required
                >
                  <SelectTrigger>
                    <SelectValue placeholder="اختر الدولة" />
                  </SelectTrigger>
                  <SelectContent className="max-h-[200px]">
                    {COUNTRIES.map((country) => (
                      <SelectItem key={country} value={country}>
                        {country}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-2">
                <Label htmlFor="create-specialty">التخصص *</Label>
                <Select
                  value={newUserForm.profile_specialty}
                  onValueChange={(value) => setNewUserForm({ ...newUserForm, profile_specialty: value })}
                  required
                >
                  <SelectTrigger>
                    <SelectValue placeholder="اختر التخصص" />
                  </SelectTrigger>
                  <SelectContent className="max-h-[200px]">
                    {SPECIALTIES.map((specialty) => (
                      <SelectItem key={specialty} value={specialty}>
                        {specialty}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            </div>

            <div className="grid grid-cols-3 gap-4">
              <div className="space-y-2">
                <Label htmlFor="create-gender">الجنس *</Label>
                <Select
                  value={newUserForm.gender}
                  onValueChange={(value) => setNewUserForm({ ...newUserForm, gender: value })}
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="male">ذكر</SelectItem>
                    <SelectItem value="female">أنثى</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-2">
                <Label htmlFor="create-role">الدور</Label>
                <Select
                  value={newUserForm.role}
                  onValueChange={(value) => setNewUserForm({ ...newUserForm, role: value })}
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="member">عضو</SelectItem>
                    <SelectItem value="moderator">مراقب</SelectItem>
                    <SelectItem value="admin">مشرف</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-2">
                <Label htmlFor="create-status">الحالة</Label>
                <Select
                  value={newUserForm.approval_status}
                  onValueChange={(value) => setNewUserForm({ ...newUserForm, approval_status: value })}
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="approved">موافق عليه</SelectItem>
                    <SelectItem value="pending">بانتظار الموافقة</SelectItem>
                    <SelectItem value="suspended">معلق</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>

            <DialogFooter className="gap-2">
              <Button type="button" variant="outline" onClick={() => setIsCreateUserDialogOpen(false)}>
                إلغاء
              </Button>
              <Button type="submit" className="bg-[#6b8afc] hover:bg-[#5a7aec]">
                إنشاء المستخدم
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>

      {/* Reset Password Dialog */}
      <Dialog open={isResetPasswordDialogOpen} onOpenChange={setIsResetPasswordDialogOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle className="text-[#e7aa04]">إعادة تعيين كلمة المرور</DialogTitle>
            <DialogDescription>
              إعادة تعيين كلمة المرور للمستخدم: <strong>{resetPasswordUserEmail}</strong>
            </DialogDescription>
          </DialogHeader>
          
          <form onSubmit={handleResetPassword} className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="reset-new-password">كلمة المرور الجديدة *</Label>
              <Input
                id="reset-new-password"
                type="password"
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                required
                minLength={6}
                placeholder="أدخل كلمة المرور الجديدة"
              />
              <p className="text-sm text-gray-500">يجب أن تكون 6 أحرف على الأقل</p>
            </div>

            <DialogFooter className="gap-2">
              <Button 
                type="button" 
                variant="outline" 
                onClick={() => {
                  setIsResetPasswordDialogOpen(false);
                  setNewPassword('');
                }}
              >
                إلغاء
              </Button>
              <Button type="submit" className="bg-[#e7aa04] hover:bg-[#d79a04]">
                إعادة تعيين
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  );
};

export default AdminDashboard;
