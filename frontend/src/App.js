import React, { useState, useEffect, createContext, useContext } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import axios from 'axios';
import './App.css';
import Landing from './pages/Landing';
import Auth from './pages/Auth';
import PendingApproval from './pages/PendingApproval';
import HomeFeed from './pages/HomeFeed';
import PostDetail from './pages/PostDetail';
import CreatePost from './pages/CreatePost';
import AIAssistant from './pages/AIAssistant';
import AdminDashboard from './pages/AdminDashboard';
import Profile from './pages/Profile';
import KnowledgeBase from './pages/KnowledgeBase';
import StaticPage from './pages/StaticPage';
import { Toaster } from './components/ui/sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const AuthContext = createContext(null);

export const useAuth = () => useContext(AuthContext);

export const axiosInstance = axios.create({
  baseURL: API,
});

axiosInstance.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

function App() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    checkAuth();
  }, []);

  const checkAuth = async () => {
    try {
      const token = localStorage.getItem('token');
      if (token) {
        try {
          const { data } = await axiosInstance.get('/auth/me');
          setUser(data);
        } catch (error) {
          localStorage.removeItem('token');
          setUser(null);
        }
      }
    } catch (error) {
      console.error('Auth check error:', error);
    } finally {
      setLoading(false);
    }
  };

  const login = (token, userData) => {
    localStorage.setItem('token', token);
    setUser(userData);
  };

  const logout = () => {
    localStorage.removeItem('token');
    setUser(null);
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-yellow-50">
        <div className="text-center">
          <div className="spinner mx-auto mb-4"></div>
          <div className="text-2xl font-semibold text-[#6b8afc]">مجتمع عادل الأكاديمي</div>
          <div className="text-gray-600 mt-2">جاري التحميل...</div>
        </div>
      </div>
    );
  }

  return (
    <AuthContext.Provider value={{ user, login, logout, refreshUser: checkAuth }}>
      <div className="App" dir="rtl">
        <BrowserRouter>
          <Routes>
            <Route path="/" element={user ? <Navigate to="/home" /> : <Landing />} />
            <Route path="/auth" element={!user ? <Auth /> : <Navigate to="/home" />} />
            <Route path="/pending" element={user ? <PendingApproval /> : <Navigate to="/auth" />} />
            <Route path="/home" element={user ? <HomeFeed /> : <Navigate to="/auth" />} />
            <Route path="/post/:id" element={user ? <PostDetail /> : <Navigate to="/auth" />} />
            <Route path="/create-post" element={user ? <CreatePost /> : <Navigate to="/auth" />} />
            <Route path="/ai" element={user ? <AIAssistant /> : <Navigate to="/auth" />} />
            <Route path="/knowledge" element={user ? <KnowledgeBase /> : <Navigate to="/auth" />} />
            <Route path="/admin" element={user?.role === 'admin' || user?.role === 'moderator' ? <AdminDashboard /> : <Navigate to="/home" />} />
            <Route path="/profile" element={user ? <Profile /> : <Navigate to="/auth" />} />
            <Route path="/page/:slug" element={<StaticPage />} />
          </Routes>
        </BrowserRouter>
        <Toaster position="top-center" richColors />
      </div>
    </AuthContext.Provider>
  );
}

export default App;
