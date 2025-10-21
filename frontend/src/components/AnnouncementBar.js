import React, { useState, useEffect } from 'react';
import { X } from 'lucide-react';
import { axiosInstance } from '../App';

const AnnouncementBar = () => {
  const [announcement, setAnnouncement] = useState(null);
  const [announcementColor, setAnnouncementColor] = useState('#6b8afc');
  const [isVisible, setIsVisible] = useState(true);
  const [isDismissed, setIsDismissed] = useState(false);

  useEffect(() => {
    fetchAnnouncement();
    
    // Check if user dismissed the announcement in this session
    const dismissed = sessionStorage.getItem('announcement_dismissed');
    if (dismissed) {
      setIsDismissed(true);
      setIsVisible(false);
    }
  }, []);

  const fetchAnnouncement = async () => {
    try {
      const { data } = await axiosInstance.get('/settings');
      if (data.announcement_enabled && data.announcement_text) {
        setAnnouncement(data.announcement_text);
        setAnnouncementColor(data.announcement_color || '#6b8afc');
      }
    } catch (error) {
      console.error('Failed to fetch announcement:', error);
    }
  };

  const handleDismiss = () => {
    setIsVisible(false);
    setIsDismissed(true);
    sessionStorage.setItem('announcement_dismissed', 'true');
  };

  // Helper function to darken color
  const adjustColor = (color, amount) => {
    const clamp = (num) => Math.min(Math.max(num, 0), 255);
    const num = parseInt(color.replace('#', ''), 16);
    const r = clamp((num >> 16) + amount);
    const g = clamp(((num >> 8) & 0x00FF) + amount);
    const b = clamp((num & 0x0000FF) + amount);
    return `#${((r << 16) | (g << 8) | b).toString(16).padStart(6, '0')}`;
  };

  if (!announcement || !isVisible || isDismissed) {
    return null;
  }

  return (
    <>
      <style>
        {`
          @keyframes announcement-scroll {
            0% {
              transform: translateX(0);
            }
            100% {
              transform: translateX(-50%);
            }
          }

          .announcement-ticker {
            width: 100%;
            overflow: hidden;
          }

          .announcement-content {
            display: inline-flex;
            animation: announcement-scroll 30s linear infinite;
          }

          .announcement-ticker:hover .announcement-content {
            animation-play-state: paused;
          }
        `}
      </style>
      <div 
        className="text-white relative overflow-hidden"
        style={{
          background: `linear-gradient(to right, ${announcementColor}, ${adjustColor(announcementColor, -20)})`
        }}
      >
        <div className="announcement-ticker">
          <div className="announcement-content py-2 px-4 flex items-center justify-center gap-4">
            {/* Repeat text multiple times for continuous scroll */}
            {[...Array(10)].map((_, i) => (
              <span key={i} className="whitespace-nowrap text-sm sm:text-base font-medium">
                {announcement} •
              </span>
            ))}
          </div>
        </div>
        
        {/* Close Button */}
        <button
          onClick={handleDismiss}
          className="absolute left-2 sm:left-4 top-1/2 -translate-y-1/2 bg-white/20 hover:bg-white/30 rounded-full p-1 transition-colors z-10"
          aria-label="إغلاق"
        >
          <X className="w-4 h-4" />
        </button>
      </div>
    </>
  );
};

export default AnnouncementBar;
