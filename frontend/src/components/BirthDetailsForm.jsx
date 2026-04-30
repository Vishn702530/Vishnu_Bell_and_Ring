import React, { useState, useEffect } from 'react';
import { birthDetailsAPI } from '../services/api';

export default function BirthDetailsForm({ userId, onSuccess, onBirthDetailsLoaded }) {
  const [formData, setFormData] = useState({
    full_name: '',
    date_of_birth: '',
    time_of_birth: '',
    place_of_birth: '',
    latitude: '',
    longitude: '',
    timezone: 'UTC',
    is_primary: false,
  });
  const [birthDetails, setBirthDetails] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [showForm, setShowForm] = useState(false);
  const [loadingDetails, setLoadingDetails] = useState(false);

  useEffect(() => {
    if (userId) {
      loadBirthDetails();
    }
  }, [userId]);

  const loadBirthDetails = async () => {
    setLoadingDetails(true);
    try {
      const response = await birthDetailsAPI.getAll(userId, 1, 10);
      const details = response.data.data.items;
      setBirthDetails(details);
      if (onBirthDetailsLoaded) {
        onBirthDetailsLoaded(details);
      }
    } catch (err) {
      console.error('Failed to load birth details:', err);
    } finally {
      setLoadingDetails(false);
    }
  };

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData({
      ...formData,
      [name]: type === 'checkbox' ? checked : value,
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    setIsLoading(true);

    try {
      const response = await birthDetailsAPI.create(userId, formData);
      setSuccess('Birth details saved successfully!');
      setFormData({
        full_name: '',
        date_of_birth: '',
        time_of_birth: '',
        place_of_birth: '',
        latitude: '',
        longitude: '',
        timezone: 'UTC',
        is_primary: false,
      });
      setShowForm(false);
      await loadBirthDetails();
      if (onSuccess) {
        onSuccess(response.data.data);
      }
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to add birth details');
    } finally {
      setIsLoading(false);
    }
  };

  const handleDelete = async (detailId) => {
    if (!window.confirm('Are you sure you want to delete this birth detail?')) return;
    
    try {
      await birthDetailsAPI.delete(detailId);
      setSuccess('Birth detail deleted successfully');
      await loadBirthDetails();
    } catch (err) {
      setError('Failed to delete birth detail');
    }
  };

  return (
    <div className="space-y-6">
      {/* Existing Birth Details */}
      <div className="bg-white rounded-lg shadow-lg p-6">
        <h2 className="text-2xl font-bold mb-4 text-gray-800">📋 Your Birth Details</h2>
        
        {loadingDetails ? (
          <div className="text-center text-gray-600">Loading birth details...</div>
        ) : birthDetails.length === 0 ? (
          <div className="text-center text-gray-600 py-8">
            <p>No birth details added yet. Create one to generate horoscopes!</p>
          </div>
        ) : (
          <div className="space-y-4">
            {birthDetails.map((detail) => (
              <div key={detail.id} className="border-l-4 border-purple-600 pl-4 py-3 bg-purple-50 rounded">
                <div className="flex justify-between items-start">
                  <div className="flex-1">
                    <h3 className="font-semibold text-gray-800">{detail.full_name}</h3>
                    <p className="text-sm text-gray-600">📅 {detail.date_of_birth}</p>
                    <p className="text-sm text-gray-600">⏰ {detail.time_of_birth}</p>
                    <p className="text-sm text-gray-600">📍 {detail.place_of_birth}</p>
                    {detail.sun_sign && <p className="text-sm text-purple-600 font-medium">☀️ {detail.sun_sign}</p>}
                    {detail.is_primary && <span className="inline-block mt-2 bg-purple-600 text-white text-xs px-3 py-1 rounded-full">Primary</span>}
                  </div>
                  <button
                    onClick={() => handleDelete(detail.id)}
                    className="text-red-600 hover:text-red-800 font-medium text-sm ml-4"
                  >
                    Delete
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}

        <button
          onClick={() => setShowForm(!showForm)}
          className="mt-6 w-full bg-purple-600 hover:bg-purple-700 text-white font-bold py-2 px-4 rounded-lg transition"
        >
          {showForm ? '✕ Cancel' : '+ Add New Birth Detail'}
        </button>
      </div>

      {/* Birth Details Form */}
      {showForm && (
        <div className="bg-white rounded-lg shadow-lg p-6">
          <h3 className="text-xl font-bold mb-4 text-gray-800">Add Birth Details</h3>

          {error && (
            <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
              {error}
            </div>
          )}

          {success && (
            <div className="bg-green-100 border border-green-400 text-green-700 px-4 py-3 rounded mb-4">
              {success}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-gray-700 font-medium mb-2">Full Name *</label>
                <input
                  type="text"
                  name="full_name"
                  value={formData.full_name}
                  onChange={handleChange}
                  placeholder="Your full name"
                  required
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600"
                />
              </div>

              <div>
                <label className="block text-gray-700 font-medium mb-2">Date of Birth *</label>
                <input
                  type="date"
                  name="date_of_birth"
                  value={formData.date_of_birth}
                  onChange={handleChange}
                  required
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600"
                />
              </div>

              <div>
                <label className="block text-gray-700 font-medium mb-2">Time of Birth *</label>
                <input
                  type="time"
                  name="time_of_birth"
                  value={formData.time_of_birth}
                  onChange={handleChange}
                  required
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600"
                />
              </div>

              <div>
                <label className="block text-gray-700 font-medium mb-2">Place of Birth *</label>
                <input
                  type="text"
                  name="place_of_birth"
                  value={formData.place_of_birth}
                  onChange={handleChange}
                  placeholder="City, Country"
                  required
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600"
                />
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label className="block text-gray-700 font-medium mb-2">Latitude</label>
                <input
                  type="number"
                  name="latitude"
                  value={formData.latitude}
                  onChange={handleChange}
                  placeholder="e.g., 28.7041"
                  step="0.01"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600"
                />
              </div>

              <div>
                <label className="block text-gray-700 font-medium mb-2">Longitude</label>
                <input
                  type="number"
                  name="longitude"
                  value={formData.longitude}
                  onChange={handleChange}
                  placeholder="e.g., 77.1025"
                  step="0.01"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600"
                />
              </div>

              <div>
                <label className="block text-gray-700 font-medium mb-2">Timezone</label>
                <select
                  name="timezone"
                  value={formData.timezone}
                  onChange={handleChange}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-600"
                >
                  <option>UTC</option>
                  <option>IST</option>
                  <option>EST</option>
                  <option>CST</option>
                  <option>PST</option>
                </select>
              </div>
            </div>

            <div className="flex items-center">
              <input
                type="checkbox"
                id="is_primary"
                name="is_primary"
                checked={formData.is_primary}
                onChange={handleChange}
                className="w-4 h-4 text-purple-600"
              />
              <label htmlFor="is_primary" className="ml-2 text-gray-700">
                Set as primary birth detail
              </label>
            </div>

            <button
              type="submit"
              disabled={isLoading}
              className="w-full bg-purple-600 hover:bg-purple-700 text-white font-bold py-2 px-4 rounded-lg transition disabled:opacity-50"
            >
              {isLoading ? 'Saving...' : 'Save Birth Details'}
            </button>
          </form>
        </div>
      )}
    </div>
  );
}
