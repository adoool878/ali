import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth, axiosInstance } from '../App';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Avatar, AvatarFallback, AvatarImage } from '../components/ui/avatar';
import { ArrowLeft, Camera, User as UserIcon } from 'lucide-react';
import { toast } from 'sonner';

// قائمة الدول العربية والخليجية
const COUNTRIES = [
  'السعودية',
  'الإمارات',
  'الكويت',
  'قطر',
  'البحرين',
  'عمان',
  'مصر',
  'الأردن',
  'لبنان',
  'سوريا',
  'العراق',
  'فلسطين',
  'اليمن',
  'ليبيا',
  'تونس',
  'الجزائر',
  'المغرب',
  'السودان',
  'الصومال',
  'جيبوتي',
  'موريتانيا',
  'جزر القمر',
  'دول أخرى'
];

// قائمة التخصصات
const SPECIALTIES = [
  'التجارة الإلكترونية',
  'التسويق الرقمي',
  'التسويق بالعمولة',
  'الذكاء الاصطناعي',
  'تطوير البرمجيات',
  'تصميم جرافيك',
  'إدارة أعمال',
  'المحتوى والكتابة',
  'تصوير وفيديو',
  'خدمات مالية',
  'استشارات',
  'تعليم وتدريب',
  'تصميم مواقع',
  'إدارة مشاريع',
  'تحليل بيانات',
  'دعم فني',
  'موارد بشرية',
  'مبيعات',
  'خدمة عملاء',
  'تخصصات أخرى'
];

const Profile = () => {
  const navigate = useNavigate();
  const { user, refreshUser } = useAuth();
  const fileInputRef = useRef(null);
  const [profile, setProfile] = useState({
    name: user?.name || '',
    profile_country: user?.profile_country || '',
    profile_specialty: user?.profile_specialty || '',
    gender: user?.gender || '',
  });
  const [avatarPreview, setAvatarPreview] = useState(user?.avatar || null);
  const [uploading, setUploading] = useState(false);
  const [passwordData, setPasswordData] = useState({
    currentPassword: '',
    newPassword: '',
    confirmPassword: ''
  });

  const handleUpdate = async (e) => {
    e.preventDefault();
    try {
      await axiosInstance.patch('/auth/profile', profile);
      toast.success('تم تحديث الملف الشخصي');
      refreshUser();
    } catch (error) {
      toast.error('حدث خطأ في التحديث');
    }
  };

  const handleChangePassword = async (e) => {
    e.preventDefault();
    
    // Validate passwords match
    if (passwordData.newPassword !== passwordData.confirmPassword) {
      toast.error('كلمات المرور غير متطابقة');
      return;
    }

    // Validate password length
    if (passwordData.newPassword.length < 6) {
      toast.error('كلمة المرور يجب أن تكون 6 أحرف على الأقل');
      return;
    }

    try {
      await axiosInstance.post('/users/change-password', {
        current_password: passwordData.currentPassword,
        new_password: passwordData.newPassword
      });
      
      toast.success('تم تغيير كلمة المرور بنجاح');
      
      // Reset form
      setPasswordData({
        currentPassword: '',
        newPassword: '',
        confirmPassword: ''
      });
    } catch (error) {
      toast.error(error.response?.data?.detail || 'حدث خطأ في تغيير كلمة المرور');
    }
  };

  const handleAvatarChange = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    // Validate file type
    if (!file.type.startsWith('image/')) {
      toast.error('يجب أن يكون الملف صورة');
      return;
    }

    // Validate file size (2MB)
    if (file.size > 2 * 1024 * 1024) {
      toast.error('حجم الصورة يجب أن يكون أقل من 2MB');
      return;
    }

    setUploading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);

      const { data } = await axiosInstance.post('/auth/upload-avatar', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });

      setAvatarPreview(data.avatar);
      toast.success('تم تحديث الصورة الشخصية');
      refreshUser();
    } catch (error) {
      toast.error('حدث خطأ في رفع الصورة');
    } finally {
      setUploading(false);
    }
  };

  const getDefaultAvatar = () => {
    if (user?.gender === 'male') {
      return 'https://api.dicebear.com/7.x/avataaars/svg?seed=male';
    } else if (user?.gender === 'female') {
      return 'https://api.dicebear.com/7.x/avataaars/svg?seed=female&hair=short01,short02,short03';
    }
    return 'https://api.dicebear.com/7.x/avataaars/svg?seed=default';
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-yellow-50" data-testid="profile-page">
      <div className="max-w-2xl mx-auto px-4 py-8">
        <Button
          onClick={() => navigate(-1)}
          data-testid="back-button"
          variant="ghost"
          className="mb-6 gap-2"
        >
          <ArrowLeft className="w-4 h-4" />
          عودة
        </Button>

        <Card className="shadow-xl">
          <CardHeader>
            <CardTitle className="text-3xl">الملف الشخصي</CardTitle>
            <CardDescription>إدارة معلوماتك الشخصية</CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            {/* Avatar Section */}
            <div className="flex flex-col items-center gap-4 pb-6 border-b">
              <div className="relative">
                <Avatar className="w-32 h-32">
                  <AvatarImage src={avatarPreview || getDefaultAvatar()} alt="الصورة الشخصية" />
                  <AvatarFallback>
                    <UserIcon className="w-16 h-16 text-gray-400" />
                  </AvatarFallback>
                </Avatar>
                <Button
                  size="sm"
                  className="absolute bottom-0 left-0 rounded-full w-10 h-10 p-0 bg-[#6b8afc] hover:bg-[#5a7aec]"
                  onClick={() => fileInputRef.current?.click()}
                  disabled={uploading}
                  data-testid="change-avatar-btn"
                >
                  <Camera className="w-5 h-5" />
                </Button>
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="image/*"
                  onChange={handleAvatarChange}
                  className="hidden"
                  data-testid="avatar-input"
                />
              </div>
              <div className="text-center">
                <p className="text-sm text-gray-600">اضغط على الكاميرا لتغيير الصورة</p>
                <p className="text-xs text-gray-500 mt-1">حجم الصورة: أقل من 2MB</p>
              </div>
            </div>

            <div className="space-y-2">
              <Label>البريد الإلكتروني</Label>
              <Input value={user?.email} disabled className="bg-gray-100" />
            </div>

            <div className="space-y-2">
              <Label>الدور</Label>
              <Input value={user?.role} disabled className="bg-gray-100" />
            </div>

            <div className="space-y-2">
              <Label>حالة الحساب</Label>
              <Input
                value={
                  user?.approval_status === 'approved'
                    ? 'موافق عليه'
                    : user?.approval_status === 'pending'
                    ? 'بانتظار الموافقة'
                    : user?.approval_status === 'suspended'
                    ? 'معلّق'
                    : 'مرفوض'
                }
                disabled
                className="bg-gray-100"
              />
            </div>

            <form onSubmit={handleUpdate} className="space-y-4 pt-4 border-t">
              <div className="space-y-2">
                <Label htmlFor="name">الاسم الكامل</Label>
                <Input
                  id="name"
                  data-testid="name-input"
                  value={profile.name}
                  onChange={(e) => setProfile({ ...profile, name: e.target.value })}
                  placeholder="أحمد محمد"
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="gender">الجنس</Label>
                <Select
                  value={profile.gender || "none"}
                  onValueChange={(value) => setProfile({ ...profile, gender: value === "none" ? "" : value })}
                >
                  <SelectTrigger data-testid="gender-select">
                    <SelectValue placeholder="اختر الجنس" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="none">غير محدد</SelectItem>
                    <SelectItem value="male">ذكر</SelectItem>
                    <SelectItem value="female">أنثى</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-2">
                <Label htmlFor="country">الدولة</Label>
                <Select
                  value={profile.profile_country || "none"}
                  onValueChange={(value) => setProfile({ ...profile, profile_country: value === "none" ? "" : value })}
                >
                  <SelectTrigger data-testid="country-select">
                    <SelectValue placeholder="اختر الدولة" />
                  </SelectTrigger>
                  <SelectContent className="max-h-[300px]">
                    <SelectItem value="none">غير محدد</SelectItem>
                    {COUNTRIES.map((country) => (
                      <SelectItem key={country} value={country}>
                        {country}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-2">
                <Label htmlFor="specialty">التخصص</Label>
                <Select
                  value={profile.profile_specialty || "none"}
                  onValueChange={(value) => setProfile({ ...profile, profile_specialty: value === "none" ? "" : value })}
                >
                  <SelectTrigger data-testid="specialty-select">
                    <SelectValue placeholder="اختر التخصص" />
                  </SelectTrigger>
                  <SelectContent className="max-h-[300px]">
                    <SelectItem value="none">غير محدد</SelectItem>
                    {SPECIALTIES.map((specialty) => (
                      <SelectItem key={specialty} value={specialty}>
                        {specialty}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <Button
                type="submit"
                data-testid="update-profile-btn"
                className="w-full bg-[#6b8afc] hover:bg-[#5a7aec] text-white shadow-lg"
              >
                تحديث الملف
              </Button>
            </form>

            <div className="pt-4 border-t text-center text-sm text-gray-500">
              <p>عضو منذ {new Date(user?.created_at).toLocaleDateString('ar-SA')}</p>
            </div>
          </CardContent>
        </Card>

        {/* Password Change Card */}
        <Card className="shadow-lg">
          <CardHeader>
            <CardTitle className="text-2xl text-[#6b8afc]">تغيير كلمة المرور</CardTitle>
            <CardDescription>قم بتحديث كلمة المرور الخاصة بك</CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleChangePassword} className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="current-password">كلمة المرور الحالية</Label>
                <Input
                  id="current-password"
                  type="password"
                  value={passwordData.currentPassword}
                  onChange={(e) => setPasswordData({ ...passwordData, currentPassword: e.target.value })}
                  required
                  data-testid="current-password-input"
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="new-password">كلمة المرور الجديدة</Label>
                <Input
                  id="new-password"
                  type="password"
                  value={passwordData.newPassword}
                  onChange={(e) => setPasswordData({ ...passwordData, newPassword: e.target.value })}
                  required
                  minLength={6}
                  data-testid="new-password-input"
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="confirm-password">تأكيد كلمة المرور</Label>
                <Input
                  id="confirm-password"
                  type="password"
                  value={passwordData.confirmPassword}
                  onChange={(e) => setPasswordData({ ...passwordData, confirmPassword: e.target.value })}
                  required
                  minLength={6}
                  data-testid="confirm-password-input"
                />
              </div>

              <Button
                type="submit"
                data-testid="change-password-btn"
                className="w-full bg-[#e7aa04] hover:bg-[#d79a04] text-white shadow-lg"
              >
                تغيير كلمة المرور
              </Button>
            </form>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default Profile;
