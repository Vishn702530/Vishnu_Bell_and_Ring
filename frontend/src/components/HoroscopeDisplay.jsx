import React, { useState, useEffect } from 'react';
import { horoscopeAPI, birthDetailsAPI } from '../services/api';

export default function HoroscopeDisplay({ userId }) {
  const [horoscopes, setHoroscopes] = useState([]);
  const [birthDetails, setBirthDetails] = useState([]);
  const [selectedDetail, setSelectedDetail] = useState('');
  const [horoscopeType, setHoroscopeType] = useState('daily');
  const [predictionDate, setPredictionDate] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isLoadingHistory, setIsLoadingHistory] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [selectedHoroscope, setSelectedHoroscope] = useState(null);
  const [activeTab, setActiveTab] = useState('generate');

  // Load birth details
  useEffect(() => {
    if (userId) {
      loadBirthDetails();
      loadHoroscopeHistory();
    }
  }, [userId]);

  const loadBirthDetails = async () => {
    try {
      const response = await birthDetailsAPI.getAll(userId, 1, 10);
      const details = response.data.data.items;
      setBirthDetails(details);
      if (details.length > 0) {
        setSelectedDetail(details[0].id);
      }
    } catch (err) {
      console.error('Failed to load birth details:', err);
    }
  };

  const loadHoroscopeHistory = async () => {
    setIsLoadingHistory(true);
    try {
      const response = await horoscopeAPI.getHistory(userId, 1, 20);
      setHoroscopes(response.data.data.items || []);
    } catch (err) {
      console.error('Failed to load horoscope history:', err);
    } finally {
      setIsLoadingHistory(false);
    }
  };

  const handleGenerateHoroscope = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    setIsLoading(true);

    if (!selectedDetail) {
      setError('Please select a birth detail first');
      setIsLoading(false);
      return;
    }

    try {
      const payload = {
        birth_detail_id: selectedDetail,
        horoscope_type: horoscopeType,
        prediction_date: predictionDate || new Date().toISOString().split('T')[0],
      };

      const response = await horoscopeAPI.generate(payload);
      const newHoroscope = response.data.data;
      
      setSuccess(`${horoscopeType.charAt(0).toUpperCase() + horoscopeType.slice(1)} horoscope generated successfully!`);
      setSelectedHoroscope(newHoroscope);
      setActiveTab('results');
      
      // Reload history
      await loadHoroscopeHistory();
      
      // Clear form
      setPredictionDate('');
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to generate horoscope');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSelectHistory = async (horoscope) => {
    setSelectedHoroscope(horoscope);
    setActiveTab('results');
  };

  const getScoreColor = (score) => {
    if (score >= 80) return 'bg-green-500';
    if (score >= 60) return 'bg-yellow-500';
    return 'bg-red-500';
  };

  return (
    <div className="space-y-6">
      {/* Tabs */}
      <div className="flex space-x-4 border-b border-gray-300">
        <button
          onClick={() => setActiveTab('generate')}
          className={`px-6 py-3 font-medium transition border-b-2 ${
            activeTab === 'generate'
              ? 'border-purple-600 text-purple-600'
              : 'border-transparent text-gray-600 hover:text-gray-800'
          }`}
        >
          🌟 Generate Horoscope
        </button>
        <button
          onClick={() => setActiveTab('history')}
          className={`px-6 py-3 font-medium transition border-b-2 ${
            activeTab === 'history'
              ? 'border-purple-600 text-purple-600'
              : 'border-transparent text-gray-600 hover:text-gray-800'
          }`}
        >
          📜 History
        </button>
        {selectedHoroscope && (
          <button
            onClick={() => setActiveTab('results')}
            className={`px-6 py-3 font-medium transition border-b-2 ${
              activeTab === 'results'
                ? 'border-purple-600 text-purple-600'
                : 'border-transparent text-gray-600 hover:text-gray-800'
            }`}
          >
            ✨ Results
          </button>
        )}
      </div>

      {error && (
        <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
          {error}
        </div>
      )}

      {success && (
        <div className="bg-green-100 border border-green-400 text-green-700 px-4 py-3 rounded">
          {success}
        </div>
      )}

      {/* Generate Tab */}
      {activeTab === 'generate' && (
        <div className="bg-white rounded-lg shadow-lg p-6">
          <h2 className="text-2xl font-bold mb-6 text-gray-800">Generate Your Horoscope</h2>

          {birthDetails.length === 0 ? (
            <div className="bg-blue-100 border border-blue-400 text-blue-700 px-4 py-3 rounded">
              You need to add birth details first to generate a horoscope. Please add your birth information in the Birth Details section.
            </div>
          ) : (
            <form onSubmit={handleGenerateHoroscope} className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className="block text-gray-700 font-medium mb-2">Select Birth Detail *</label>
                  <select
                    value={selectedDetail}
                    onChange={(e) => setSelectedDetail(e.target.value)}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600"
                  >
                    {birthDetails.map((detail) => (
                      <option key={detail.id} value={detail.id}>
                        {detail.full_name} - {detail.date_of_birth}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-gray-700 font-medium mb-2">Horoscope Type *</label>
                  <select
                    value={horoscopeType}
                    onChange={(e) => setHoroscopeType(e.target.value)}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600"
                  >
                    <option value="daily">Daily</option>
                    <option value="weekly">Weekly</option>
                    <option value="monthly">Monthly</option>
                    <option value="yearly">Yearly</option>
                  </select>
                </div>
              </div>

              <div>
                <label className="block text-gray-700 font-medium mb-2">Prediction Date (Optional)</label>
                <input
                  type="date"
                  value={predictionDate}
                  onChange={(e) => setPredictionDate(e.target.value)}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600"
                />
              </div>

              <button
                type="submit"
                disabled={isLoading}
                className="w-full bg-purple-600 hover:bg-purple-700 text-white font-bold py-3 px-4 rounded-lg transition disabled:opacity-50"
              >
                {isLoading ? 'Generating...' : '🔮 Generate Horoscope'}
              </button>
            </form>
          )}
        </div>
      )}

      {/* History Tab */}
      {activeTab === 'history' && (
        <div className="bg-white rounded-lg shadow-lg p-6">
          <h2 className="text-2xl font-bold mb-6 text-gray-800">Horoscope History</h2>

          {isLoadingHistory ? (
            <div className="text-center text-gray-600">Loading history...</div>
          ) : horoscopes.length === 0 ? (
            <div className="text-center text-gray-600 py-8">
              No horoscopes generated yet. Create one to see your history!
            </div>
          ) : (
            <div className="space-y-4">
              {horoscopes.map((horoscope) => (
                <div
                  key={horoscope.id}
                  onClick={() => handleSelectHistory(horoscope)}
                  className="border-l-4 border-purple-600 pl-4 py-3 bg-purple-50 rounded cursor-pointer hover:bg-purple-100 transition"
                >
                  <div className="flex justify-between items-start">
                    <div>
                      <h3 className="font-semibold text-gray-800 capitalize">
                        {horoscope.horoscope_type} Horoscope
                      </h3>
                      <p className="text-sm text-gray-600">
                        Valid from {horoscope.valid_from} to {horoscope.valid_till}
                      </p>
                      <p className="text-sm text-purple-600 font-medium mt-2">Click to view details</p>
                    </div>
                    <div className="text-3xl">⭐</div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Results Tab */}
      {activeTab === 'results' && selectedHoroscope && (
        <div className="bg-white rounded-lg shadow-lg p-6">
          <h2 className="text-2xl font-bold mb-6 text-gray-800">
            {selectedHoroscope.horoscope_type.charAt(0).toUpperCase() + selectedHoroscope.horoscope_type.slice(1)} Horoscope Results ✨
          </h2>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
            <div className="bg-blue-50 p-4 rounded-lg">
              <p className="text-sm text-gray-600">Valid Period</p>
              <p className="font-semibold text-gray-800">
                {selectedHoroscope.valid_from} to {selectedHoroscope.valid_till}
              </p>
            </div>
          </div>

          {/* Life Scores */}
          <div className="mb-8">
            <h3 className="text-xl font-bold mb-4 text-gray-800">Life Scores</h3>
            <div className="space-y-4">
              {[
                { label: '❤️ Love Score', score: selectedHoroscope.love_score || 0 },
                { label: '💼 Career Score', score: selectedHoroscope.career_score || 0 },
                { label: '🍀 Luck Score', score: selectedHoroscope.luck_score || 0 },
                { label: '🏥 Health Score', score: selectedHoroscope.health_score || 0 },
              ].map((item, idx) => (
                <div key={idx}>
                  <div className="flex justify-between mb-2">
                    <span className="font-medium text-gray-800">{item.label}</span>
                    <span className="text-purple-600 font-bold">{item.score}/100</span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-3">
                    <div
                      className={`h-3 rounded-full transition ${getScoreColor(item.score)}`}
                      style={{ width: `${item.score}%` }}
                    ></div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Prediction Text */}
          <div className="mb-8">
            <h3 className="text-xl font-bold mb-4 text-gray-800">Prediction</h3>
            <div className="bg-purple-50 p-6 rounded-lg border-l-4 border-purple-600">
              <p className="text-gray-700 leading-relaxed">
                {selectedHoroscope.prediction_text || 'Your cosmic predictions will be displayed here.'}
              </p>
            </div>
          </div>

          {/* Lucky Numbers */}
          {selectedHoroscope.lucky_numbers && selectedHoroscope.lucky_numbers.length > 0 && (
            <div className="mb-8">
              <h3 className="text-xl font-bold mb-4 text-gray-800">🎲 Lucky Numbers</h3>
              <div className="flex flex-wrap gap-3">
                {selectedHoroscope.lucky_numbers.map((num, idx) => (
                  <span key={idx} className="bg-purple-600 text-white px-4 py-2 rounded-full font-bold">
                    {num}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Lucky Colors */}
          {selectedHoroscope.lucky_colors && selectedHoroscope.lucky_colors.length > 0 && (
            <div className="mb-8">
              <h3 className="text-xl font-bold mb-4 text-gray-800">🎨 Lucky Colors</h3>
              <div className="flex flex-wrap gap-3">
                {selectedHoroscope.lucky_colors.map((color, idx) => (
                  <span key={idx} className="px-4 py-2 rounded-lg font-medium bg-gray-100 text-gray-800 border border-gray-300">
                    {color}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Remedy Suggestions */}
          {selectedHoroscope.remedy_suggestions && (
            <div className="mb-8">
              <h3 className="text-xl font-bold mb-4 text-gray-800">💎 Remedy Suggestions</h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {selectedHoroscope.remedy_suggestions.mantra && (
                  <div className="bg-blue-50 p-4 rounded-lg">
                    <p className="text-sm text-gray-600 mb-1">Mantra</p>
                    <p className="font-semibold text-gray-800">{selectedHoroscope.remedy_suggestions.mantra}</p>
                  </div>
                )}
                {selectedHoroscope.remedy_suggestions.gemstone && (
                  <div className="bg-green-50 p-4 rounded-lg">
                    <p className="text-sm text-gray-600 mb-1">Gemstone</p>
                    <p className="font-semibold text-gray-800">{selectedHoroscope.remedy_suggestions.gemstone}</p>
                  </div>
                )}
                {selectedHoroscope.remedy_suggestions.day && (
                  <div className="bg-yellow-50 p-4 rounded-lg">
                    <p className="text-sm text-gray-600 mb-1">Auspicious Day</p>
                    <p className="font-semibold text-gray-800">{selectedHoroscope.remedy_suggestions.day}</p>
                  </div>
                )}
              </div>
            </div>
          )}

          <button
            onClick={() => setActiveTab('generate')}
            className="w-full bg-purple-600 hover:bg-purple-700 text-white font-bold py-2 px-4 rounded-lg transition"
          >
            ← Generate Another Horoscope
          </button>
        </div>
      )}
    </div>
  );
}
