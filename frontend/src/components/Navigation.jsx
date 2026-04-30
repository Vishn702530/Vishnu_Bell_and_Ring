import React from 'react';
import { Link, useNavigate } from 'react-router-dom';

export default function Navigation({ user, onLogout }) {
  const navigate = useNavigate();

  const handleLogout = () => {
    onLogout();
    navigate('/login');
  };

  return (
    <nav className="bg-gradient-to-r from-purple-900 to-blue-900 shadow-lg">
      <div className="container mx-auto px-4 py-4 flex justify-between items-center">
        <Link to="/dashboard" className="flex items-center space-x-2">
          <span className="text-2xl">🔮</span>
          <span className="text-white font-bold text-xl">Astrology App</span>
        </Link>

        <div className="flex items-center space-x-6">
          {user && (
            <div className="flex items-center space-x-4">
              <div className="text-white text-sm">
                <p className="font-semibold">{user.full_name}</p>
                <p className="text-gray-300 text-xs">{user.email}</p>
              </div>
              <button
                onClick={handleLogout}
                className="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-lg transition"
              >
                Logout
              </button>
            </div>
          )}
        </div>
      </div>
    </nav>
  );
}
