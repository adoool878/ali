import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth, axiosInstance } from '../App';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Avatar, AvatarFallback, AvatarImage } from '../components/ui/avatar';
import { Badge } from '../components/ui/badge';
import { Home as HomeIcon, PlusCircle, Brain, User, LogOut, Shield, AlertCircle, BookOpen, MessageSquare, TrendingUp, Sparkles, Users, FileText, GraduationCap, HelpCircle, Globe, ThumbsUp, MessageCircle, Eye } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import { toast } from 'sonner';

const CATEGORY_LABELS = {
  ecommerce: 'التجارة الإلكترونية',
  e_marketing: 'التسويق الإلكتروني',
  ai: 'الذكاء الاصطناعي',
  affiliate: 'التسويق بالعمولة',
  learning: 'التعلم والتطوير',
  useful_links: 'روابط مفيدة',
};

const HomeFeed = () => {
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const [posts, setPosts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [loading, setLoading] = useState(true);
  const [sortBy, setSortBy] = useState('newest'); // newest, most_viewed, most_engaged
  
  // Quick Post states
  const [quickPostText, setQuickPostText] = useState('');
  const [quickPostFile, setQuickPostFile] = useState(null);
  const [isPostingQuick, setIsPostingQuick] = useState(false);

  useEffect(() => {
    if (user?.approval_status === 'pending') {
      navigate('/pending');
      return;
    }
    if (user?.approval_status === 'suspended') {
      toast.error('حسابك معلّق مؤقتًا');
    }
    fetchCategories();
    fetchPosts();
  }, [user, navigate]);

  useEffect(() => {
    fetchPosts(selectedCategory === 'all' ? '' : selectedCategory, sortBy);
  }, [sortBy]);

  const fetchCategories = async () => {
    try {
      const { data } = await axiosInstance.get('/categories');
      setCategories(data);
    } catch (error) {
      console.error(error);
    }
  };

  const fetchPosts = async (category = '', sort = sortBy) => {
    try {
      const params = { sort_by: sort };
      if (category) params.category = category;
      
      const { data } = await axiosInstance.get('/posts', { params });
      
      // Fetch attachments for each post
      const postsWithData = await Promise.all(
        data.map(async (post) => {
          try {
            const attachmentsRes = await axiosInstance.get(`/posts/${post.id}/attachments`);
            return { ...post, attachments: attachmentsRes.data };
          } catch {
            return { ...post, attachments: [] };
          }
        })
      );
      
      setPosts(postsWithData);
    } catch (error) {
      toast.error('حدث خطأ في تحميل المنشورات');
    } finally {
      setLoading(false);
    }
  };

  const handleQuickPost = async () => {
    if (!quickPostText.trim() && !quickPostFile) {
      toast.error('يرجى إضافة نص أو ملف');
      return;
    }

    // Check file size BEFORE creating post
    if (quickPostFile) {
      if (quickPostFile.type.startsWith('video/') && quickPostFile.size > 200 * 1024 * 1024) {
        toast.error('حجم الفيديو كبير جداً (أقصى حد 200MB). يرجى ضغط الفيديو أولاً.');
        return;
      }
      if (quickPostFile.type.startsWith('image/') && quickPostFile.size > 5 * 1024 * 1024) {
        toast.error('حجم الصورة كبير جداً (أقصى حد 5MB)');
        return;
      }
    }

    setIsPostingQuick(true);
    
    // Show upload toast
    const uploadToastId = quickPostFile 
      ? toast.loading(`جاري رفع ${quickPostFile.type.startsWith('video/') ? 'الفيديو' : 'الصورة'}... قد يستغرق هذا بضع ثوانٍ`)
      : null;

    try {
      // Create post
      const { data: newPost } = await axiosInstance.post('/posts', {
        title: null,
        body_markdown: quickPostText || 'منشور سريع',
        category_id: null,
        tags: [],
        visibility: 'members'
      });

      // Upload file if exists
      if (quickPostFile) {
        const formData = new FormData();
        formData.append('file', quickPostFile);
        
        // Increase timeout for large files
        const timeoutMs = quickPostFile.size > 50 * 1024 * 1024 ? 300000 : 60000; // 5 min for large, 1 min for small
        
        await axiosInstance.post(
          `/posts/${newPost.id}/attachments/upload`, 
          formData,
          {
            headers: {
              'Content-Type': 'multipart/form-data'
            },
            timeout: timeoutMs,
            onUploadProgress: (progressEvent) => {
              const percentCompleted = Math.round((progressEvent.loaded * 100) / progressEvent.total);
              if (uploadToastId) {
                toast.loading(`جاري الرفع... ${percentCompleted}%`, { id: uploadToastId });
              }
            }
          }
        );
        
        if (uploadToastId) {
          toast.success('تم رفع الملف بنجاح!', { id: uploadToastId });
        }
      }

      toast.success('تم نشر المنشور بنجاح! 🎉');
      setQuickPostText('');
      setQuickPostFile(null);
      fetchPosts(selectedCategory === 'all' ? '' : selectedCategory, sortBy);
    } catch (error) {
      console.error('Error in quick post:', error);
      if (uploadToastId) {
        toast.error('فشل رفع الملف', { id: uploadToastId });
      }
      
      if (error.code === 'ECONNABORTED' || error.message.includes('timeout')) {
        toast.error('انتهت مهلة الرفع. الملف كبير جداً أو الاتصال بطيء. حاول ضغط الفيديو أولاً.');
      } else {
        toast.error(error.response?.data?.detail || 'حدث خطأ في النشر. حاول مرة أخرى.');
      }
    } finally {
      setIsPostingQuick(false);
    }
  };

  const getAuthorName = (post) => {
    return post.author_name || post.author?.name || post.author_email || 'مستخدم';
  };

  const getAuthorAvatar = (post) => {
    // أولوية للـ avatar من الـ response
    if (post.author_avatar) return post.author_avatar;
    if (post.author?.avatar) return post.author.avatar;
    
    // Default avatars based on gender
    if (post.author?.gender === 'male') return 'https://api.dicebear.com/7.x/avataaars/svg?seed=male';
    if (post.author?.gender === 'female') return 'https://api.dicebear.com/7.x/avataaars/svg?seed=female';
    return 'https://api.dicebear.com/7.x/avataaars/svg?seed=default';
  };

  const handleCategoryChange = (value) => {
    setSelectedCategory(value);
    fetchPosts(value === "all" ? "" : value);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-yellow-50" data-testid="home-feed">
      {/* Header */}
      <header className="bg-white shadow-md border-b-2 border-[#6b8afc]/20 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 py-4 flex justify-between items-center">
          <div className="flex items-center gap-3">
            <HomeIcon className="w-6 h-6 text-[#6b8afc]" />
            <h1 className="text-2xl font-bold text-[#6b8afc]">مجتمع عادل الأكاديمي</h1>
          </div>
          <div className="flex items-center gap-3">
            {(user?.role === 'admin' || user?.role === 'moderator') && (
              <Button
                onClick={() => navigate('/admin')}
                data-testid="admin-dashboard-btn"
                variant="outline"
                size="sm"
                className="gap-2"
              >
                <Shield className="w-4 h-4" />
                لوحة التحكم
              </Button>
            )}
            <Button
              onClick={() => navigate('/knowledge')}
              data-testid="knowledge-base-btn"
              variant="outline"
              size="sm"
              className="gap-2"
            >
              <BookOpen className="w-4 h-4" />
              قاعدة المعرفة
            </Button>
            <Button
              onClick={() => navigate('/ai')}
              data-testid="ai-assistant-btn"
              variant="outline"
              size="sm"
              className="gap-2"
            >
              <Brain className="w-4 h-4" />
              المساعد الذكي
            </Button>
            <Button
              onClick={() => navigate('/profile')}
              data-testid="profile-btn"
              variant="outline"
              size="sm"
            >
              <User className="w-4 h-4" />
            </Button>
            <Button
              onClick={logout}
              data-testid="logout-btn"
              variant="ghost"
              size="sm"
            >
              <LogOut className="w-4 h-4" />
            </Button>
          </div>
        </div>
      </header>

      {/* Suspended Alert */}
      {user?.approval_status === 'suspended' && (
        <div className="bg-red-50 border-b border-red-200 px-4 py-3" data-testid="suspended-alert">
          <div className="max-w-7xl mx-auto flex items-center gap-3 text-red-800">
            <AlertCircle className="w-5 h-5" />
            <span>حسابك معلّق مؤقتًا. يمكنك القراءة فقط.</span>
          </div>
        </div>
      )}

      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="grid md:grid-cols-4 gap-6">
          {/* Sidebar */}
          <div className="md:col-span-1 space-y-4">
            {/* Quick Post */}
            {user?.approval_status === 'approved' && (
              <Card className="shadow-lg border-2 border-[#6b8afc]/20">
                <CardHeader className="pb-3">
                  <CardTitle className="text-lg text-[#6b8afc]">منشور سريع</CardTitle>
                  <CardDescription className="text-xs">
                    شارك فكرة أو صورة بسرعة
                    <br />
                    💡 للفيديو: يُفضل أقل من 50 MB للرفع السريع
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-3">
                  <textarea
                    value={quickPostText}
                    onChange={(e) => setQuickPostText(e.target.value)}
                    placeholder="ما الذي تفكر به؟"
                    className="w-full p-3 border rounded-lg resize-none text-sm"
                    rows={3}
                    disabled={isPostingQuick}
                  />
                  
                  <div className="space-y-2">
                    <Input
                      type="file"
                      accept="image/*,video/*"
                      onChange={(e) => setQuickPostFile(e.target.files[0])}
                      className="text-xs"
                      disabled={isPostingQuick}
                    />
                    {quickPostFile && (
                      <div className="text-xs space-y-1">
                        <p className="text-gray-700 font-medium">📎 {quickPostFile.name}</p>
                        <p className={`${
                          (quickPostFile.type.startsWith('video/') && quickPostFile.size > 50 * 1024 * 1024) ||
                          (quickPostFile.type.startsWith('image/') && quickPostFile.size > 5 * 1024 * 1024)
                            ? 'text-orange-600 font-semibold'
                            : 'text-gray-500'
                        }`}>
                          الحجم: {(quickPostFile.size / (1024 * 1024)).toFixed(2)} MB
                          {quickPostFile.type.startsWith('video/') && (
                            quickPostFile.size > 50 * 1024 * 1024 
                              ? ' ⚠️ كبير - قد يستغرق دقائق'
                              : ' ✅ حجم مناسب'
                          )}
                          {quickPostFile.type.startsWith('image/') && ' (أقصى حد: 5 MB)'}
                        </p>
                        {quickPostFile.type.startsWith('video/') && quickPostFile.size > 100 * 1024 * 1024 && (
                          <p className="text-red-600 font-semibold">
                            ⚠️ تحذير: الفيديو كبير جداً! يُنصح بضغطه أولاً
                          </p>
                        )}
                      </div>
                    )}
                  </div>

                  <Button
                    onClick={handleQuickPost}
                    disabled={isPostingQuick || (!quickPostText.trim() && !quickPostFile)}
                    className="w-full bg-[#6b8afc] hover:bg-[#5a7aec] text-white"
                    size="sm"
                  >
                    {isPostingQuick ? 'جاري النشر...' : '🚀 نشر'}
                  </Button>
                </CardContent>
              </Card>
            )}

            {user?.approval_status === 'approved' && (
              <Button
                onClick={() => navigate('/create-post')}
                data-testid="create-post-btn"
                className="w-full bg-[#6b8afc] hover:bg-[#5a7aec] text-white gap-2 shadow-lg"
              >
                <PlusCircle className="w-5 h-5" />
                منشور جديد
              </Button>
            )}

            <Card>
              <CardHeader>
                <CardTitle className="text-lg">الفئات</CardTitle>
              </CardHeader>
              <CardContent>
                <Select value={selectedCategory || "all"} onValueChange={handleCategoryChange}>
                  <SelectTrigger data-testid="category-filter">
                    <SelectValue placeholder="كل الفئات" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">كل الفئات</SelectItem>
                    {categories.map((cat) => (
                      <SelectItem key={cat.id} value={cat.id}>
                        {CATEGORY_LABELS[cat.name] || cat.name}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </CardContent>
            </Card>
          </div>

          {/* Posts Feed */}
          <div className="md:col-span-3 space-y-4">
            {/* Sort Tabs */}
            <Card className="shadow-lg">
              <CardContent className="p-4">
                <div className="flex gap-2 flex-wrap">
                  <Button
                    onClick={() => setSortBy('newest')}
                    variant={sortBy === 'newest' ? 'default' : 'outline'}
                    className={sortBy === 'newest' ? 'bg-[#6b8afc] hover:bg-[#5a7aec]' : ''}
                    size="sm"
                  >
                    🆕 الأحدث
                  </Button>
                  <Button
                    onClick={() => setSortBy('most_engaged')}
                    variant={sortBy === 'most_engaged' ? 'default' : 'outline'}
                    className={sortBy === 'most_engaged' ? 'bg-[#6b8afc] hover:bg-[#5a7aec]' : ''}
                    size="sm"
                  >
                    💬 الأكثر تفاعلاً
                  </Button>
                  <Button
                    onClick={() => setSortBy('most_viewed')}
                    variant={sortBy === 'most_viewed' ? 'default' : 'outline'}
                    className={sortBy === 'most_viewed' ? 'bg-[#6b8afc] hover:bg-[#5a7aec]' : ''}
                    size="sm"
                  >
                    👁️ الأكثر مشاهدة
                  </Button>
                </div>
              </CardContent>
            </Card>

            {loading ? (
              <div className="flex justify-center py-12">
                <div className="spinner"></div>
              </div>
            ) : posts.length === 0 ? (
              <Card>
                <CardContent className="py-12 text-center text-gray-500">
                  لا توجد منشورات حاليًا
                </CardContent>
              </Card>
            ) : (
              posts.map((post) => (
                <Card
                  key={post.id}
                  className="card-hover cursor-pointer"
                  onClick={() => navigate(`/posts/${post.id}`)}
                  data-testid={`post-card-${post.id}`}
                >
                  <CardHeader>
                    <div className="flex items-center gap-3 mb-3">
                      <Avatar className="w-10 h-10">
                        <AvatarImage src={getAuthorAvatar(post)} alt={post.author_email || 'مستخدم'} />
                        <AvatarFallback>
                          <User className="w-5 h-5" />
                        </AvatarFallback>
                      </Avatar>
                      <div className="flex-1">
                        {post.title && <CardTitle className="text-xl">{post.title}</CardTitle>}
                        <CardDescription>
                          بواسطة {getAuthorName(post)} •{' '}
                          {new Date(post.created_at).toLocaleDateString('ar-EG', {
                            year: 'numeric',
                            month: 'long',
                            day: 'numeric'
                          })}
                          {/* عدد المشاهدات والتعليقات */}
                          {(post.views_count > 0 || post.comments_count > 0) && (
                            <span className="mr-2">
                              {post.views_count > 0 && `• 👁️ ${post.views_count}`}
                              {post.comments_count > 0 && ` • 💬 ${post.comments_count}`}
                            </span>
                          )}
                        </CardDescription>
                      </div>
                    </div>
                  </CardHeader>
                  <CardContent>
                    <div className="prose prose-sm max-w-none line-clamp-3">
                      <ReactMarkdown>{post.body_markdown.substring(0, 200) + '...'}</ReactMarkdown>
                    </div>
                    
                    {/* Show first image attachment as preview */}
                    {post.attachments && post.attachments.length > 0 && post.attachments.some(a => a.kind === 'image') && (
                      <div className="mt-4 rounded-lg overflow-hidden border border-gray-200">
                        <img
                          src={`${process.env.REACT_APP_BACKEND_URL}/api/attachments/${post.attachments.find(a => a.kind === 'image').id}/download`}
                          alt="معاينة"
                          className="w-full h-48 object-cover"
                        />
                      </div>
                    )}
                    
                    {/* Show first video attachment as preview */}
                    {post.attachments && post.attachments.length > 0 && post.attachments.some(a => a.kind === 'video') && (
                      <div className="mt-4 rounded-lg overflow-hidden border border-gray-200">
                        <video
                          controls
                          className="w-full max-h-64 object-contain bg-black"
                          preload="metadata"
                        >
                          <source
                            src={`${process.env.REACT_APP_BACKEND_URL}/api/attachments/${post.attachments.find(a => a.kind === 'video').id}/download`}
                            type={post.attachments.find(a => a.kind === 'video').mime_type || 'video/mp4'}
                          />
                          المتصفح لا يدعم عرض الفيديو
                        </video>
                      </div>
                    )}
                    
                    {post.tags.length > 0 && (
                      <div className="flex gap-2 mt-4 flex-wrap">
                        {post.tags.map((tag, idx) => (
                          <span
                            key={idx}
                            className="text-xs bg-[#6b8afc]/10 text-[#6b8afc] px-3 py-1 rounded-full font-medium"
                          >
                            #{tag}
                          </span>
                        ))}
                      </div>
                    )}
                    
                    {/* Reactions */}
                    {post.reactions && (
                      <div className="flex gap-3 mt-4 pt-4 border-t">
                        {Object.entries(post.reactions).map(([type, count]) => {
                          if (count === 0) return null;
                          const icons = {
                            like: '👍',
                            love: '❤️',
                            fire: '🔥',
                            idea: '💡',
                            clap: '👏'
                          };
                          return (
                            <div key={type} className="flex items-center gap-1 text-sm">
                              <span>{icons[type]}</span>
                              <span className="font-medium text-gray-700">{count}</span>
                            </div>
                          );
                        })}
                      </div>
                    )}
                  </CardContent>
                </Card>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default HomeFeed;
