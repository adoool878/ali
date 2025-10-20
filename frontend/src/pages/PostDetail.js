import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAuth, axiosInstance } from '../App';
import { Button } from '../components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Textarea } from '../components/ui/textarea.jsx';
import { Avatar, AvatarFallback, AvatarImage } from '../components/ui/avatar';
import { ArrowLeft, MessageSquare, Download, Image as ImageIcon, FileText, Video, User as UserIcon, Trash2, Share2, Copy, ThumbsUp, Eye } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { toast } from 'sonner';

const PostDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [post, setPost] = useState(null);
  const [postAuthor, setPostAuthor] = useState(null);
  const [comments, setComments] = useState([]);
  const [attachments, setAttachments] = useState([]);
  const [newComment, setNewComment] = useState('');
  const [loading, setLoading] = useState(true);
  const [reactions, setReactions] = useState({ like: 0, love: 0, fire: 0, idea: 0, clap: 0 });
  const [userReaction, setUserReaction] = useState(null);

  useEffect(() => {
    fetchPost();
    fetchComments();
    fetchAttachments();
    fetchReactions();
    
    // تسجيل المشاهدة
    registerView();
  }, [id]);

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

  // التحقق من صلاحية الحذف
  const canDeletePost = () => {
    if (!user || !post) return false;
    return user.id === post.author_id || user.role === 'admin';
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

        {/* Reactions Section */}
        <Card className="shadow-lg mb-8">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div className="flex gap-3">
                {[
                  { type: 'like', icon: '👍', label: 'إعجاب' },
                  { type: 'love', icon: '❤️', label: 'حب' },
                  { type: 'fire', icon: '🔥', label: 'رائع' },
                  { type: 'idea', icon: '💡', label: 'مفيد' },
                  { type: 'clap', icon: '👏', label: 'تصفيق' }
                ].map(({ type, icon, label }) => (
                  <button
                    key={type}
                    onClick={() => user?.approval_status === 'approved' ? handleReaction(type) : toast.error('يجب تسجيل الدخول')}
                    className={`flex flex-col items-center gap-1 px-4 py-3 rounded-lg transition-all duration-200 ${
                      userReaction === type
                        ? 'bg-[#6b8afc] text-white scale-110 shadow-lg'
                        : 'bg-gray-100 hover:bg-gray-200 hover:scale-105'
                    }`}
                    disabled={user?.approval_status !== 'approved'}
                  >
                    <span className="text-2xl">{icon}</span>
                    <span className="text-xs font-medium">{reactions[type]}</span>
                    <span className="text-xs opacity-70">{label}</span>
                  </button>
                ))}
              </div>
              
              <div className="text-sm text-gray-600">
                <span className="font-semibold">
                  {Object.values(reactions).reduce((a, b) => a + b, 0)}
                </span>
                {' '}تفاعل
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Comments Section */}
        <Card>
          <CardHeader>
            <div className="flex items-center gap-2">
              <MessageSquare className="w-5 h-5" />
              <CardTitle>التعليقات ({comments.length})</CardTitle>
            </div>
          </CardHeader>
          <CardContent className="space-y-4">
            {/* Add Comment */}
            {user?.approval_status === 'approved' && (
              <div className="border-b border-gray-200 pb-4 mb-4">
                <Textarea
                  data-testid="comment-input"
                  placeholder="اكتب تعليقك..."
                  value={newComment}
                  onChange={(e) => setNewComment(e.target.value)}
                  className="mb-3"
                  rows={3}
                />
                <Button
                  onClick={handleAddComment}
                  data-testid="add-comment-btn"
                  className="bg-gradient-to-l from-emerald-600 to-teal-600 hover:from-emerald-700 hover:to-teal-700 text-white"
                >
                  إضافة تعليق
                </Button>
              </div>
            )}

            {/* Comments List */}
            <div className="space-y-4">
              {comments.length === 0 ? (
                <p className="text-center text-gray-500 py-8">لا توجد تعليقات بعد</p>
              ) : (
                comments.map((comment) => (
                  <div key={comment.id} className="bg-gray-50 rounded-lg p-4" data-testid={`comment-${comment.id}`}>
                    <div className="flex items-start gap-3 mb-2">
                      <Avatar className="w-8 h-8">
                        <AvatarImage src={getAuthorAvatar(comment.author)} alt={comment.author_email || 'مستخدم'} />
                        <AvatarFallback>
                          <UserIcon className="w-4 h-4" />
                        </AvatarFallback>
                      </Avatar>
                      <div className="flex-1">
                        <div className="flex justify-between items-start">
                          <span className="font-semibold text-gray-700">
                            {getAuthorName(comment.author)}
                          </span>
                          <span className="text-sm text-gray-500">
                            {formatDate(comment.created_at)}
                          </span>
                        </div>
                        <div className="prose prose-sm max-w-none mt-2" dir="rtl">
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
