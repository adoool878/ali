import React, { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../App';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Clock, CheckCircle } from 'lucide-react';

const PendingApproval = () => {
  const { user, refreshUser } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    if (user?.approval_status === 'approved') {
      navigate('/home');
    }
  }, [user, navigate]);

  useEffect(() => {
    const interval = setInterval(() => {
      refreshUser();
    }, 5000);
    return () => clearInterval(interval);
  }, [refreshUser]);

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-yellow-50 flex items-center justify-center p-4" data-testid="pending-approval-screen">
      <Card className="w-full max-w-lg shadow-2xl border-2 border-[#e7aa04]/30">
        <CardHeader className="text-center">
          <div className="flex justify-center mb-4">
            <Clock className="w-16 h-16 text-[#e7aa04] animate-pulse" />
          </div>
          <CardTitle className="text-3xl text-[#6b8afc]">طلبك قيد المراجعة</CardTitle>
          <CardDescription className="text-lg mt-2">
            نرجو الانتظار بينما نراجع حسابك
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="bg-[#e7aa04]/10 border border-[#e7aa04]/30 rounded-lg p-6 text-center">
            <p className="text-gray-700 mb-4">
              تم إرسال طلبك للمسؤولين في مجتمع عادل الأكاديمي. سنبلغك عند القرار.
            </p>
            <p className="text-sm text-gray-500">
              في العادة تستغرق عملية المراجعة بضع دقائق.
            </p>
          </div>

          <div className="space-y-3">
            <div className="flex items-center gap-3 p-4 bg-gray-50 rounded-lg border border-[#00351b]/10">
              <CheckCircle className="w-5 h-5 text-[#00351b]" />
              <span>تم إنشاء حسابك بنجاح</span>
            </div>
            <div className="flex items-center gap-3 p-4 bg-gray-50 rounded-lg border border-[#00351b]/10">
              <CheckCircle className="w-5 h-5 text-[#00351b]" />
              <span>تم تسجيل دخولك</span>
            </div>
            <div className="flex items-center gap-3 p-4 bg-[#e7aa04]/10 rounded-lg border border-[#e7aa04]/30">
              <Clock className="w-5 h-5 text-[#e7aa04]" />
              <span>بانتظار موافقة المسؤول</span>
            </div>
          </div>

          <p className="text-center text-sm text-gray-500 mt-6">
            سيتم تحديث الصفحة تلقائيًا عند الموافقة
          </p>
        </CardContent>
      </Card>
    </div>
  );
};

export default PendingApproval;
