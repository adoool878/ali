import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth, axiosInstance } from '../App';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Textarea } from '../components/ui/textarea.jsx';
import { Label } from '../components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { ArrowLeft, Upload, X, Image, FileText, Video } from 'lucide-react';
import { toast } from 'sonner';

const CATEGORY_LABELS = {
  ecommerce: 'التجارة الإلكترونية',
  e_marketing: 'التسويق الإلكتروني',
  ai: 'الذكاء الاصطناعي',
  affiliate: 'التسويق بالعمولة',
  learning: 'التعلم والتطوير',
  useful_links: 'روابط مفيدة',
};

const CreatePost = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [categories, setCategories] = useState([]);
  const [formData, setFormData] = useState({
    title: '',
    body_markdown: '',
    post_type: 'post',
    category_id: '',
  });
  const [attachments, setAttachments] = useState([]);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    if (user?.approval_status !== 'approved') {
      toast.error('لا يمكنك إنشاء منشورات حاليًا');
      navigate('/home');
      return;
    }
    fetchCategories();
  }, [user, navigate]);

  const fetchCategories = async () => {
    try {
      const { data } = await axiosInstance.get('/categories');
      setCategories(data);
    } catch (error) {
      console.error(error);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Validation: منشور عادي يجب أن يكون له فئة
    if (formData.post_type === 'post' && !formData.category_id) {
      toast.error('يرجى اختيار الفئة للمنشور');
      return;
    }
    
    setIsSubmitting(true);

    try {
      // تحديد category_id حسب نوع المنشور
      let category_id = null;
      if (formData.post_type === 'post' && formData.category_id) {
        category_id = formData.category_id;
      }

      const { data } = await axiosInstance.post('/posts', {
        title: formData.title,
        body_markdown: formData.body_markdown,
        post_type: formData.post_type,
        category_id: category_id,
        tags: [],
        visibility: 'members',
      });

      // Upload attachments if any
      if (attachments.length > 0) {
        for (const file of attachments) {
          const formDataUpload = new FormData();
          formDataUpload.append('file', file);
          
          await axiosInstance.post(`/posts/${data.id}/attachments/upload`, formDataUpload, {
            headers: { 'Content-Type': 'multipart/form-data' },
          });
        }
      }

      toast.success('تم إنشاء المنشور بنجاح');
      navigate(`/post/${data.id}`);
    } catch (error) {
      toast.error('حدث خطأ في إنشاء المنشور');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleFileChange = (e) => {
    const files = Array.from(e.target.files);
    const validFiles = [];
    
    for (const file of files) {
      // Check file type and size
      if (file.type.startsWith('image/')) {
        if (file.size > 5 * 1024 * 1024) {
          toast.error(`${file.name}: حجم الصورة يجب أن يكون أقل من 5MB`);
          continue;
        }
      } else if (file.type === 'application/pdf') {
        if (file.size > 20 * 1024 * 1024) {
          toast.error(`${file.name}: حجم PDF يجب أن يكون أقل من 20MB`);
          continue;
        }
      } else if (file.type.startsWith('video/')) {
        if (file.size > 200 * 1024 * 1024) {
          toast.error(`${file.name}: حجم الفيديو يجب أن يكون أقل من 200MB`);
          continue;
        }
      } else {
        toast.error(`${file.name}: نوع ملف غير مدعوم`);
        continue;
      }
      
      validFiles.push(file);
    }
    
    setAttachments([...attachments, ...validFiles]);
  };

  const removeAttachment = (index) => {
    setAttachments(attachments.filter((_, i) => i !== index));
  };

  const getFileIcon = (file) => {
    if (file.type.startsWith('image/')) return <Image className="w-4 h-4" />;
    if (file.type === 'application/pdf') return <FileText className="w-4 h-4" />;
    if (file.type.startsWith('video/')) return <Video className="w-4 h-4" />;
    return <FileText className="w-4 h-4" />;
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-emerald-50 via-white to-sky-50" data-testid="create-post-page">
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

        <Card className="shadow-xl">
          <CardHeader>
            <CardTitle className="text-3xl">منشور جديد</CardTitle>
            <CardDescription>شارك معرفتك مع المجتمع</CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-6">
              <div>
                <Label htmlFor="post-type">نوع المنشور *</Label>
                <Select
                  value={formData.post_type}
                  onValueChange={(value) => setFormData({ ...formData, post_type: value })}
                >
                  <SelectTrigger className="mt-2" data-testid="post-type-select">
                    <SelectValue placeholder="اختر نوع المنشور" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="post">📝 منشور عادي</SelectItem>
                    <SelectItem value="question">❓ استفسار / سؤال</SelectItem>
                    <SelectItem value="discussion">💬 مناقشة</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div>
                <Label htmlFor="title">العنوان *</Label>
                <Input
                  id="title"
                  data-testid="post-title-input"
                  type="text"
                  required
                  value={formData.title}
                  onChange={(e) => setFormData({ ...formData, title: e.target.value })}
                  className="mt-2"
                  placeholder={
                    formData.post_type === 'question' 
                      ? 'ما هو سؤالك؟'
                      : formData.post_type === 'discussion'
                      ? 'عنوان المناقشة'
                      : 'عنوان المنشور'
                  }
                />
              </div>

              <div>
                <Label htmlFor="body">نص المنشور *</Label>
                <Textarea
                  id="body"
                  data-testid="post-body-input"
                  required
                  value={formData.body_markdown}
                  onChange={(e) => setFormData({ ...formData, body_markdown: e.target.value })}
                  className="mt-2"
                  rows={12}
                  placeholder={
                    formData.post_type === 'question' 
                      ? 'اكتب تفاصيل استفسارك هنا...'
                      : formData.post_type === 'discussion'
                      ? 'اكتب موضوع المناقشة وأفكارك...'
                      : 'اكتب محتوى المنشور هنا... (يمكنك استخدام Markdown للتنسيق)'
                  }
                />
                {formData.post_type === 'post' && (
                  <p className="text-sm text-gray-500 mt-1">
                    يمكنك استخدام Markdown للتنسيق: **نص عريض** *نص مائل* # عنوان
                  </p>
                )}
              </div>

              {/* الفئة - تظهر فقط للمنشورات العادية */}
              {formData.post_type === 'post' && (
                <div>
                  <Label htmlFor="category">الفئة *</Label>
                  <Select 
                    value={formData.category_id} 
                    onValueChange={(value) => setFormData({ ...formData, category_id: value })}
                  >
                    <SelectTrigger className="mt-2" data-testid="category-select">
                      <SelectValue placeholder="اختر فئة" />
                    </SelectTrigger>
                    <SelectContent>
                      {categories.map((cat) => (
                        <SelectItem key={cat.id} value={cat.id}>
                          {CATEGORY_LABELS[cat.name] || cat.name}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                  <p className="text-sm text-gray-500 mt-1">
                    اختر الفئة المناسبة لتنظيم المنشور
                  </p>
                </div>
              )}

              {/* File Upload Section */}
              <div className="border-2 border-dashed border-gray-300 rounded-lg p-6">
                <Label htmlFor="attachments" className="block mb-3">
                  المرفقات (صور، PDF، فيديو)
                </Label>
                <div className="flex items-center gap-3">
                  <Input
                    id="attachments"
                    data-testid="file-upload-input"
                    type="file"
                    multiple
                    accept="image/*,application/pdf,video/*"
                    onChange={handleFileChange}
                    className="flex-1"
                  />
                  <Upload className="w-5 h-5 text-gray-400" />
                </div>
                <p className="text-sm text-gray-500 mt-2">
                  صور (≤ 5MB) • PDF (≤ 20MB) • فيديو (≤ 200MB)
                </p>
                
                {/* Attachments Preview */}
                {attachments.length > 0 && (
                  <div className="mt-4 space-y-2">
                    {attachments.map((file, index) => (
                      <div
                        key={index}
                        className="flex items-center justify-between bg-gray-50 p-3 rounded-lg"
                        data-testid={`attachment-${index}`}
                      >
                        <div className="flex items-center gap-3">
                          {getFileIcon(file)}
                          <div>
                            <p className="text-sm font-medium">{file.name}</p>
                            <p className="text-xs text-gray-500">
                              {(file.size / 1024 / 1024).toFixed(2)} MB
                            </p>
                          </div>
                        </div>
                        <Button
                          type="button"
                          variant="ghost"
                          size="sm"
                          onClick={() => removeAttachment(index)}
                          data-testid={`remove-attachment-${index}`}
                        >
                          <X className="w-4 h-4 text-red-500" />
                        </Button>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              <div className="flex gap-3">
                <Button
                  type="submit"
                  data-testid="submit-post-btn"
                  disabled={isSubmitting}
                  className="bg-gradient-to-l from-emerald-600 to-teal-600 hover:from-emerald-700 hover:to-teal-700 text-white flex-1"
                >
                  {isSubmitting ? 'جاري النشر...' : 'نشر المنشور'}
                </Button>
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => navigate(-1)}
                  data-testid="cancel-btn"
                >
                  إلغاء
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default CreatePost;
