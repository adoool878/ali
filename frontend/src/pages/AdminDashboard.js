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
import { ArrowLeft, Users, Settings, RefreshCw, BookOpen, Plus, Edit, Trash2, Power } from 'lucide-react';
import { toast } from 'sonner';

const CATEGORY_LABELS = {
  ecommerce: 'التجارة الإلكترونية',
  e_marketing: 'التسويق الإلكتروني',
  ai: 'الذكاء الاصطناعي',
  affiliate: 'التسويق بالعمولة',
  learning: 'التعلم والتطوير',
  useful_links: 'روابط مفيدة',
};

const AdminDashboard = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [users, setUsers] = useState([]);
  const [settings, setSettings] = useState({
    auto_approve_new_users: false,
    onboarding_message: '',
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

  useEffect(() => {
    if (user?.role !== 'admin' && user?.role !== 'moderator') {
      toast.error('لا تملك صلاحية الوصول');
      navigate('/home');
      return;
    }
    fetchUsers();
    fetchSettings();
    fetchKnowledgeBase();
    fetchCategories();
  }, [user, navigate]);

  const fetchUsers = async (status = '') => {
    try {
      const { data } = await axiosInstance.get('/users', {
        params: status ? { status } : {},
      });
      setUsers(data);
    } catch (error) {
      toast.error('حدث خطأ في تحميل المستخدمين');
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

  const handleUpdateSettings = async () => {
    try {
      await axiosInstance.patch('/settings', {
        auto_approve: settings.auto_approve_new_users,
        onboarding_message: settings.onboarding_message,
      });
      toast.success('تم تحديث الإعدادات');
    } catch (error) {
      toast.error('حدث خطأ');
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

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50" data-testid="admin-dashboard">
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
          <h1 className="text-3xl font-bold gradient-text">لوحة التحكم</h1>
        </div>

        <Tabs defaultValue="users" className="space-y-6">
          <TabsList className="grid w-full md:w-auto md:inline-grid grid-cols-3 gap-2">
            <TabsTrigger value="users" data-testid="tab-users">
              <Users className="w-4 h-4 ml-2" />
              المستخدمون
            </TabsTrigger>
            <TabsTrigger value="knowledge" data-testid="tab-knowledge">
              <BookOpen className="w-4 h-4 ml-2" />
              قاعدة المعرفة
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

                <div className="border rounded-lg overflow-hidden">
                  <table className="w-full">
                    <thead className="bg-gray-50">
                      <tr>
                        <th className="px-4 py-3 text-right text-sm font-semibold">البريد</th>
                        <th className="px-4 py-3 text-right text-sm font-semibold">الدور</th>
                        <th className="px-4 py-3 text-right text-sm font-semibold">الحالة</th>
                        <th className="px-4 py-3 text-right text-sm font-semibold">الإجراءات</th>
                      </tr>
                    </thead>
                    <tbody>
                      {filteredUsers.map((u) => (
                        <tr key={u.id} className="border-t" data-testid={`user-row-${u.id}`}>
                          <td className="px-4 py-3 text-sm">{u.email}</td>
                          <td className="px-4 py-3 text-sm">{u.role}</td>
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

                <Button
                  onClick={handleUpdateSettings}
                  data-testid="save-settings-btn"
                  className="w-full bg-gradient-to-l from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white"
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
    </div>
  );
};

export default AdminDashboard;
