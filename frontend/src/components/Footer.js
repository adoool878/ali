import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { axiosInstance } from '../App';
import { Facebook, Twitter, Instagram, Linkedin, Youtube, MessageCircle } from 'lucide-react';

const Footer = () => {
  const [pages, setPages] = useState([]);
  const [socialLinks, setSocialLinks] = useState({});

  useEffect(() => {
    fetchPages();
    fetchSettings();
  }, []);

  const fetchPages = async () => {
    try {
      const { data } = await axiosInstance.get('/pages');
      setPages(data);
    } catch (error) {
      console.error(error);
    }
  };

  const fetchSettings = async () => {
    try {
      const { data } = await axiosInstance.get('/settings');
      setSocialLinks(data.social_links || {});
    } catch (error) {
      console.error(error);
    }
  };

  // أيقونات منصات التواصل
  const socialIcons = {
    facebook: { icon: Facebook, color: '#1877F2', label: 'Facebook' },
    twitter: { icon: Twitter, color: '#1DA1F2', label: 'Twitter' },
    instagram: { icon: Instagram, color: '#E4405F', label: 'Instagram' },
    linkedin: { icon: Linkedin, color: '#0A66C2', label: 'LinkedIn' },
    youtube: { icon: Youtube, color: '#FF0000', label: 'YouTube' },
    tiktok: { icon: MessageCircle, color: '#000000', label: 'TikTok' },
    snapchat: { icon: MessageCircle, color: '#FFFC00', label: 'Snapchat' },
    whatsapp: { icon: MessageCircle, color: '#25D366', label: 'WhatsApp' }
  };

  // فلترة الروابط المُفعّلة فقط
  const enabledSocialLinks = Object.entries(socialLinks).filter(
    ([_, data]) => data?.enabled && data?.url
  );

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

        {/* Social Media Links */}
        {enabledSocialLinks.length > 0 && (
          <div className="border-t border-gray-800 mt-8 pt-6">
            <div className="flex justify-center items-center gap-4 flex-wrap">
              <span className="text-gray-400 text-sm ml-2">تابعنا على:</span>
              {enabledSocialLinks.map(([platform, data]) => {
                const { icon: Icon, color, label } = socialIcons[platform] || {};
                if (!Icon) return null;
                
                return (
                  <a
                    key={platform}
                    href={data.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="group flex items-center justify-center w-10 h-10 rounded-full bg-gray-800 hover:bg-gray-700 transition-all duration-300"
                    title={label}
                    style={{ '--hover-color': color }}
                  >
                    <Icon className="w-5 h-5 text-gray-400 group-hover:text-white transition-colors" />
                  </a>
                );
              })}
            </div>
          </div>
        )}

        <div className="border-t border-gray-800 mt-6 pt-6 text-center text-sm text-gray-400">
          <p>&copy; {new Date().getFullYear()} مجتمع عادل الأكاديمي. جميع الحقوق محفوظة.</p>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
