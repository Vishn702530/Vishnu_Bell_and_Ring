import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import { authAPI } from '../services/api';
import Navigation from '../components/Navigation';
import BirthDetailsForm from '../components/BirthDetailsForm';
import HoroscopeDisplay from '../components/HoroscopeDisplay';

export default function DashboardPage() {
  const navigate = useNavigate();
  const [user, setUser] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('home');
  const token = useAuthStore((state) => state.token);
  const logout = useAuthStore((state) => state.logout);

  useEffect(() => {
    if (!token) {
      navigate('/login');
      return;
    }

    // Fetch current user
    const fetchUser = async () => {
      try {
        const response = await authAPI.getCurrentUser();
        setUser(response.data.data);
      } catch (error) {
        console.error('Failed to fetch user:', error);
        logout();
        navigate('/login');
      } finally {
        setIsLoading(false);
      }
    };

    fetchUser();
  }, [token, navigate, logout]);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-purple-900 via-blue-900 to-purple-900">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-white mx-auto"></div>
          <p className="mt-4 text-white">Loading dashboard...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-900 via-blue-900 to-purple-900">
      <Navigation user={user} onLogout={handleLogout} />

      <div className="container mx-auto px-4 py-8">
        {/* Welcome Section */}
        <div className="bg-white rounded-lg shadow-lg p-8 mb-8">
          <h1 className="text-4xl font-bold text-gray-800 mb-2">
            Welcome to Astrology App ✨
          </h1>
          <p className="text-gray-600 text-lg">
            Discover your cosmic journey and personalized horoscope predictions.
          </p>
        </div>

        {/* Navigation Tabs */}
        <div className="flex space-x-4 border-b border-gray-300 mb-8 overflow-x-auto">
          <button
            onClick={() => setActiveTab('home')}
            className={`px-6 py-3 font-medium transition border-b-2 whitespace-nowrap ${
              activeTab === 'home'
                ? 'border-purple-400 text-purple-400'
                : 'border-transparent text-gray-300 hover:text-white'
            }`}
          >
            🏠 Home
          </button>
          <button
            onClick={() => setActiveTab('birth-details')}
            className={`px-6 py-3 font-medium transition border-b-2 whitespace-nowrap ${
              activeTab === 'birth-details'
                ? 'border-purple-400 text-purple-400'
                : 'border-transparent text-gray-300 hover:text-white'
            }`}
          >
            📋 Birth Details
          </button>
          <button
            onClick={() => setActiveTab('horoscope')}
            className={`px-6 py-3 font-medium transition border-b-2 whitespace-nowrap ${
              activeTab === 'horoscope'
                ? 'border-purple-400 text-purple-400'
                : 'border-transparent text-gray-300 hover:text-white'
            }`}
          >
            🌟 Horoscope
          </button>
        </div>

        {/* Home Tab */}
        {activeTab === 'home' && (
          <div className="space-y-6">
            {/* Features Grid */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="bg-white rounded-lg shadow-lg p-6 hover:shadow-xl transition transform hover:scale-105">
                <div className="text-5xl mb-4">👤</div>
                <h2 className="text-xl font-bold text-gray-800 mb-2">Birth Details</h2>
                <p className="text-gray-600">Add and manage your birth information for personalized predictions.</p>
                <button
                  onClick={() => setActiveTab('birth-details')}
                  className="mt-4 text-purple-600 hover:text-purple-800 font-medium"
                >
                  Get Started →
                </button>
              </div>

              <div className="bg-white rounded-lg shadow-lg p-6 hover:shadow-xl transition transform hover:scale-105">
                <div className="text-5xl mb-4">🌟</div>
                <h2 className="text-xl font-bold text-gray-800 mb-2">Horoscopes</h2>
                <p className="text-gray-600">Get daily, weekly, monthly, and yearly horoscope predictions.</p>
                <button
                  onClick={() => setActiveTab('horoscope')}
                  className="mt-4 text-purple-600 hover:text-purple-800 font-medium"
                >
                  Generate Now →
                </button>
              </div>

              <div className="bg-white rounded-lg shadow-lg p-6 hover:shadow-xl transition transform hover:scale-105">
                <div className="text-5xl mb-4">📊</div>
                <h2 className="text-xl font-bold text-gray-800 mb-2">Life Scores</h2>
                <p className="text-gray-600">View your cosmic love, career, health, and luck scores.</p>
                <button
                  onClick={() => setActiveTab('horoscope')}
                  className="mt-4 text-purple-600 hover:text-purple-800 font-medium"
                >
                  View Scores →
                </button>
              </div>
            </div>

            {/* Getting Started Guide */}
            <div className="bg-white rounded-lg shadow-lg p-8">
              <h2 className="text-2xl font-bold text-gray-800 mb-6">🚀 Getting Started Guide</h2>
              <div className="space-y-4">
                <div className="flex items-start space-x-4">
                  <div className="bg-purple-600 text-white rounded-full w-8 h-8 flex items-center justify-center font-bold flex-shrink-0">1</div>
                  <div>
                    <h3 className="font-semibold text-gray-800">Add Your Birth Details</h3>
                    <p className="text-gray-600">Enter your birth date, time, and location. This information is essential for accurate astrological calculations.</p>
                  </div>
                </div>
                <div className="flex items-start space-x-4">
                  <div className="bg-purple-600 text-white rounded-full w-8 h-8 flex items-center justify-center font-bold flex-shrink-0">2</div>
                  <div>
                    <h3 className="font-semibold text-gray-800">Choose Horoscope Type</h3>
                    <p className="text-gray-600">Select from daily, weekly, monthly, or yearly horoscopes to match your planning needs.</p>
                  </div>
                </div>
                <div className="flex items-start space-x-4">
                  <div className="bg-purple-600 text-white rounded-full w-8 h-8 flex items-center justify-center font-bold flex-shrink-0">3</div>
                  <div>
                    <h3 className="font-semibold text-gray-800">Generate Your Horoscope</h3>
                    <p className="text-gray-600">Click to generate your personalized horoscope with predictions and cosmic insights.</p>
                  </div>
                </div>
                <div className="flex items-start space-x-4">
                  <div className="bg-purple-600 text-white rounded-full w-8 h-8 flex items-center justify-center font-bold flex-shrink-0">4</div>
                  <div>
                    <h3 className="font-semibold text-gray-800">View Your Results</h3>
                    <p className="text-gray-600">Check your life scores, lucky numbers, remedy suggestions, and detailed predictions.</p>
                  </div>
                </div>
              </div>
            </div>

            {/* Footer */}
            <div className="text-center text-white">
              <p className="text-sm">🔮 Astrology App • Discover Your Cosmic Destiny</p>
            </div>
          </div>
        )}

        {/* Birth Details Tab */}
        {activeTab === 'birth-details' && user && (
          <div>
            <BirthDetailsForm userId={user.id} />
          </div>
        )}

        {/* Horoscope Tab */}
        {activeTab === 'horoscope' && user && (
          <div>
            <HoroscopeDisplay userId={user.id} />
          </div>
        )}
      </div>
    </div>
  );
}
