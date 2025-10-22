import React from 'react';
import { Card, CardContent } from './ui/card';
import { Badge } from './ui/badge';
import { ExternalLink } from 'lucide-react';

const Advertisement = ({ ad, size = 'medium' }) => {
  const handleClick = () => {
    if (ad.link_url && ad.link_url !== '#') {
      window.open(ad.link_url, '_blank', 'noopener,noreferrer');
    }
  };

  // Size variations
  const sizeClasses = {
    small: 'h-32',
    medium: 'h-48',
    large: 'h-64',
    banner: 'h-40'
  };

  return (
    <Card 
      className={`overflow-hidden ${ad.link_url && ad.link_url !== '#' ? 'cursor-pointer hover:shadow-lg' : ''} transition-shadow relative group`}
      onClick={handleClick}
    >
      {ad.is_paid && (
        <Badge className="absolute top-2 left-2 z-10 bg-yellow-500 text-white text-[10px]">
          إعلان مدفوع
        </Badge>
      )}
      
      {ad.image_url ? (
        <div className="relative">
          <img
            src={ad.image_url}
            alt={ad.title}
            className={`w-full ${sizeClasses[size]} object-cover`}
            onError={(e) => {
              e.target.style.display = 'none';
              e.target.parentElement.classList.add('bg-gradient-to-br', 'from-blue-500', 'to-purple-600');
            }}
          />
          {ad.link_url && ad.link_url !== '#' && (
            <div className="absolute inset-0 bg-black/0 group-hover:bg-black/20 transition-colors flex items-center justify-center">
              <ExternalLink className="w-8 h-8 text-white opacity-0 group-hover:opacity-100 transition-opacity" />
            </div>
          )}
        </div>
      ) : (
        <div className={`w-full ${sizeClasses[size]} bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center`}>
          <div className="text-white text-center p-4">
            <h3 className="text-lg font-bold">{ad.title}</h3>
          </div>
        </div>
      )}
      
      {ad.description && (
        <CardContent className="p-3">
          <h3 className="font-semibold text-sm mb-1">{ad.title}</h3>
          <p className="text-xs text-gray-600 line-clamp-2">{ad.description}</p>
        </CardContent>
      )}
    </Card>
  );
};

export default Advertisement;
