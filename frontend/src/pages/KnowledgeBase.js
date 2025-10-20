import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth, axiosInstance } from '../App';
import { Button } from '../components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { ArrowLeft, BookOpen, Tag } from 'lucide-react';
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

const KnowledgeBase = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [articles, setArticles] = useState([]);
  const [categories, setCategories] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [selectedArticle, setSelectedArticle] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchCategories();
    fetchArticles();
  }, []);

  const fetchCategories = async () => {
    try {
      const { data } = await axiosInstance.get('/categories');
      setCategories(data);
    } catch (error) {
      console.error(error);
    }
  };

  const fetchArticles = async (category = '') => {
    try {
      const { data } = await axiosInstance.get('/knowledge-base/public', {
        params: category ? { category } : {},
      });
      setArticles(data);
    } catch (error) {
      toast.error('حدث خطأ في تحميل قاعدة المعرفة');
    } finally {
      setLoading(false);
    }
  };

  const handleCategoryChange = (value) => {
    setSelectedCategory(value);
    fetchArticles(value === 'all' ? '' : value);
    setSelectedArticle(null);
  };

  const handleArticleClick = (article) => {
    setSelectedArticle(article);
  };

  const handleBack = () => {
    if (selectedArticle) {
      setSelectedArticle(null);
    } else {
      navigate(-1);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50" data-testid="knowledge-base-page">
      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="flex items-center gap-3 mb-6">
          <Button
            onClick={handleBack}
            data-testid="back-button"
            variant="ghost"
            className="gap-2"
          >
            <ArrowLeft className="w-4 h-4" />
            عودة
          </Button>
          <BookOpen className="w-8 h-8 text-blue-600" />
          <h1 className="text-3xl font-bold gradient-text">قاعدة المعرفة</h1>
        </div>

        <div className="grid md:grid-cols-4 gap-6">
          {/* Sidebar */}
          <div className="md:col-span-1 space-y-4">
            <Card>
              <CardHeader>
                <CardTitle className="text-lg">الفئات</CardTitle>
              </CardHeader>
              <CardContent>
                <Select value={selectedCategory} onValueChange={handleCategoryChange}>
                  <SelectTrigger data-testid="kb-category-filter">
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

            <Card className="bg-gradient-to-br from-blue-50 to-purple-50">
              <CardContent className="py-6">
                <BookOpen className="w-12 h-12 text-blue-600 mb-3 mx-auto" />
                <p className="text-sm text-center text-gray-700">
                  {articles.length} مقال متاح
                </p>
              </CardContent>
            </Card>
          </div>

          {/* Content Area */}
          <div className="md:col-span-3">
            {loading ? (
              <div className="flex justify-center py-12">
                <div className="spinner"></div>
              </div>
            ) : selectedArticle ? (
              /* Article Detail View */
              <Card className="shadow-xl">
                <CardHeader>
                  <CardTitle className="text-3xl">{selectedArticle.title}</CardTitle>
                  <CardDescription>
                    آخر تحديث: {new Date(selectedArticle.updated_at).toLocaleDateString('ar-SA')}
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="prose prose-lg max-w-none" dir="rtl">
                    <ReactMarkdown remarkPlugins={[remarkGfm]}>{selectedArticle.content}</ReactMarkdown>
                  </div>
                  {selectedArticle.tags.length > 0 && (
                    <div className="flex gap-2 mt-6 pt-6 border-t border-gray-200 flex-wrap">
                      <Tag className="w-4 h-4 text-gray-500 mt-1" />
                      {selectedArticle.tags.map((tag, idx) => (
                        <span
                          key={idx}
                          className="text-sm bg-blue-100 text-blue-800 px-3 py-1 rounded-full"
                        >
                          {tag}
                        </span>
                      ))}
                    </div>
                  )}
                </CardContent>
              </Card>
            ) : articles.length === 0 ? (
              /* Empty State */
              <Card>
                <CardContent className="py-12 text-center text-gray-500">
                  <BookOpen className="w-16 h-16 mx-auto mb-4 text-gray-300" />
                  <p className="text-lg">لا توجد مقالات في قاعدة المعرفة حالياً</p>
                </CardContent>
              </Card>
            ) : (
              /* Articles List */
              <div className="space-y-4">
                {articles.map((article) => (
                  <Card
                    key={article.id}
                    className="card-hover cursor-pointer"
                    onClick={() => handleArticleClick(article)}
                    data-testid={`kb-article-${article.id}`}
                  >
                    <CardHeader>
                      <CardTitle className="text-xl">{article.title}</CardTitle>
                      <CardDescription>
                        {new Date(article.created_at).toLocaleDateString('ar-SA')}
                      </CardDescription>
                    </CardHeader>
                    <CardContent>
                      <div className="prose prose-sm max-w-none line-clamp-3">
                        <ReactMarkdown>{article.content.substring(0, 200) + '...'}</ReactMarkdown>
                      </div>
                      {article.tags.length > 0 && (
                        <div className="flex gap-2 mt-4 flex-wrap">
                          {article.tags.map((tag, idx) => (
                            <span
                              key={idx}
                              className="text-xs bg-blue-100 text-blue-800 px-3 py-1 rounded-full"
                            >
                              {tag}
                            </span>
                          ))}
                        </div>
                      )}
                    </CardContent>
                  </Card>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default KnowledgeBase;
