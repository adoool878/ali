import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { GraduationCap, Users, MessageSquare, Brain } from 'lucide-react';

const Landing = () => {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-yellow-50">
      {/* Header */}
      <header className="py-6 px-8 bg-white/80 backdrop-blur-sm shadow-sm">
        <div className="max-w-7xl mx-auto flex justify-between items-center">
          <div className="flex items-center gap-3">
            <GraduationCap className="w-10 h-10 text-[#6b8afc]" />
            <h1 className="text-3xl font-bold text-[#6b8afc]">مجتمع عادل الأكاديمي</h1>
          </div>
          <Button 
            onClick={() => navigate('/auth')}
            data-testid="landing-auth-btn"
            className="bg-[#6b8afc] hover:bg-[#5a7aec] text-white px-6 py-2 rounded-full shadow-lg"
          >
            تسجيل الدخول
          </Button>
        </div>
      </header>

      {/* Hero Section */}
      <section className="py-20 px-8">
        <div className="max-w-7xl mx-auto text-center">
          <h2 className="text-5xl md:text-6xl font-bold mb-6 animate-fade-in">
            <span className="bg-gradient-to-l from-[#6b8afc] to-[#e7aa04] bg-clip-text text-transparent">
              مرحبًا بك في مجتمع عادل الأكاديمي
            </span>
          </h2>
          <p className="text-xl md:text-2xl text-gray-700 mb-12 max-w-3xl mx-auto font-medium">
            منصة تعليمية تفاعلية عربية للتعلّم والمشاركة مع مساعد ذكاء اصطناعي متطوّر
          </p>
          <Button
            onClick={() => navigate('/auth')}
            data-testid="hero-get-started-btn"
            size="lg"
            className="bg-gradient-to-l from-[#6b8afc] to-[#5a7aec] hover:from-[#5a7aec] hover:to-[#4a6adc] text-white px-12 py-6 text-xl rounded-full shadow-2xl hover:shadow-[#6b8afc]/50 transition-all duration-300 transform hover:scale-105"
          >
            ابدأ الآن
          </Button>
        </div>
      </section>

      {/* Features */}
      <section className="py-16 px-8">
        <div className="max-w-6xl mx-auto">
          <div className="grid md:grid-cols-3 gap-8">
            <div className="bg-white/80 backdrop-blur-sm p-8 rounded-2xl shadow-lg hover:shadow-xl transition-all duration-300 hover:-translate-y-1 border-2 border-[#6b8afc]/20" data-testid="feature-community">
              <Users className="w-12 h-12 text-[#6b8afc] mb-4" />
              <h3 className="text-2xl font-semibold mb-3 text-gray-800">مجتمع تفاعلي</h3>
              <p className="text-gray-600">
                شارك المعرفة والتجارب مع محترفين عرب من كل التخصصات
              </p>
            </div>

            <div className="bg-white/80 backdrop-blur-sm p-8 rounded-2xl shadow-lg hover:shadow-xl transition-all duration-300 hover:-translate-y-1 border-2 border-[#e7aa04]/20" data-testid="feature-posts">
              <MessageSquare className="w-12 h-12 text-[#e7aa04] mb-4" />
              <h3 className="text-2xl font-semibold mb-3 text-gray-800">منشورات غنيّة</h3>
              <p className="text-gray-600">
                أنشئ منشورات بصيغة Markdown مع إمكانية رفع الصور والملفات
              </p>
            </div>

            <div className="bg-white/80 backdrop-blur-sm p-8 rounded-2xl shadow-lg hover:shadow-xl transition-all duration-300 hover:-translate-y-1 border-2 border-[#00351b]/20" data-testid="feature-ai">
              <Brain className="w-12 h-12 text-[#00351b] mb-4" />
              <h3 className="text-2xl font-semibold mb-3 text-gray-800">مساعد ذكي</h3>
              <p className="text-gray-600">
                احصل على إجابات مخصّصة من محتوى المجتمع باستخدام الذكاء الاصطناعي
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-8 px-8 mt-20 border-t border-[#6b8afc]/20 bg-white/50">
        <div className="max-w-7xl mx-auto text-center text-gray-600">
          <p className="flex items-center justify-center gap-2">
            <GraduationCap className="w-5 h-5 text-[#6b8afc]" />
            © 2025 مجتمع عادل الأكاديمي. جميع الحقوق محفوظة.
          </p>
        </div>
      </footer>
    </div>
  );
};

export default Landing;
