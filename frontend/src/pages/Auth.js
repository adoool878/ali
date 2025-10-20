import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth, axiosInstance } from '../App';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { toast } from 'sonner';
import { Sparkles } from 'lucide-react';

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

const Auth = () => {
  const navigate = useNavigate();
  const { login } = useAuth();
  const [isLoading, setIsLoading] = useState(false);

  const [signupData, setSignupData] = useState({
    email: '',
    name: '',
    password: '',
    profile_country: '',
    profile_specialty: '',
    gender: '',
  });

  const [loginData, setLoginData] = useState({
    email: '',
    password: '',
  });

  const handleSignup = async (e) => {
    e.preventDefault();
    
    // Validate all required fields
    if (!signupData.name || !signupData.email || !signupData.password || 
        !signupData.profile_country || !signupData.profile_specialty || !signupData.gender) {
      toast.error('يرجى ملء جميع الحقول المطلوبة');
      return;
    }
    
    setIsLoading(true);
    try {
      const { data } = await axiosInstance.post('/auth/signup', signupData);
      toast.success('تم إنشاء الحساب بنجاح!');
      // Auto login
      const loginRes = await axiosInstance.post('/auth/login', {
        email: signupData.email,
        password: signupData.password,
      });
      login(loginRes.data.access_token, loginRes.data.user);
      if (loginRes.data.user.approval_status === 'pending') {
        navigate('/pending');
      } else {
        navigate('/home');
      }
    } catch (error) {
      toast.error(error.response?.data?.detail || 'حدث خطأ أثناء إنشاء الحساب');
    } finally {
      setIsLoading(false);
    }
  };

  const handleLogin = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    try {
      const { data } = await axiosInstance.post('/auth/login', loginData);
      login(data.access_token, data.user);
      toast.success('مرحبًا بعودتك!');
      if (data.user.approval_status === 'pending') {
        navigate('/pending');
      } else {
        navigate('/home');
      }
    } catch (error) {
      toast.error(error.response?.data?.detail || 'بيانات تسجيل الدخول غير صحيحة');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-yellow-50 flex items-center justify-center p-4">
      <Card className="w-full max-w-md shadow-2xl border-2 border-[#6b8afc]/20">
        <CardHeader className="text-center">
          <div className="flex justify-center mb-4">
            <Sparkles className="w-12 h-12 text-[#6b8afc]" />
          </div>
          <CardTitle className="text-3xl text-[#6b8afc] font-bold">مجتمع عادل الأكاديمي</CardTitle>
          <CardDescription>انضم إلى مجتمعنا التعليمي التفاعلي</CardDescription>
        </CardHeader>
        <CardContent>
          <Tabs defaultValue="login" className="w-full">
            <TabsList className="grid w-full grid-cols-2 mb-6">
              <TabsTrigger value="login" data-testid="tab-login">تسجيل الدخول</TabsTrigger>
              <TabsTrigger value="signup" data-testid="tab-signup">إنشاء حساب</TabsTrigger>
            </TabsList>

            <TabsContent value="login">
              <form onSubmit={handleLogin} className="space-y-4">
                <div>
                  <Label htmlFor="login-email">البريد الإلكتروني</Label>
                  <Input
                    id="login-email"
                    data-testid="login-email-input"
                    type="email"
                    required
                    value={loginData.email}
                    onChange={(e) => setLoginData({ ...loginData, email: e.target.value })}
                    className="mt-1"
                  />
                </div>
                <div>
                  <Label htmlFor="login-password">كلمة المرور</Label>
                  <Input
                    id="login-password"
                    data-testid="login-password-input"
                    type="password"
                    required
                    value={loginData.password}
                    onChange={(e) => setLoginData({ ...loginData, password: e.target.value })}
                    className="mt-1"
                  />
                </div>
                <Button
                  type="submit"
                  data-testid="login-submit-btn"
                  disabled={isLoading}
                  className="w-full bg-[#6b8afc] hover:bg-[#5a7aec] text-white"
                >
                  {isLoading ? 'جاري تسجيل الدخول...' : 'تسجيل الدخول'}
                </Button>
                
                <div className="text-center mt-4 p-4 bg-[#e7aa04]/10 border border-[#e7aa04]/30 rounded-lg">
                  <p className="text-sm text-gray-700 font-medium">نسيت كلمة المرور؟</p>
                  <p className="text-xs text-gray-600 mt-2">
                    يرجى التواصل مع إدارة <span className="font-bold text-[#6b8afc]">مجتمع عادل الأكاديمي</span> لإعادة تعيين كلمة المرور الخاصة بك.
                  </p>
                </div>
              </form>
            </TabsContent>

            <TabsContent value="signup">
              <form onSubmit={handleSignup} className="space-y-4">
                <div>
                  <Label htmlFor="signup-name">الاسم الكامل *</Label>
                  <Input
                    id="signup-name"
                    data-testid="signup-name-input"
                    type="text"
                    required
                    value={signupData.name}
                    onChange={(e) => setSignupData({ ...signupData, name: e.target.value })}
                    className="mt-1"
                    placeholder="أحمد محمد"
                  />
                </div>
                <div>
                  <Label htmlFor="signup-email">البريد الإلكتروني *</Label>
                  <Input
                    id="signup-email"
                    data-testid="signup-email-input"
                    type="email"
                    required
                    value={signupData.email}
                    onChange={(e) => setSignupData({ ...signupData, email: e.target.value })}
                    className="mt-1"
                  />
                </div>
                <div>
                  <Label htmlFor="signup-password">كلمة المرور</Label>
                  <Input
                    id="signup-password"
                    data-testid="signup-password-input"
                    type="password"
                    required
                    value={signupData.password}
                    onChange={(e) => setSignupData({ ...signupData, password: e.target.value })}
                    className="mt-1"
                  />
                </div>
                <div>
                  <Label htmlFor="signup-country">الدولة *</Label>
                  <Select 
                    value={signupData.profile_country} 
                    onValueChange={(value) => setSignupData({ ...signupData, profile_country: value })}
                    required
                  >
                    <SelectTrigger className="mt-1" data-testid="signup-country-select">
                      <SelectValue placeholder="اختر الدولة" />
                    </SelectTrigger>
                    <SelectContent className="max-h-[300px]">
                      {COUNTRIES.map((country) => (
                        <SelectItem key={country} value={country}>
                          {country}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
                <div>
                  <Label htmlFor="signup-specialty">التخصص *</Label>
                  <Select 
                    value={signupData.profile_specialty} 
                    onValueChange={(value) => setSignupData({ ...signupData, profile_specialty: value })}
                    required
                  >
                    <SelectTrigger className="mt-1" data-testid="signup-specialty-select">
                      <SelectValue placeholder="اختر التخصص" />
                    </SelectTrigger>
                    <SelectContent className="max-h-[300px]">
                      {SPECIALTIES.map((specialty) => (
                        <SelectItem key={specialty} value={specialty}>
                          {specialty}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
                <div>
                  <Label htmlFor="signup-gender">الجنس *</Label>
                  <Select 
                    value={signupData.gender} 
                    onValueChange={(value) => setSignupData({ ...signupData, gender: value })}
                    required
                  >
                    <SelectTrigger className="mt-1" data-testid="signup-gender-select">
                      <SelectValue placeholder="اختر الجنس" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="male">ذكر</SelectItem>
                      <SelectItem value="female">أنثى</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <Button
                  type="submit"
                  data-testid="signup-submit-btn"
                  disabled={isLoading}
                  className="w-full bg-[#6b8afc] hover:bg-[#5a7aec] text-white"
                >
                  {isLoading ? 'جاري إنشاء الحساب...' : 'إنشاء حساب'}
                </Button>
              </form>
            </TabsContent>
          </Tabs>
        </CardContent>
      </Card>
    </div>
  );
};

export default Auth;
