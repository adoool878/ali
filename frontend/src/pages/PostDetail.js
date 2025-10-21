import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, useLocation } from 'react-router-dom';
import { useAuth, axiosInstance } from '../App';
import { Button } from '../components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Textarea } from '../components/ui/textarea.jsx';
import { Avatar, AvatarFallback, AvatarImage } from '../components/ui/avatar';
import { Badge } from '../components/ui/badge';
import { ArrowLeft, MessageSquare, Download, Image as ImageIcon, FileText, Video, User as UserIcon, Trash2, Share2, Copy, ThumbsUp, Eye, Pin, PinOff } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { toast } from 'sonner';

const PostDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const location = useLocation();
  const { user } = useAuth();
  const [post, setPost] = useState(location.state?.post || null); // استخدم البيانات الممررة أولاً
  const [postAuthor, setPostAuthor] = useState(null);
  const [comments, setComments] = useState([]);
  const [attachments, setAttachments] = useState([]);
  const [newComment, setNewComment] = useState('');
  const [loading, setLoading] = useState(!location.state?.post); // إذا كانت البيانات موجودة، لا نحتاج loading
  const [reactions, setReactions] = useState({ like: 0, love: 0, fire: 0, idea: 0, clap: 0 });
  const [userReaction, setUserReaction] = useState(null);

  useEffect(() => {
    // إذا لم يكن المستخدم مسجلاً، إعادة توجيهه لصفحة التسجيل
    if (!user) {
      toast.error('يجب تسجيل الدخول لمشاهدة المنشورات');
      navigate('/auth');
      return;
    }

    // إذا لم تكن البيانات موجودة، اجلبها من الـ API
    if (!post) {
      fetchPost();
    } else {
      // إذا كانت البيانات موجودة، استخدم البيانات من المنشور مباشرة
      setReactions(post.reactions || { like: 0, love: 0, fire: 0, idea: 0, clap: 0 });
      setUserReaction(post.user_reaction);
    }
    
    fetchComments();
    fetchAttachments();
    
    // جلب reactions محدثة في الخلفية
    if (post) {
      fetchReactions();
    }
    
    // تسجيل المشاهدة
    registerView();
  }, [id, user, navigate]);

  const registerView = async () => {
    try {
      await axiosInstance.post(`/posts/${id}/view`);
    } catch (error) {
      // Silent fail - not critical
    }
  };

  const fetchReactions = async () => {
    try {
      const { data } = await axiosInstance.get(`/posts/${id}/reactions`);
      setReactions(data.reactions);
      setUserReaction(data.user_reaction);
    } catch (error) {
      console.error('Error fetching reactions:', error);
    }
  };

  const handleReaction = async (type) => {
    try {
      if (userReaction === type) {
        // إلغاء التفاعل
        await axiosInstance.delete(`/posts/${id}/react`);
        setUserReaction(null);
      } else {
        // إضافة أو تغيير التفاعل
        await axiosInstance.post(`/posts/${id}/react?reaction_type=${type}`);
        setUserReaction(type);
      }
      // إعادة جلب التفاعلات
      fetchReactions();
    } catch (error) {
      toast.error('حدث خطأ في التفاعل');
    }
  };

  const fetchPost = async () => {
    try {
      const { data } = await axiosInstance.get(`/posts/${id}`);
      setPost(data);
      
      // Fetch post author
      try {
        const authorRes = await axiosInstance.get(`/users/${data.author_id}`);
        setPostAuthor(authorRes.data);
      } catch (error) {
        console.error(error);
      }
    } catch (error) {
      toast.error('حدث خطأ في تحميل المنشور');
    } finally {
      setLoading(false);
    }
  };

  const fetchComments = async () => {
    try {
      const { data } = await axiosInstance.get(`/posts/${id}/comments`);
      
      // Fetch author info for each comment
      const commentsWithAuthors = await Promise.all(
        data.map(async (comment) => {
          try {
            const authorRes = await axiosInstance.get(`/users/${comment.author_id}`);
            return { ...comment, author: authorRes.data };
          } catch {
            return { ...comment, author: null };
          }
        })
      );
      
      setComments(commentsWithAuthors);
    } catch (error) {
      console.error(error);
    }
  };

  const getAuthorAvatar = (author) => {
    if (author?.avatar) return author.avatar;
    if (author?.gender === 'male') return 'https://api.dicebear.com/7.x/avataaars/svg?seed=male';
    if (author?.gender === 'female') return 'https://api.dicebear.com/7.x/avataaars/svg?seed=female';
    return 'https://api.dicebear.com/7.x/avataaars/svg?seed=default';
  };

  const getAuthorName = (author) => {
    return author?.name || 'مستخدم';
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('ar-EG', {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    });
  };

  const fetchAttachments = async () => {
    try {
      const { data } = await axiosInstance.get(`/posts/${id}/attachments`);
      setAttachments(data);
    } catch (error) {
      console.error(error);
    }
  };

  const handleAddComment = async () => {
    if (!newComment.trim()) return;
    if (user?.approval_status !== 'approved') {
      toast.error('لا يمكنك التعليق حاليًا');
      return;
    }

    try {
      const { data } = await axiosInstance.post(`/posts/${id}/comments`, {
        body_markdown: newComment,
      });
      setComments([data, ...comments]);
      setNewComment('');
      toast.success('تم إضافة التعليق');
    } catch (error) {
      toast.error('حدث خطأ في إضافة التعليق');
    }
  };

  const handleDeletePost = async () => {
    if (!window.confirm('هل أنت متأكد من حذف هذا المنشور؟ لا يمكن التراجع عن هذا الإجراء.')) {
      return;
    }

    try {
      await axiosInstance.delete(`/posts/${id}`);
      toast.success('تم حذف المنشور بنجاح');
      navigate('/home');
    } catch (error) {
      toast.error(error.response?.data?.detail || 'حدث خطأ في حذف المنشور');
    }
  };

  const handlePinPost = async () => {
    try {
      if (post.is_pinned) {
        await axiosInstance.delete(`/posts/${id}/pin`);
        toast.success('تم إلغاء تثبيت المنشور');
        setPost({ ...post, is_pinned: false });
      } else {
        await axiosInstance.post(`/posts/${id}/pin`);
        toast.success('تم تثبيت المنشور بنجاح');
        setPost({ ...post, is_pinned: true });
      }
    } catch (error) {
      toast.error(error.response?.data?.detail || 'حدث خطأ في تثبيت المنشور');
    }
  };

  // التحقق من صلاحية الحذف
  const canDeletePost = () => {
    if (!user || !post) return false;
    return user.id === post.author_id || user.role === 'admin';
  };

  // التحقق من صلاحية التثبيت
  const canPinPost = () => {
    if (!user || !post) return false;
    return user.role === 'admin' || user.role === 'moderator';
  };

  const handleShare = (platform) => {
    const postUrl = window.location.href;
    const title = post?.title || 'منشور من مجتمع عادل الأكاديمي';
    
    let shareUrl = '';
    
    switch(platform) {
      case 'whatsapp':
        shareUrl = `https://wa.me/?text=${encodeURIComponent(title + ' ' + postUrl)}`;
        break;
      case 'twitter':
        shareUrl = `https://twitter.com/intent/tweet?text=${encodeURIComponent(title)}&url=${encodeURIComponent(postUrl)}`;
        break;
      case 'linkedin':
        shareUrl = `https://www.linkedin.com/sharing/share-offsite/?url=${encodeURIComponent(postUrl)}`;
        break;
      case 'copy':
        navigator.clipboard.writeText(postUrl);
        toast.success('تم نسخ الرابط!');
        return;
      default:
        return;
    }
    
    if (shareUrl) {
      window.open(shareUrl, '_blank', 'noopener,noreferrer');
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-emerald-50 via-white to-sky-50">
        <div className="spinner"></div>
      </div>
    );
  }

  if (!post) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-emerald-50 via-white to-sky-50">
        <Card>
          <CardContent className="py-12 text-center text-gray-500">
            لم يتم العثور على المنشور
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-emerald-50 via-white to-sky-50" data-testid="post-detail">
      <div className="max-w-4xl mx-auto px-4 py-8">
        <Button
          onClick={() => navigate(-1)}
          data-testid="back-button"
          variant="ghost"
          className="mb-6 gap-2"
        >
          <ArrowLeft className="w-4 h-4" />
          عودة
        </Button>

        {/* Post Card */}
        <Card className="shadow-xl mb-8">
          <CardHeader>
            <div className="flex items-center gap-3 mb-4">
              <Avatar className="w-12 h-12">
                <AvatarImage src={getAuthorAvatar(postAuthor)} alt={post.author_email || 'مستخدم'} />
                <AvatarFallback>
                  <UserIcon className="w-6 h-6" />
                </AvatarFallback>
              </Avatar>
              <div className="flex-1">
                <CardTitle className="text-3xl">{post.title}</CardTitle>
                <CardDescription className="text-base">
                  بواسطة {getAuthorName(postAuthor)} •{' '}
                  {formatDate(post.created_at)}
                </CardDescription>
              </div>
              <div className="flex gap-2">
                {canPinPost() && (
                  <Button
                    onClick={handlePinPost}
                    variant="outline"
                    size="sm"
                    className="gap-2"
                    data-testid="pin-post-button"
                  >
                    {post.is_pinned ? (
                      <>
                        <PinOff className="w-4 h-4" />
                        إلغاء التثبيت
                      </>
                    ) : (
                      <>
                        <Pin className="w-4 h-4" />
                        تثبيت
                      </>
                    )}
                  </Button>
                )}
                {canDeletePost() && (
                  <Button
                    onClick={handleDeletePost}
                    variant="destructive"
                    size="sm"
                    className="gap-2"
                    data-testid="delete-post-button"
                  >
                    <Trash2 className="w-4 h-4" />
                    حذف
                  </Button>
                )}
              </div>
            </div>
            {/* Badge للمنشورات المثبتة */}
            {post.is_pinned && (
              <Badge className="bg-[#6b8afc] text-white mb-4">
                📌 منشور مثبت
              </Badge>
            )}
          </CardHeader>
          <CardContent>
            <div className="prose prose-lg max-w-none" dir="rtl">
              <ReactMarkdown 
                remarkPlugins={[remarkGfm]}
                components={{
                  a: ({ node, ...props }) => (
                    <a
                      {...props}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-[#6b8afc] hover:underline"
                    />
                  ),
                }}
              >
                {post.body_markdown}
              </ReactMarkdown>
            </div>

            {/* Attachments Section */}
            {attachments.length > 0 && (
              <div className="mt-6 pt-6 border-t border-gray-200">
                <h3 className="text-lg font-semibold mb-4">المرفقات</h3>
                <div className="grid md:grid-cols-2 gap-4">
                  {attachments.map((attachment) => (
                    <div key={attachment.id} data-testid={`attachment-${attachment.id}`}>
                      {/* Image Attachment */}
                      {attachment.kind === 'image' && (
                        <div className="rounded-lg overflow-hidden border border-gray-200">
                          <img
                            src={`${process.env.REACT_APP_BACKEND_URL}/api/attachments/${attachment.id}/download`}
                            alt={attachment.title || 'صورة'}
                            className="w-full h-auto object-cover cursor-pointer hover:opacity-90 transition"
                            onClick={() => window.open(`${process.env.REACT_APP_BACKEND_URL}/api/attachments/${attachment.id}/download`, '_blank')}
                          />
                          <div className="p-3 bg-gray-50">
                            <p className="text-sm font-medium">{attachment.title || 'صورة'}</p>
                            <p className="text-xs text-gray-500">
                              {attachment.file_size ? `${(attachment.file_size / 1024 / 1024).toFixed(2)} MB` : ''}
                            </p>
                          </div>
                        </div>
                      )}

                      {/* Video Attachment */}
                      {attachment.kind === 'video' && (
                        <div className="rounded-lg overflow-hidden border border-gray-200">
                          <video
                            controls
                            className="w-full h-auto"
                            preload="metadata"
                          >
                            <source
                              src={`${process.env.REACT_APP_BACKEND_URL}/api/attachments/${attachment.id}/download`}
                              type={attachment.mime_type || 'video/mp4'}
                            />
                            متصفحك لا يدعم عرض الفيديو
                          </video>
                          <div className="p-3 bg-gray-50">
                            <p className="text-sm font-medium">{attachment.title || 'فيديو'}</p>
                            <p className="text-xs text-gray-500">
                              {attachment.file_size ? `${(attachment.file_size / 1024 / 1024).toFixed(2)} MB` : ''}
                            </p>
                          </div>
                        </div>
                      )}

                      {/* PDF Attachment */}
                      {attachment.kind === 'pdf' && (
                        <div className="border rounded-lg p-4 flex items-center justify-between hover:bg-gray-50 transition">
                          <div className="flex items-center gap-3">
                            <FileText className="w-8 h-8 text-red-500" />
                            <div>
                              <p className="text-sm font-medium">{attachment.title || 'ملف PDF'}</p>
                              <p className="text-xs text-gray-500">
                                {attachment.file_size ? `${(attachment.file_size / 1024 / 1024).toFixed(2)} MB` : ''}
                              </p>
                            </div>
                          </div>
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => window.open(`${process.env.REACT_APP_BACKEND_URL}/api/attachments/${attachment.id}/download`, '_blank')}
                            data-testid={`download-${attachment.id}`}
                          >
                            <Download className="w-4 h-4 ml-2" />
                            تحميل
                          </Button>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {post.tags.length > 0 && (
              <div className="flex gap-2 mt-6 flex-wrap">
                {post.tags.map((tag, idx) => (
                  <span
                    key={idx}
                    className="text-sm bg-emerald-100 text-emerald-800 px-4 py-2 rounded-full"
                  >
                    #{tag}
                  </span>
                ))}
              </div>
            )}
          </CardContent>
        </Card>

        {/* Post Stats & Share */}
        <Card className="shadow-lg mb-6">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              {/* Stats */}
              <div className="flex items-center gap-6 text-sm text-gray-600">
                <div className="flex items-center gap-2">
                  <Eye className="w-4 h-4" />
                  <span>{post.views_count || 0} مشاهدة</span>
                </div>
                <div className="flex items-center gap-2">
                  <MessageSquare className="w-4 h-4" />
                  <span>{comments.length} تعليق</span>
                </div>
                <div className="flex items-center gap-2">
                  <ThumbsUp className="w-4 h-4" />
                  <span>{Object.values(reactions).reduce((sum, count) => sum + count, 0)} تفاعل</span>
                </div>
              </div>

              {/* Share Buttons */}
              <div className="flex items-center gap-2">
                <span className="text-sm text-gray-600 ml-2">مشاركة:</span>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => handleShare('whatsapp')}
                  className="gap-2"
                  title="مشاركة على واتساب"
                >
                  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 24 24">
                    <path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/>
                  </svg>
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => handleShare('twitter')}
                  className="gap-2"
                  title="مشاركة على تويتر"
                >
                  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 24 24">
                    <path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/>
                  </svg>
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => handleShare('linkedin')}
                  className="gap-2"
                  title="مشاركة على لينكدإن"
                >
                  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 24 24">
                    <path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/>
                  </svg>
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => handleShare('copy')}
                  className="gap-2"
                  title="نسخ الرابط"
                >
                  <Copy className="w-4 h-4" />
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Reactions Section */}
        <Card className="shadow-sm mb-6">
          <CardContent className="p-4">
            <div className="flex items-center justify-center gap-2">
              {[
                { type: 'like', icon: '👍' },
                { type: 'love', icon: '❤️' },
                { type: 'fire', icon: '🔥' },
                { type: 'idea', icon: '💡' },
                { type: 'clap', icon: '👏' }
              ].map(({ type, icon }) => (
                <button
                  key={type}
                  onClick={() => user?.approval_status === 'approved' ? handleReaction(type) : toast.error('يجب تسجيل الدخول')}
                  title={type}
                  className={`group relative flex items-center gap-1.5 px-3 py-2 rounded-full transition-all duration-200 ${
                    userReaction === type
                      ? 'bg-[#6b8afc] text-white shadow-md'
                      : 'bg-gray-50 hover:bg-gray-100 border border-gray-200'
                  }`}
                  disabled={user?.approval_status !== 'approved'}
                >
                  <span className={`text-xl transition-transform ${userReaction === type ? 'scale-110' : 'group-hover:scale-110'}`}>
                    {icon}
                  </span>
                  {reactions[type] > 0 && (
                    <span className={`text-sm font-semibold ${userReaction === type ? 'text-white' : 'text-gray-700'}`}>
                      {reactions[type]}
                    </span>
                  )}
                </button>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Comments Section */}
        <Card className="shadow-lg">
          <CardHeader className="border-b bg-gray-50">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <MessageSquare className="w-5 h-5 text-[#6b8afc]" />
                <CardTitle className="text-lg">التعليقات ({comments.length})</CardTitle>
              </div>
            </div>
          </CardHeader>
          <CardContent className="p-6">
            {/* Add Comment */}
            {user?.approval_status === 'approved' ? (
              <div className="mb-6">
                <div className="flex items-start gap-3">
                  <Avatar className="w-10 h-10 mt-1">
                    <AvatarImage src={user.avatar_url} />
                    <AvatarFallback>
                      <UserIcon className="w-5 h-5" />
                    </AvatarFallback>
                  </Avatar>
                  <div className="flex-1">
                    <Textarea
                      data-testid="comment-input"
                      placeholder="شارك برأيك أو تعليقك..."
                      value={newComment}
                      onChange={(e) => setNewComment(e.target.value)}
                      className="mb-3 resize-none border-gray-300 focus:border-[#6b8afc] focus:ring-[#6b8afc]"
                      rows={3}
                    />
                    <div className="flex justify-end">
                      <Button
                        onClick={handleAddComment}
                        data-testid="add-comment-btn"
                        disabled={!newComment.trim()}
                        className="bg-[#6b8afc] hover:bg-[#5a7aec] text-white"
                        size="sm"
                      >
                        نشر التعليق
                      </Button>
                    </div>
                  </div>
                </div>
              </div>
            ) : (
              <div className="mb-6 p-4 bg-yellow-50 border border-yellow-200 rounded-lg text-center">
                <p className="text-sm text-gray-700">يجب أن تكون مسجلاً ومعتمداً للتعليق</p>
              </div>
            )}

            {/* Comments List */}
            <div className="space-y-4">
              {comments.length === 0 ? (
                <div className="text-center py-12">
                  <MessageSquare className="w-12 h-12 mx-auto text-gray-300 mb-3" />
                  <p className="text-gray-500">كن أول من يعلق على هذا المنشور</p>
                </div>
              ) : (
                comments.map((comment, index) => (
                  <div 
                    key={comment.id} 
                    className={`flex items-start gap-3 p-4 ${index !== comments.length - 1 ? 'border-b border-gray-100' : ''}`}
                    data-testid={`comment-${comment.id}`}
                  >
                    <Avatar className="w-10 h-10 flex-shrink-0">
                      <AvatarImage src={getAuthorAvatar(comment.author)} alt={comment.author_email || 'مستخدم'} />
                      <AvatarFallback className="bg-gray-200">
                        <UserIcon className="w-5 h-5 text-gray-600" />
                      </AvatarFallback>
                    </Avatar>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 mb-1">
                        <span className="font-semibold text-gray-900 text-sm">
                          {getAuthorName(comment.author)}
                        </span>
                        <span className="text-xs text-gray-500">•</span>
                        <span className="text-xs text-gray-500">
                          {formatDate(comment.created_at)}
                        </span>
                      </div>
                      <div className="prose prose-sm max-w-none text-gray-700" dir="rtl">
                        <ReactMarkdown
                          remarkPlugins={[remarkGfm]}
                          components={{
                            a: ({ node, ...props }) => (
                              <a
                                {...props}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="text-[#6b8afc] hover:underline"
                              />
                            ),
                          }}
                        >
                          {comment.body_markdown}
                        </ReactMarkdown>
                      </div>
                    </div>
                  </div>
                ))
              )}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default PostDetail;
