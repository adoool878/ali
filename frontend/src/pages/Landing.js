import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { Sparkles, Users, MessageSquare, Brain } from 'lucide-react';

const Landing = () => {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-gradient-to-br from-emerald-50 via-white to-sky-50">
      {/* Header */}
      <header className="py-6 px-8">
        <div className="max-w-7xl mx-auto flex justify-between items-center">
          <div className="flex items-center gap-2">
            <Sparkles className="w-8 h-8 text-emerald-600" />
            <h1 className="text-2xl font-bold gradient-text">مجتمع عربي</h1>
          </div>
          <Button 
            onClick={() => navigate('/auth')}
            data-testid="landing-auth-btn"
            className="bg-gradient-to-l from-emerald-600 to-teal-600 hover:from-emerald-700 hover:to-teal-700 text-white px-6 py-2 rounded-full"
          >
            تسجيل الدخول
          </Button>
        </div>
      </header>

      {/* Hero Section */}
      <section className="py-20 px-8">
        <div className="max-w-7xl mx-auto text-center">
          <h2 className="text-5xl md:text-6xl font-bold mb-6 animate-fade-in">
            <span className="gradient-text">مرحبًا بك في مجتمعنا</span>
          </h2>
          <p className="text-xl md:text-2xl text-gray-600 mb-12 max-w-3xl mx-auto">
            منصة تفاعلية عربية للتعلّم والمشاركة مع مساعد ذكاء اصطناعي متطوّر
          </p>
          <Button
            onClick={() => navigate('/auth')}
            data-testid="hero-get-started-btn"
            size="lg"
            className="bg-gradient-to-l from-emerald-600 to-teal-600 hover:from-emerald-700 hover:to-teal-700 text-white px-12 py-6 text-xl rounded-full shadow-2xl hover:shadow-emerald-500/50 transition-all duration-300 transform hover:scale-105"
          >
            ابدأ الآن
          </Button>
        </div>
      </section>

      {/* Features */}
      <section className="py-16 px-8">
        <div className="max-w-6xl mx-auto">
          <div className="grid md:grid-cols-3 gap-8">
            <div className="glass p-8 rounded-2xl card-hover" data-testid="feature-community">
              <Users className="w-12 h-12 text-emerald-600 mb-4" />
              <h3 className="text-2xl font-semibold mb-3">مجتمع تفاعلي</h3>
              <p className="text-gray-600">
                شارك المعرفة والتجارب مع محترفين عرب من كل التخصصات
              </p>
            </div>

            <div className="glass p-8 rounded-2xl card-hover" data-testid="feature-posts">
              <MessageSquare className="w-12 h-12 text-blue-600 mb-4" />
              <h3 className="text-2xl font-semibold mb-3">منشورات غنيّة</h3>
              <p className="text-gray-600">
                أنشئ منشورات بصيغة Markdown مع إمكانية رفع الصور والملفات
              </p>
            </div>

            <div className="glass p-8 rounded-2xl card-hover" data-testid="feature-ai">
              <Brain className="w-12 h-12 text-purple-600 mb-4" />
              <h3 className="text-2xl font-semibold mb-3">مساعد ذكي</h3>
              <p className="text-gray-600">
                احصل على إجابات مخصّصة من محتوى المجتمع باستخدام الذكاء الاصطناعي
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-8 px-8 mt-20 border-t border-gray-200">
        <div className="max-w-7xl mx-auto text-center text-gray-600">
          <p>© 2025 مجتمع عربي. جميع الحقوق محفوظة.</p>
        </div>
      </footer>
    </div>
  );
};

export default Landing;
