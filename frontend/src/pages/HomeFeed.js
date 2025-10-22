import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth, axiosInstance } from '../App';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Avatar, AvatarFallback, AvatarImage } from '../components/ui/avatar';
import { Badge } from '../components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import Footer from '../components/Footer';
import AnnouncementBar from '../components/AnnouncementBar';
import Advertisement from '../components/Advertisement';
import AdvertisementCarousel from '../components/AdvertisementCarousel';
import { 
  Home as HomeIcon, 
  PlusCircle, 
  Brain, 
  User, 
  LogOut, 
  Shield, 
  AlertCircle, 
  BookOpen,
  MessageSquare,
  TrendingUp,
  Sparkles,
  Users,
  FileText,
  GraduationCap,
  HelpCircle,
  Globe,
  ThumbsUp,
  MessageCircle,
  Eye,
  Search,
  Video,
  Menu,
  X,
  ShoppingCart,
  Megaphone,
  DollarSign,
  Link2,
  Package
} from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { toast } from 'sonner';

const CATEGORY_LABELS = {
  ecommerce: 'التجارة الإلكترونية',
  e_marketing: 'التسويق الإلكتروني',
  ai: 'الذكاء الاصطناعي',
  affiliate: 'التسويق بالعمولة',
  learning: 'التعلم والتطوير',
  useful_links: 'روابط مفيدة',
};

const CATEGORY_COLORS = {
  ecommerce: {
    bg: 'bg-blue-100',
    text: 'text-blue-700',
    hover: 'hover:bg-blue-200',
    selected: 'bg-blue-500 text-white',
    icon: ShoppingCart
  },
  e_marketing: {
    bg: 'bg-purple-100',
    text: 'text-purple-700',
    hover: 'hover:bg-purple-200',
    selected: 'bg-purple-500 text-white',
    icon: Megaphone
  },
  ai: {
    bg: 'bg-green-100',
    text: 'text-green-700',
    hover: 'hover:bg-green-200',
    selected: 'bg-green-500 text-white',
    icon: Sparkles
  },
  affiliate: {
    bg: 'bg-orange-100',
    text: 'text-orange-700',
    hover: 'hover:bg-orange-200',
    selected: 'bg-orange-500 text-white',
    icon: DollarSign
  },
  learning: {
    bg: 'bg-pink-100',
    text: 'text-pink-700',
    hover: 'hover:bg-pink-200',
    selected: 'bg-pink-500 text-white',
    icon: GraduationCap
  },
  useful_links: {
    bg: 'bg-teal-100',
    text: 'text-teal-700',
    hover: 'hover:bg-teal-200',
    selected: 'bg-teal-500 text-white',
    icon: Link2
  }
};

const POST_TYPE_OPTIONS = [
  { value: 'all', label: 'الكل', icon: HomeIcon },
  { value: 'post', label: 'منشورات', icon: FileText },
  { value: 'question', label: 'استفسارات', icon: HelpCircle },
  { value: 'discussion', label: 'مناقشات', icon: MessageSquare },
];

const POST_TYPE_COLORS = {
  all: {
    bg: 'bg-gray-100',
    text: 'text-gray-700',
    hover: 'hover:bg-gray-200',
    selected: 'bg-[#6b8afc] text-white'
  },
  post: {
    bg: 'bg-indigo-100',
    text: 'text-indigo-700',
    hover: 'hover:bg-indigo-200',
    selected: 'bg-indigo-500 text-white'
  },
  question: {
    bg: 'bg-amber-100',
    text: 'text-amber-700',
    hover: 'hover:bg-amber-200',
    selected: 'bg-amber-500 text-white'
  },
  discussion: {
    bg: 'bg-rose-100',
    text: 'text-rose-700',
    hover: 'hover:bg-rose-200',
    selected: 'bg-rose-500 text-white'
  }
};


const SIDEBAR_MENU = [
  { id: 'home', label: 'الرئيسية', icon: HomeIcon, path: '/home' },
  { id: 'ai', label: 'مساعد ذكي', icon: Brain, path: '/ai' },
  { id: 'knowledge', label: 'قاعدة المعرفة', icon: BookOpen, path: '/knowledge' },
  { id: 'ecommerce', label: 'التجارة الإلكترونية', icon: TrendingUp, category: 'ecommerce' },
  { id: 'marketing', label: 'التسويق الإلكتروني', icon: Sparkles, category: 'e_marketing' },
  { id: 'ai_cat', label: 'الذكاء الاصطناعي', icon: Brain, category: 'ai' },
  { id: 'affiliate', label: 'التسويق بالعمولة', icon: FileText, category: 'affiliate' },
  { id: 'learning', label: 'التعلم والتطوير', icon: GraduationCap, category: 'learning' },
  { id: 'links', label: 'روابط مفيدة', icon: Globe, category: 'useful_links' },
];

const HomeFeed = () => {
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const [posts, setPosts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [sortBy, setSortBy] = useState('newest');
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [selectedPostType, setSelectedPostType] = useState('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const [categories, setCategories] = useState([]);
  
  // Advertisements states
  const [advertisements, setAdvertisements] = useState([]);
  
  // Quick Post states
  const [quickPostText, setQuickPostText] = useState('');
  const [quickPostFiles, setQuickPostFiles] = useState([]);
  const [quickPostType, setQuickPostType] = useState('post');
  const [quickPostCategory, setQuickPostCategory] = useState('');
  const [isPostingQuick, setIsPostingQuick] = useState(false);

  useEffect(() => {
    const fetchCategories = async () => {
      try {
        const { data } = await axiosInstance.get('/categories');
        setCategories(data);
      } catch (error) {
        console.error('Error fetching categories:', error);
      }
    };
    fetchCategories();
  }, []);

  // Fetch advertisements based on category
  const fetchAdvertisements = useCallback(async () => {
    try {
      const params = { 
        user_type: user ? 'member' : 'visitor'
      };
      
      // إضافة category_id إذا كان محدداً
      if (selectedCategory && selectedCategory !== 'all') {
        params.category_id = selectedCategory;
      }
      
      const { data } = await axiosInstance.get('/advertisements', { params });
      setAdvertisements(data);
      console.log('✅ تم جلب الإعلانات:', data.length, 'إعلان');
    } catch (error) {
      console.error('Error fetching advertisements:', error);
      setAdvertisements([]);
    }
  }, [selectedCategory, user]);

  useEffect(() => {
    fetchAdvertisements();
  }, [fetchAdvertisements]);

  const fetchPosts = useCallback(async () => {
    try {
      setLoading(true);
      const params = { sort_by: sortBy };
      if (selectedCategory && selectedCategory !== 'all') {
        params.category = selectedCategory;
      }
      if (selectedPostType && selectedPostType !== 'all') {
        params.post_type = selectedPostType;
      }
      
      const { data } = await axiosInstance.get('/posts', { params });
      
      // Backend already returns attachments and reactions
      setPosts(data);
      setLoading(false);
    } catch (error) {
      console.error(error);
      setLoading(false);
    }
  }, [sortBy, selectedCategory, selectedPostType]);
  useEffect(() => {
    if (user?.approval_status === 'pending') {
      navigate('/pending');
      return;
    }
    fetchPosts();
    
    // Auto-refresh posts every 30 seconds (reduced for performance)
    const interval = setInterval(() => {
      fetchPosts();
    }, 30000);
    
    return () => clearInterval(interval);
  }, [user, navigate, sortBy, selectedCategory, selectedPostType, fetchPosts]);

  const handleQuickPost = async () => {
    if (!quickPostText.trim() && quickPostFiles.length === 0) {
      toast.error('يرجى كتابة نص أو إرفاق ملف');
      return;
    }

    setIsPostingQuick(true);
    try {
      // Validation: منشور عادي يجب أن يكون له فئة
      if (quickPostType === 'post' && !quickPostCategory) {
        toast.error('يرجى اختيار الفئة للمنشور');
        setIsPostingQuick(false);
        return;
      }
      
      // Create post
      const postData = {
        title: null,
        body_markdown: quickPostText.trim() || 'منشور سريع',
        post_type: quickPostType,
        category_id: quickPostType === 'post' ? quickPostCategory : null,
        tags: [],
        visibility: 'members'
      };

      const { data: newPost } = await axiosInstance.post('/posts', postData);

      // Upload files if exists
      if (quickPostFiles.length > 0) {
        for (const file of quickPostFiles) {
          const formData = new FormData();
          formData.append('file', file);
          
          await axiosInstance.post(`/posts/${newPost.id}/attachments/upload`, formData, {
            headers: { 'Content-Type': 'multipart/form-data' }
          });
        }
      }

      toast.success('تم نشر المنشور بنجاح!');
      setQuickPostText('');
      setQuickPostFiles([]);
      setQuickPostType('post');
      setQuickPostCategory('');
      
      // تحديث فوري للمنشورات
      await fetchPosts();
    } catch (error) {
      console.error('Error in quick post:', error);
      toast.error('حدث خطأ في النشر');
    } finally {
      setIsPostingQuick(false);
    }
  };

  const handleReaction = async (postId, reactionType, currentReaction) => {
    try {
      if (currentReaction === reactionType) {
        await axiosInstance.delete(`/posts/${postId}/react`);
      } else {
        await axiosInstance.post(`/posts/${postId}/react?reaction_type=${reactionType}`);
      }
      fetchPosts();
    } catch (error) {
      toast.error('حدث خطأ في التفاعل');
    }
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now - date;
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 1) return 'الآن';
    if (diffMins < 60) return `منذ ${diffMins} دقيقة`;
    if (diffHours < 24) return `منذ ${diffHours} ساعة`;
    if (diffDays < 7) return `منذ ${diffDays} يوم`;
    return date.toLocaleDateString('ar-EG', { year: 'numeric', month: 'short', day: 'numeric' });
  };

  const getAuthorAvatar = (author) => {
    return author?.avatar_url || `https://ui-avatars.com/api/?name=${encodeURIComponent(author?.name || 'User')}&background=6b8afc&color=fff&bold=true`;
  };

  const getTotalReactions = (reactions) => {
    if (!reactions) return 0;
    return Object.values(reactions).reduce((sum, count) => sum + count, 0);
  };

  const filteredPosts = posts.filter(post => 
    searchQuery === '' || 
    post.title?.toLowerCase().includes(searchQuery.toLowerCase()) ||
    post.body_markdown?.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="min-h-screen bg-gray-50" dir="rtl">
      {/* Announcement Bar */}
      <AnnouncementBar />

      {/* Header */}
      <header className="bg-white border-b border-gray-200 sticky top-0 z-40 shadow-sm">
        <div className="max-w-7xl mx-auto px-3 sm:px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-2">
            {/* Menu Button for Mobile */}
            <Button 
              variant="ghost" 
              size="sm" 
              className="lg:hidden p-2"
              onClick={() => setIsSidebarOpen(true)}
            >
              <Menu className="w-5 h-5 text-gray-700" />
            </Button>
            <HomeIcon className="w-5 h-5 sm:w-6 sm:h-6 text-[#6b8afc]" />
            <h1 className="text-base sm:text-xl font-bold text-gray-800 truncate">مجتمع عادل الأكاديمي</h1>
          </div>
          <div className="flex items-center gap-1 sm:gap-2">
            {/* Add Post Button for Mobile */}
            {user?.approval_status === 'approved' && (
              <Button 
                onClick={() => navigate('/create-post')} 
                size="sm" 
                className="lg:hidden bg-[#6b8afc] hover:bg-[#5a7aec] text-white p-2"
              >
                <PlusCircle className="w-4 h-4" />
              </Button>
            )}
            {(user?.role === 'admin' || user?.role === 'moderator') && (
              <Button onClick={() => navigate('/admin')} variant="outline" size="sm" className="gap-1 hidden sm:flex">
                <Shield className="w-4 h-4" />
                <span className="hidden md:inline">لوحة التحكم</span>
              </Button>
            )}
            <Button onClick={() => navigate('/profile')} variant="outline" size="sm">
              <User className="w-4 h-4" />
            </Button>
            <Button onClick={logout} variant="ghost" size="sm">
              <LogOut className="w-4 h-4" />
            </Button>
          </div>
        </div>
      </header>

      {/* Suspended Alert */}
      {user?.approval_status === 'suspended' && (
        <div className="bg-red-50 border-b border-red-200 px-4 py-3">
          <div className="max-w-7xl mx-auto flex items-center gap-3 text-red-800">
            <AlertCircle className="w-5 h-5" />
            <span>حسابك معلّق مؤقتًا. يمكنك القراءة فقط.</span>
          </div>
        </div>
      )}

      <div className="max-w-7xl mx-auto px-3 sm:px-4 py-4 sm:py-6">
        <div className="lg:grid lg:grid-cols-12 gap-4 lg:gap-6">
          {/* Mobile Sidebar Overlay */}
          {isSidebarOpen && (
            <div 
              className="fixed inset-0 bg-black/50 z-40 lg:hidden"
              onClick={() => setIsSidebarOpen(false)}
            />
          )}

          {/* Sidebar */}
          <div className={`
            fixed lg:static inset-y-0 right-0 w-72 bg-white z-50 lg:z-0
            transform transition-transform duration-300 ease-in-out
            lg:transform-none lg:col-span-3
            overflow-y-auto
            ${isSidebarOpen ? 'translate-x-0' : 'translate-x-full lg:translate-x-0'}
          `}>
            <div className="lg:sticky lg:top-20 space-y-4 p-4 lg:p-0">
              {/* Close Button for Mobile */}
              <div className="flex justify-between items-center mb-4 lg:hidden">
                <h2 className="text-lg font-bold text-gray-800">القائمة</h2>
                <Button 
                  variant="ghost" 
                  size="sm"
                  onClick={() => setIsSidebarOpen(false)}
                >
                  <X className="w-5 h-5" />
                </Button>
              </div>
              {/* Quick Actions */}
              {user?.approval_status === 'approved' && (
                <Button
                  onClick={() => {
                    navigate('/create-post');
                    setIsSidebarOpen(false);
                  }}
                  className="w-full bg-[#6b8afc] hover:bg-[#5a7aec] text-white gap-2 shadow-md text-sm sm:text-base hidden lg:flex"
                  size="default"
                >
                  <PlusCircle className="w-4 h-4 sm:w-5 sm:h-5" />
                  أضف منشور جديد
                </Button>
              )}

              {/* Post Type Filter */}
              <Card className="shadow-sm">
                <CardHeader className="pb-2 px-3 sm:px-6">
                  <CardTitle className="text-xs sm:text-sm font-semibold text-gray-700">نوع المحتوى</CardTitle>
                </CardHeader>
                <CardContent className="p-0">
                  <nav className="space-y-1 p-2">
                    {POST_TYPE_OPTIONS.map((option) => {
                      const colors = POST_TYPE_COLORS[option.value] || POST_TYPE_COLORS.all;
                      
                      return (
                        <button
                          key={option.value}
                          onClick={() => {
                            setSelectedPostType(option.value);
                            setSelectedCategory('all');
                            setIsSidebarOpen(false);
                          }}
                          className={`w-full flex items-center gap-2 sm:gap-3 px-3 sm:px-4 py-2 sm:py-3 rounded-lg transition-colors text-sm ${
                            selectedPostType === option.value
                              ? colors.selected
                              : `${colors.bg} ${colors.text} ${colors.hover}`
                          }`}
                        >
                          <option.icon className="w-4 h-4 sm:w-5 sm:h-5 flex-shrink-0" />
                          <span className="text-xs sm:text-sm truncate font-medium">{option.label}</span>
                        </button>
                      );
                    })}
                  </nav>
                </CardContent>
              </Card>

              {/* Categories - Dynamic from DB */}
              <Card className="shadow-sm">
                <CardHeader className="pb-2 px-3 sm:px-6">
                  <CardTitle className="text-xs sm:text-sm font-semibold text-gray-700">الفئات</CardTitle>
                </CardHeader>
                <CardContent className="p-0">
                  <nav className="space-y-1 p-2">
                    <button
                      onClick={() => {
                        setSelectedCategory('all');
                        setIsSidebarOpen(false);
                      }}
                      className={`w-full flex items-center gap-2 sm:gap-3 px-3 sm:px-4 py-2 sm:py-3 rounded-lg transition-colors text-sm ${
                        selectedCategory === 'all'
                          ? 'bg-[#6b8afc]/10 text-[#6b8afc] font-semibold'
                          : 'text-gray-700 hover:bg-gray-50'
                      }`}
                    >
                      <HomeIcon className="w-4 h-4 sm:w-5 sm:h-5 flex-shrink-0" />
                      <span className="text-xs sm:text-sm truncate">الكل</span>
                    </button>
                    {categories.map((category) => {
                      const colors = CATEGORY_COLORS[category.name] || {
                        bg: 'bg-gray-100',
                        text: 'text-gray-700',
                        hover: 'hover:bg-gray-200',
                        selected: 'bg-gray-500 text-white',
                        icon: Package
                      };
                      
                      const CategoryIcon = colors.icon;
                      
                      return (
                        <button
                          key={category.id}
                          onClick={() => {
                            setSelectedCategory(category.id);
                            setSelectedPostType('all');
                            setIsSidebarOpen(false);
                          }}
                          className={`w-full flex items-center gap-2 sm:gap-3 px-3 sm:px-4 py-2 sm:py-3 rounded-lg transition-colors text-sm ${
                            selectedCategory === category.id
                              ? colors.selected
                              : `${colors.bg} ${colors.text} ${colors.hover}`
                          }`}
                        >
                          <CategoryIcon className="w-4 h-4 sm:w-5 sm:h-5 flex-shrink-0" />
                          <span className="text-xs sm:text-sm truncate font-medium">{CATEGORY_LABELS[category.name] || category.name}</span>
                        </button>
                      );
                    })}
                  </nav>
                </CardContent>
              </Card>

              {/* Quick Links */}
              <Card className="shadow-sm">
                <CardHeader className="pb-2 px-3 sm:px-6">
                  <CardTitle className="text-xs sm:text-sm font-semibold text-gray-700">روابط سريعة</CardTitle>
                </CardHeader>
                <CardContent className="p-0">
                  <nav className="space-y-1 p-2">
                    <button
                      onClick={() => navigate('/ai')}
                      className="w-full flex items-center gap-2 sm:gap-3 px-3 sm:px-4 py-2 sm:py-3 rounded-lg transition-colors text-sm text-gray-700 hover:bg-gray-50"
                    >
                      <Brain className="w-4 h-4 sm:w-5 sm:h-5 flex-shrink-0" />
                      <span className="text-xs sm:text-sm truncate">مساعد ذكي</span>
                    </button>
                    <button
                      onClick={() => navigate('/knowledge')}
                      className="w-full flex items-center gap-2 sm:gap-3 px-3 sm:px-4 py-2 sm:py-3 rounded-lg transition-colors text-sm text-gray-700 hover:bg-gray-50"
                    >
                      <BookOpen className="w-4 h-4 sm:w-5 sm:h-5 flex-shrink-0" />
                      <span className="text-xs sm:text-sm truncate">قاعدة المعرفة</span>
                    </button>
                  </nav>
                </CardContent>
              </Card>

              {/* User Info */}
              {user && (
                <Card className="shadow-sm hidden lg:block">
                  <CardContent className="p-3 sm:p-4">
                    <div className="flex items-center gap-2 sm:gap-3">
                      <Avatar className="w-10 h-10 sm:w-12 sm:h-12 flex-shrink-0">
                        <AvatarImage src={user.avatar_url} />
                        <AvatarFallback>
                          <User className="w-5 h-5 sm:w-6 sm:h-6" />
                        </AvatarFallback>
                      </Avatar>
                      <div className="flex-1 min-w-0">
                        <p className="text-xs sm:text-sm font-semibold text-gray-800 truncate">{user.name}</p>
                        <p className="text-xs text-gray-500 truncate">{user.email}</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              )}
            </div>
          </div>

          {/* Main Content */}
          <div className="lg:col-span-9 space-y-3 sm:space-y-4">
            {/* Search and Sort */}
            <Card className="shadow-sm">
              <CardContent className="p-3 sm:p-4">
                <div className="flex flex-col sm:flex-row gap-3 sm:gap-4">
                  {/* Search */}
                  <div className="flex-1 relative">
                    <Search className="absolute right-3 top-1/2 transform -translate-y-1/2 w-4 h-4 sm:w-5 sm:h-5 text-gray-400" />
                    <Input
                      placeholder="ابحث في المنشورات..."
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                      className="pr-9 sm:pr-10 text-sm"
                    />
                  </div>

                  {/* Sort Tabs */}
                  <Tabs value={sortBy} onValueChange={setSortBy} className="w-full sm:w-auto">
                    <TabsList className="grid grid-cols-3 w-full sm:w-auto h-9">
                      <TabsTrigger value="newest" className="gap-1 text-xs sm:text-sm px-2 sm:px-3">
                        <Sparkles className="w-3 h-3 sm:w-4 sm:h-4" />
                        <span className="hidden sm:inline">الأحدث</span>
                      </TabsTrigger>
                      <TabsTrigger value="most_engaged" className="gap-1 text-xs sm:text-sm px-2 sm:px-3">
                        <TrendingUp className="w-3 h-3 sm:w-4 sm:h-4" />
                        <span className="hidden sm:inline">الأكثر تفاعلاً</span>
                      </TabsTrigger>
                      <TabsTrigger value="most_viewed" className="gap-1 text-xs sm:text-sm px-2 sm:px-3">
                        <Eye className="w-3 h-3 sm:w-4 sm:h-4" />
                        <span className="hidden sm:inline">الأكثر مشاهدة</span>
                      </TabsTrigger>
                    </TabsList>
                  </Tabs>
                </div>
              </CardContent>
            </Card>

            {/* Quick Post */}
            {user?.approval_status === 'approved' && (
              <Card className="shadow-sm">
                <CardContent className="p-3 sm:p-4">
                  <div className="space-y-3">
                    {/* Post Type Selector */}
                    <div className="flex gap-1.5 sm:gap-2 mb-2 overflow-x-auto pb-1">
                      {POST_TYPE_OPTIONS.filter(opt => opt.value !== 'all').map((option) => {
                        const colors = POST_TYPE_COLORS[option.value] || POST_TYPE_COLORS.all;
                        
                        return (
                          <button
                            key={option.value}
                            onClick={() => {
                              setQuickPostType(option.value);
                              // Reset category when changing post type
                              if (option.value !== 'post') {
                                setQuickPostCategory('');
                              }
                            }}
                            className={`flex items-center gap-1.5 px-2.5 sm:px-3 py-1.5 sm:py-2 rounded-lg text-xs sm:text-sm transition-colors whitespace-nowrap flex-shrink-0 font-medium ${
                              quickPostType === option.value
                                ? colors.selected
                                : `${colors.bg} ${colors.text} ${colors.hover}`
                            }`}
                            disabled={isPostingQuick}
                          >
                            <option.icon className="w-3.5 h-3.5 sm:w-4 sm:h-4" />
                            {option.label}
                          </button>
                        );
                      })}
                    </div>

                    {/* Category Selector - Only for Post type */}
                    {quickPostType === 'post' && (
                      <div>
                        <select
                          value={quickPostCategory}
                          onChange={(e) => setQuickPostCategory(e.target.value)}
                          className="w-full p-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-[#6b8afc]"
                          disabled={isPostingQuick}
                        >
                          <option value="">اختر الفئة *</option>
                          {categories.map((cat) => (
                            <option key={cat.id} value={cat.id}>
                              {CATEGORY_LABELS[cat.name] || cat.name}
                            </option>
                          ))}
                        </select>
                      </div>
                    )}

                    <textarea
                      value={quickPostText}
                      onChange={(e) => setQuickPostText(e.target.value)}
                      placeholder={
                        quickPostType === 'question' 
                          ? 'اطرح سؤالك هنا...' 
                          : quickPostType === 'discussion'
                          ? 'ابدأ مناقشة...'
                          : 'شارك فكرة مع المجتمع...'
                      }
                      className="w-full p-2.5 sm:p-3 border border-gray-300 rounded-lg resize-none focus:outline-none focus:ring-2 focus:ring-[#6b8afc] text-sm"
                      rows={3}
                      disabled={isPostingQuick}
                    />
                    
                    <div className="space-y-2">
                      <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-2 sm:gap-3">
                        <div className="flex-1 flex gap-2">
                          <input
                            type="file"
                            id="quick-post-files"
                            accept="image/*,video/*"
                            multiple
                            onChange={(e) => {
                              const newFiles = Array.from(e.target.files);
                              setQuickPostFiles([...quickPostFiles, ...newFiles]);
                              e.target.value = ''; // Reset input for re-selection
                            }}
                            className="hidden"
                            disabled={isPostingQuick}
                          />
                          <label
                            htmlFor="quick-post-files"
                            className="flex-1 flex items-center justify-center gap-2 px-3 py-2 border border-gray-300 rounded-md cursor-pointer hover:bg-gray-50 transition-colors text-xs sm:text-sm"
                          >
                            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                            </svg>
                            {quickPostFiles.length === 0 ? 'اختر صور/فيديو' : `أضف المزيد (${quickPostFiles.length})`}
                          </label>
                          {quickPostFiles.length > 0 && (
                            <Button
                              type="button"
                              variant="outline"
                              size="sm"
                              onClick={() => setQuickPostFiles([])}
                              className="text-red-600 hover:text-red-700 hover:bg-red-50"
                            >
                              مسح الكل
                            </Button>
                          )}
                        </div>
                        <Button
                          onClick={handleQuickPost}
                          disabled={isPostingQuick || (!quickPostText.trim() && quickPostFiles.length === 0)}
                          className="bg-[#6b8afc] hover:bg-[#5a7aec] text-white w-full sm:w-auto"
                          size="sm"
                        >
                          {isPostingQuick ? 'جاري النشر...' : 'نشر'}
                        </Button>
                      </div>
                    </div>
                    
                    {quickPostFiles.length > 0 && (
                      <div className="space-y-2 max-h-48 overflow-y-auto">
                        <p className="text-xs text-gray-600 font-medium sticky top-0 bg-white py-1">
                          📎 {quickPostFiles.length} ملف(ات) محدد
                        </p>
                        <div className="space-y-1">
                          {quickPostFiles.map((file, idx) => (
                            <div key={idx} className="flex items-center justify-between gap-2 text-xs text-gray-600 bg-gray-50 p-2 rounded group hover:bg-gray-100 transition-colors">
                              <div className="flex items-center gap-2 flex-1 min-w-0">
                                {file.type.startsWith('image/') ? (
                                  <span className="text-blue-500">🖼️</span>
                                ) : (
                                  <span className="text-purple-500">🎥</span>
                                )}
                                <span className="truncate flex-1">{file.name}</span>
                                <span className="text-gray-400 text-[10px] whitespace-nowrap">
                                  {(file.size / (1024 * 1024)).toFixed(2)} MB
                                </span>
                              </div>
                              <button
                                type="button"
                                onClick={() => setQuickPostFiles(quickPostFiles.filter((_, i) => i !== idx))}
                                className="opacity-0 group-hover:opacity-100 text-red-500 hover:text-red-700 transition-opacity"
                                title="حذف"
                              >
                                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                                </svg>
                              </button>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </CardContent>
              </Card>
            )}

            {/* Top Advertisements Carousel */}
            {(() => {
              const topAds = advertisements.filter(ad => ad.position === 'top');
              console.log('🔝 Top Ads:', topAds.length, topAds.map(ad => ad.title));
              return topAds.length > 0 && (
                <AdvertisementCarousel 
                  ads={topAds}
                  size="large"
                  autoPlay={true}
                  interval={5000}
                />
              );
            })()}

            {/* Posts List */}
            {loading ? (
              <div className="flex justify-center py-12">
                <div className="spinner"></div>
              </div>
            ) : filteredPosts.length === 0 ? (
              <Card className="shadow-sm">
                <CardContent className="py-12 text-center text-gray-500">
                  لا توجد منشورات حالياً
                </CardContent>
              </Card>
            ) : (
              <div className="space-y-4">
                {/* Feed Advertisements Carousel at the beginning */}
                {(() => {
                  const feedAds = advertisements.filter(ad => ad.position === 'feed');
                  console.log('📰 Feed Ads:', feedAds.length, feedAds.map(ad => ad.title));
                  return feedAds.length > 0 && (
                    <AdvertisementCarousel 
                      ads={feedAds}
                      size="medium"
                      autoPlay={true}
                      interval={6000}
                    />
                  );
                })()}
                
                {filteredPosts.map((post, index) => (
                  <React.Fragment key={post.id}>
                  <Card className="shadow-sm hover:shadow-md transition-shadow">
                    <CardHeader className="pb-2 sm:pb-3 px-3 sm:px-6">
                      <div className="flex items-start gap-2 sm:gap-3">
                        <Avatar className="w-8 h-8 sm:w-10 sm:h-10 flex-shrink-0">
                          <AvatarImage src={getAuthorAvatar({ name: post.author_name, avatar_url: post.author_avatar })} />
                          <AvatarFallback>
                            <User className="w-4 h-4 sm:w-5 sm:h-5" />
                          </AvatarFallback>
                        </Avatar>
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-1.5 sm:gap-2 flex-wrap">
                            <p className="font-semibold text-gray-800 text-sm sm:text-base truncate">{post.author_name || post.author_email}</p>
                            {post.post_type && post.post_type !== 'post' && (
                              <Badge variant="outline" className="text-[10px] sm:text-xs gap-0.5 sm:gap-1 px-1.5 sm:px-2 py-0.5">
                                {post.post_type === 'question' && <><HelpCircle className="w-2.5 h-2.5 sm:w-3 sm:h-3" /> <span className="hidden sm:inline">استفسار</span><span className="sm:hidden">؟</span></>}
                                {post.post_type === 'discussion' && <><MessageSquare className="w-2.5 h-2.5 sm:w-3 sm:h-3" /> <span className="hidden sm:inline">مناقشة</span><span className="sm:hidden">💬</span></>}
                              </Badge>
                            )}
                            {post.category_id && (
                              (() => {
                                const category = categories.find(c => c.id === post.category_id);
                                if (!category) return null;
                                
                                const colors = CATEGORY_COLORS[category.name] || {
                                  bg: 'bg-gray-100',
                                  text: 'text-gray-700',
                                  icon: Package
                                };
                                
                                const CategoryIcon = colors.icon;
                                
                                return (
                                  <Badge className={`text-[10px] sm:text-xs px-1.5 sm:px-2 py-0.5 inline-flex gap-1 ${colors.bg} ${colors.text} border-0`}>
                                    <CategoryIcon className="w-2.5 h-2.5 sm:w-3 sm:h-3" />
                                    <span className="hidden sm:inline">{CATEGORY_LABELS[category.name] || category.name}</span>
                                  </Badge>
                                );
                              })()
                            )}
                          </div>
                          <p className="text-[10px] sm:text-xs text-gray-500">{formatDate(post.created_at)}</p>
                        </div>
                      </div>
                    </CardHeader>
                    <CardContent className="space-y-2 sm:space-y-3 px-3 sm:px-6 pb-3 sm:pb-6">
                      {/* Badge للمنشورات المثبتة */}
                      {post.is_pinned && (
                        <Badge variant="secondary" className="bg-[#6b8afc] text-white">
                          📌 مثبت
                        </Badge>
                      )}
                      
                      {post.title && (
                        <h3 className="text-base sm:text-lg font-bold text-gray-900 cursor-pointer hover:text-[#6b8afc] line-clamp-2"
                            onClick={() => navigate(`/post/${post.id}`, { state: { post } })}>
                          {post.title}
                        </h3>
                      )}
                      <div 
                        className="prose prose-sm max-w-none text-gray-700 cursor-pointer line-clamp-3"
                        onClick={(e) => {
                          // لا تنتقل للمنشور إذا تم النقر على رابط
                          if (e.target.tagName !== 'A') {
                            navigate(`/post/${post.id}`, { state: { post } });
                          }
                        }}
                        dir="rtl"
                      >
                        <ReactMarkdown
                          remarkPlugins={[remarkGfm]}
                          components={{
                            a: ({ node, ...props }) => (
                              <a
                                {...props}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="text-[#6b8afc] hover:underline"
                                onClick={(e) => e.stopPropagation()}
                              />
                            ),
                          }}
                        >
                          {post.body_markdown}
                        </ReactMarkdown>
                      </div>

                      {/* Attachments Preview - Twitter-like Grid */}
                      {post.attachments && post.attachments.length > 0 && (() => {
                        const images = post.attachments.filter(a => a.kind === 'image');
                        const videos = post.attachments.filter(a => a.kind === 'video');
                        const imageCount = images.length;
                        
                        return (
                          <div className="mt-3">
                            {/* Images Grid */}
                            {imageCount > 0 && (
                              <div className={`grid gap-1 ${
                                imageCount === 1 ? 'grid-cols-1' :
                                imageCount === 2 ? 'grid-cols-2' :
                                imageCount === 3 ? 'grid-cols-2' :
                                'grid-cols-2'
                              }`}>
                                {images.slice(0, 4).map((attachment, idx) => (
                                  <div 
                                    key={attachment.id}
                                    className={`relative ${
                                      imageCount === 3 && idx === 0 ? 'col-span-2' : ''
                                    } ${
                                      imageCount === 1 ? 'h-96' :
                                      imageCount === 3 && idx === 0 ? 'h-64' :
                                      'h-48'
                                    } overflow-hidden rounded-lg cursor-pointer group`}
                                    onClick={() => navigate(`/post/${post.id}`, { state: { post } })}
                                  >
                                    <img
                                      src={`${process.env.REACT_APP_BACKEND_URL}/api/attachments/${attachment.id}/download`}
                                      alt={attachment.title}
                                      className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                                      onError={(e) => {
                                        e.target.style.display = 'none';
                                        e.target.parentElement.style.display = 'none';
                                      }}
                                    />
                                    {idx === 3 && imageCount > 4 && (
                                      <div className="absolute inset-0 bg-black/60 flex items-center justify-center text-white text-2xl font-bold">
                                        +{imageCount - 4}
                                      </div>
                                    )}
                                  </div>
                                ))}
                              </div>
                            )}
                            
                            {/* Videos */}
                            {videos.length > 0 && (
                              <div className={`grid gap-2 ${imageCount > 0 ? 'mt-2' : ''} ${videos.length === 1 ? 'grid-cols-1' : 'grid-cols-2'}`}>
                                {videos.map((attachment) => (
                                  <div key={attachment.id} className="relative w-full h-48 bg-black rounded-lg overflow-hidden cursor-pointer group"
                                       onClick={() => navigate(`/post/${post.id}`, { state: { post } })}>
                                    <video
                                      className="w-full h-full object-cover"
                                      src={`${process.env.REACT_APP_BACKEND_URL}/api/attachments/${attachment.id}/download`}
                                      preload="metadata"
                                    />
                                    <div className="absolute inset-0 bg-black/40 flex items-center justify-center group-hover:bg-black/50 transition-colors">
                                      <div className="w-12 h-12 bg-white/90 rounded-full flex items-center justify-center">
                                        <div className="w-0 h-0 border-t-6 border-t-transparent border-l-10 border-l-gray-800 border-b-6 border-b-transparent mr-1"></div>
                                      </div>
                                    </div>
                                    <span className="absolute bottom-2 right-2 text-xs bg-black/70 text-white px-2 py-1 rounded flex items-center gap-1">
                                      <Video className="w-3 h-3" />
                                      فيديو
                                    </span>
                                  </div>
                                ))}
                              </div>
                            )}
                          </div>
                        );
                      })()}

                      {/* Post Stats and Actions */}
                      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between pt-2 sm:pt-3 border-t border-gray-200 gap-2">
                        <div className="flex items-center gap-3 sm:gap-4 text-xs sm:text-sm text-gray-600">
                          <button
                            onClick={() => handleReaction(post.id, 'like', post.user_reaction)}
                            className={`flex items-center gap-1 hover:text-[#6b8afc] transition-colors ${
                              post.user_reaction === 'like' ? 'text-[#6b8afc] font-semibold' : ''
                            }`}
                            disabled={user?.approval_status !== 'approved'}
                          >
                            <ThumbsUp className={`w-3.5 h-3.5 sm:w-4 sm:h-4 ${post.user_reaction === 'like' ? 'fill-current' : ''}`} />
                            <span>{getTotalReactions(post.reactions) || 0}</span>
                          </button>
                          
                          <button
                            onClick={() => navigate(`/post/${post.id}`, { state: { post } })}
                            className="flex items-center gap-1 hover:text-[#6b8afc] transition-colors"
                          >
                            <MessageCircle className="w-3.5 h-3.5 sm:w-4 sm:h-4" />
                            <span>{post.comments_count || 0}</span>
                          </button>
                          
                          <div className="flex items-center gap-1">
                            <Eye className="w-3.5 h-3.5 sm:w-4 sm:h-4" />
                            <span>{post.views_count || 0}</span>
                          </div>
                        </div>

                        <Button
                          onClick={() => navigate(`/post/${post.id}`, { state: { post } })}
                          variant="ghost"
                          size="sm"
                          className="text-[#6b8afc] hover:text-[#5a7aec] text-xs sm:text-sm px-2 h-8"
                        >
                          اقرأ المزيد
                        </Button>
                      </div>
                    </CardContent>
                  </Card>
                  
                  {/* إضافة إعلان بعد كل 5 منشورات */}
                  {(index + 1) % 5 === 0 && advertisements.length > 0 && (
                    <Advertisement 
                      ad={advertisements[Math.floor((index + 1) / 5) % advertisements.length]} 
                      size={advertisements[Math.floor((index + 1) / 5) % advertisements.length]?.banner_size || 'medium'}
                    />
                  )}
                  </React.Fragment>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
      <Footer />
    </div>
  );
};

export default HomeFeed;
