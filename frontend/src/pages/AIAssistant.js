import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth, axiosInstance } from '../App';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { ScrollArea } from '../components/ui/scroll-area';
import { ArrowLeft, Send, Brain, ThumbsUp, ThumbsDown } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import { toast } from 'sonner';

const AIAssistant = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [conversations, setConversations] = useState([]);
  const [currentConversation, setCurrentConversation] = useState(null);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    if (user?.approval_status !== 'approved') {
      toast.error('لا يمكنك استخدام المساعد الذكي حاليًا');
      navigate('/home');
      return;
    }
    fetchConversations();
  }, [user, navigate]);

  const fetchConversations = async () => {
    try {
      const { data } = await axiosInstance.get('/ai/conversations');
      setConversations(data);
    } catch (error) {
      console.error(error);
    }
  };

  const loadConversation = async (convId) => {
    try {
      const { data } = await axiosInstance.get(`/ai/conversations/${convId}/messages`);
      setMessages(data);
      setCurrentConversation(convId);
    } catch (error) {
      toast.error('حدث خطأ في تحميل المحادثة');
    }
  };

  const handleSend = async () => {
    if (!input.trim()) return;

    const userMsg = { role: 'user', content: input, created_at: new Date().toISOString() };
    setMessages([...messages, userMsg]);
    setInput('');
    setIsLoading(true);

    try {
      const { data } = await axiosInstance.post('/ai/ask', {
        message: input,
        conversation_id: currentConversation,
      });

      const assistantMsg = {
        id: data.message_id,
        role: 'assistant',
        content: data.answer,
        citations: data.citations,
        created_at: new Date().toISOString(),
      };

      setMessages((prev) => [...prev, assistantMsg]);
      setCurrentConversation(data.conversation_id);

      if (!currentConversation) {
        fetchConversations();
      }
    } catch (error) {
      toast.error('حدث خطأ في المساعد الذكي');
    } finally {
      setIsLoading(false);
    }
  };

  const handleFeedback = async (messageId, rating) => {
    try {
      await axiosInstance.post('/ai/feedback', {
        message_id: messageId,
        rating,
      });
      toast.success('شكرًا لتقييمك!');
    } catch (error) {
      console.error(error);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-50 via-white to-blue-50" data-testid="ai-assistant">
      <div className="max-w-7xl mx-auto px-4 py-8 h-screen flex flex-col">
        <div className="flex items-center gap-3 mb-6">
          <Button
            onClick={() => navigate(-1)}
            data-testid="back-button"
            variant="ghost"
            className="gap-2"
          >
            <ArrowLeft className="w-4 h-4" />
            عودة
          </Button>
          <Brain className="w-8 h-8 text-purple-600" />
          <h1 className="text-3xl font-bold gradient-text">المساعد الذكي</h1>
        </div>

        <div className="grid md:grid-cols-4 gap-4 flex-1 overflow-hidden">
          {/* Sidebar - Conversations */}
          <Card className="md:col-span-1 overflow-hidden flex flex-col">
            <CardHeader>
              <CardTitle>المحادثات</CardTitle>
            </CardHeader>
            <ScrollArea className="flex-1">
              <CardContent className="space-y-2">
                <Button
                  onClick={() => {
                    setCurrentConversation(null);
                    setMessages([]);
                  }}
                  data-testid="new-conversation-btn"
                  variant="outline"
                  className="w-full"
                >
                  محادثة جديدة
                </Button>
                {conversations.map((conv) => (
                  <Button
                    key={conv.id}
                    onClick={() => loadConversation(conv.id)}
                    data-testid={`conversation-${conv.id}`}
                    variant={currentConversation === conv.id ? 'secondary' : 'ghost'}
                    className="w-full text-right justify-start"
                  >
                    {conv.title.substring(0, 30)}...
                  </Button>
                ))}
              </CardContent>
            </ScrollArea>
          </Card>

          {/* Chat Area */}
          <Card className="md:col-span-3 flex flex-col overflow-hidden">
            <ScrollArea className="flex-1 p-6">
              <div className="space-y-4" data-testid="chat-messages">
                {messages.length === 0 && (
                  <div className="text-center py-12">
                    <Brain className="w-16 h-16 mx-auto mb-4 text-[#6b8afc]" />
                    <h2 className="text-2xl font-bold text-gray-800 mb-3">هلا وغلا 👋</h2>
                    <p className="text-lg text-gray-700 mb-6">أنا مساعد عادل الذكي، كيف أقدر أساعدك اليوم؟</p>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3 max-w-2xl mx-auto text-right">
                      <div className="bg-gradient-to-br from-blue-50 to-blue-100 p-4 rounded-lg">
                        <p className="text-sm font-semibold text-blue-900 mb-1">📢 تسويق واعلانات</p>
                        <p className="text-xs text-blue-700">خطط تسويقية، حملات إعلانية</p>
                      </div>
                      <div className="bg-gradient-to-br from-purple-50 to-purple-100 p-4 rounded-lg">
                        <p className="text-sm font-semibold text-purple-900 mb-1">✍️ كتابة محتوى</p>
                        <p className="text-xs text-purple-700">مقالات، أوصاف منتجات</p>
                      </div>
                      <div className="bg-gradient-to-br from-green-50 to-green-100 p-4 rounded-lg">
                        <p className="text-sm font-semibold text-green-900 mb-1">🛒 تجارة إلكترونية</p>
                        <p className="text-xs text-green-700">نصائح، استراتيجيات، حلول</p>
                      </div>
                      <div className="bg-gradient-to-br from-orange-50 to-orange-100 p-4 rounded-lg">
                        <p className="text-sm font-semibold text-orange-900 mb-1">🎓 تعليم وإرشاد</p>
                        <p className="text-xs text-orange-700">شروحات، دروس، استشارات</p>
                      </div>
                    </div>
                  </div>
                )}

                {messages.map((msg, idx) => (
                  <div
                    key={idx}
                    className={`flex ${msg.role === 'user' ? 'justify-start' : 'justify-end'}`}
                    data-testid={`message-${msg.role}`}
                  >
                    <div
                      className={`max-w-[80%] p-4 rounded-lg ${
                        msg.role === 'user'
                          ? 'bg-emerald-100 text-gray-800'
                          : 'bg-purple-100 text-gray-800'
                      }`}
                    >
                      <div className="prose prose-sm max-w-none" dir="rtl">
                        <ReactMarkdown>{msg.content}</ReactMarkdown>
                      </div>

                      {msg.role === 'assistant' && msg.id && (
                        <div className="flex gap-2 mt-3 pt-3 border-t border-purple-200">
                          <Button
                            onClick={() => handleFeedback(msg.id, 'up')}
                            data-testid={`thumbs-up-${msg.id}`}
                            variant="ghost"
                            size="sm"
                            className="h-7 px-2"
                          >
                            <ThumbsUp className="w-3 h-3" />
                          </Button>
                          <Button
                            onClick={() => handleFeedback(msg.id, 'down')}
                            data-testid={`thumbs-down-${msg.id}`}
                            variant="ghost"
                            size="sm"
                            className="h-7 px-2"
                          >
                            <ThumbsDown className="w-3 h-3" />
                          </Button>
                        </div>
                      )}
                    </div>
                  </div>
                ))}

                {isLoading && (
                  <div className="flex justify-end">
                    <div className="max-w-[80%] p-4 rounded-lg bg-purple-100">
                      <div className="spinner mx-auto"></div>
                    </div>
                  </div>
                )}
              </div>
            </ScrollArea>

            {/* Input */}
            <CardContent className="border-t border-gray-200 p-4">
              <div className="flex gap-2">
                <Input
                  data-testid="ai-input"
                  placeholder="اسأل سؤالك..."
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && !e.shiftKey && handleSend()}
                  disabled={isLoading}
                  className="flex-1"
                />
                <Button
                  onClick={handleSend}
                  data-testid="send-message-btn"
                  disabled={isLoading || !input.trim()}
                  className="bg-gradient-to-l from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700 text-white"
                >
                  <Send className="w-4 h-4" />
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};

export default AIAssistant;
