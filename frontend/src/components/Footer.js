import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { axiosInstance } from '../App';

const Footer = () => {
  const [pages, setPages] = useState([]);

  useEffect(() => {
    fetchPages();
  }, []);

  const fetchPages = async () => {
    try {
      const { data } = await axiosInstance.get('/pages');
      setPages(data);
    } catch (error) {
      console.error(error);
    }
  };

  return (
    <footer className="bg-gray-900 text-white py-8 mt-auto" dir="rtl">
      <div className="max-w-7xl mx-auto px-4">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {/* About */}
          <div>
            <h3 className="text-lg font-bold mb-4">مجتمع عادل الأكاديمي</h3>
            <p className="text-gray-400 text-sm">
              منصتك المثالية للتعلم والنمو في مجال التجارة الإلكترونية والتسويق الرقمي.
            </p>
          </div>

          {/* Quick Links */}
          <div>
            <h3 className="text-lg font-bold mb-4">روابط سريعة</h3>
            <ul className="space-y-2 text-sm">
              <li>
                <Link to="/home" className="text-gray-400 hover:text-white transition-colors">
                  الرئيسية
                </Link>
              </li>
              <li>
                <Link to="/ai" className="text-gray-400 hover:text-white transition-colors">
                  المساعد الذكي
                </Link>
              </li>
              <li>
                <Link to="/knowledge" className="text-gray-400 hover:text-white transition-colors">
                  قاعدة المعرفة
                </Link>
              </li>
            </ul>
          </div>

          {/* Legal Pages */}
          <div>
            <h3 className="text-lg font-bold mb-4">المعلومات القانونية</h3>
            <ul className="space-y-2 text-sm">
              {pages.map((page) => (
                <li key={page.id}>
                  <Link 
                    to={`/page/${page.slug}`} 
                    className="text-gray-400 hover:text-white transition-colors"
                  >
                    {page.title}
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        </div>

        <div className="border-t border-gray-800 mt-8 pt-6 text-center text-sm text-gray-400">
          <p>&copy; {new Date().getFullYear()} مجتمع عادل الأكاديمي. جميع الحقوق محفوظة.</p>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
