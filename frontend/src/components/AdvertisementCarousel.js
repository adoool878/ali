import React, { useState, useEffect } from 'react';
import Advertisement from './Advertisement';
import { ChevronLeft, ChevronRight } from 'lucide-react';

const AdvertisementCarousel = ({ ads, size = 'medium', autoPlay = true, interval = 5000 }) => {
  const [currentIndex, setCurrentIndex] = useState(0);

  useEffect(() => {
    if (!autoPlay || ads.length <= 1) return;

    const timer = setInterval(() => {
      setCurrentIndex((prevIndex) => (prevIndex + 1) % ads.length);
    }, interval);

    return () => clearInterval(timer);
  }, [autoPlay, ads.length, interval]);

  const goToPrevious = () => {
    setCurrentIndex((prevIndex) => (prevIndex - 1 + ads.length) % ads.length);
  };

  const goToNext = () => {
    setCurrentIndex((prevIndex) => (prevIndex + 1) % ads.length);
  };

  if (!ads || ads.length === 0) return null;
  
  // إذا كان هناك إعلان واحد فقط، عرضه بدون carousel
  if (ads.length === 1) {
    return <Advertisement ad={ads[0]} size={size} />;
  }

  return (
    <div className="relative group">
      {/* الإعلان الحالي */}
      <div className="overflow-hidden">
        <div
          className="flex transition-transform duration-500 ease-in-out"
          style={{ transform: `translateX(-${currentIndex * 100}%)` }}
        >
          {ads.map((ad, index) => (
            <div key={ad.id} className="min-w-full">
              <Advertisement ad={ad} size={size} />
            </div>
          ))}
        </div>
      </div>

      {/* أزرار التنقل */}
      {ads.length > 1 && (
        <>
          <button
            onClick={goToPrevious}
            className="absolute left-2 top-1/2 -translate-y-1/2 bg-black/50 hover:bg-black/70 text-white p-2 rounded-full opacity-0 group-hover:opacity-100 transition-opacity z-10"
            aria-label="السابق"
          >
            <ChevronLeft className="w-5 h-5" />
          </button>
          
          <button
            onClick={goToNext}
            className="absolute right-2 top-1/2 -translate-y-1/2 bg-black/50 hover:bg-black/70 text-white p-2 rounded-full opacity-0 group-hover:opacity-100 transition-opacity z-10"
            aria-label="التالي"
          >
            <ChevronRight className="w-5 h-5" />
          </button>
        </>
      )}

      {/* مؤشرات النقاط */}
      {ads.length > 1 && (
        <div className="absolute bottom-3 left-1/2 -translate-x-1/2 flex gap-2 z-10">
          {ads.map((_, index) => (
            <button
              key={index}
              onClick={() => setCurrentIndex(index)}
              className={`w-2 h-2 rounded-full transition-all ${
                index === currentIndex
                  ? 'bg-white w-6'
                  : 'bg-white/50 hover:bg-white/75'
              }`}
              aria-label={`الإعلان ${index + 1}`}
            />
          ))}
        </div>
      )}

      {/* عداد الإعلانات */}
      {ads.length > 1 && (
        <div className="absolute top-3 left-3 bg-black/50 text-white text-xs px-2 py-1 rounded-full z-10">
          {currentIndex + 1} / {ads.length}
        </div>
      )}
    </div>
  );
};

export default AdvertisementCarousel;
