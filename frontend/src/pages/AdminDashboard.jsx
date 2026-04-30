import React, { useState, useEffect } from 'react';

export default function AdminDashboard() {
  const [stats, setStats] = useState({
    totalUsers: 0,
    totalAstrologers: 0,
    totalBookings: 0,
    totalRevenue: 0,
  });

  const [activeTab, setActiveTab] = useState('overview');

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    setStats({
      totalUsers: 1250,
      totalAstrologers: 85,
      totalBookings: 3420,
      totalRevenue: 45320,
    });
  };

  return (
    <div className="min-h-screen bg-gray-100">
      {/* Admin Header */}
      <div className="bg-gradient-to-r from-indigo-900 to-purple-900 text-white p-6">
        <h1 className="text-3xl font-bold">Admin Dashboard</h1>
        <p className="text-gray-300 mt-2">Manage users, astrologers, and bookings</p>
      </div>

      <div className="container mx-auto px-4 py-8">
        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <StatCard
            title="Total Users"
            value={stats.totalUsers}
            icon="👥"
            color="blue"
          />
          <StatCard
            title="Astrologers"
            value={stats.totalAstrologers}
            icon="🔮"
            color="purple"
          />
          <StatCard
            title="Bookings"
            value={stats.totalBookings}
            icon="📅"
            color="green"
          />
          <StatCard
            title="Revenue"
            value={`₹${stats.totalRevenue}`}
            icon="💰"
            color="yellow"
          />
        </div>

        {/* Tabs */}
        <div className="mb-6 flex space-x-4 border-b">
          {['overview', 'users', 'astrologers', 'bookings', 'payments', 'reports'].map(
            (tab) => (
              <button
                key={tab}
                onClick={() => setActiveTab(tab)}
                className={`px-4 py-2 font-medium border-b-2 transition ${
                  activeTab === tab
                    ? 'border-purple-600 text-purple-600'
                    : 'border-transparent text-gray-600 hover:text-gray-800'
                }`}
              >
                {tab.charAt(0).toUpperCase() + tab.slice(1)}
              </button>
            )
          )}
        </div>

        {/* Tab Content */}
        <div className="bg-white rounded-lg shadow-lg p-6">
          {activeTab === 'overview' && <OverviewTab />}
          {activeTab === 'users' && <UsersTab />}
          {activeTab === 'astrologers' && <AstrologersTab />}
          {activeTab === 'bookings' && <BookingsTab />}
          {activeTab === 'payments' && <PaymentsTab />}
          {activeTab === 'reports' && <ReportsTab />}
        </div>
      </div>
    </div>
  );
}

function StatCard({ title, value, icon, color }) {
  const colorClass = {
    blue: 'bg-blue-50 border-blue-200',
    purple: 'bg-purple-50 border-purple-200',
    green: 'bg-green-50 border-green-200',
    yellow: 'bg-yellow-50 border-yellow-200',
  }[color];

  return (
    <div className={`border rounded-lg p-6 ${colorClass}`}>
      <div className="flex justify-between items-start">
        <div>
          <p className="text-gray-600 text-sm font-medium">{title}</p>
          <p className="text-3xl font-bold mt-2">{value}</p>
        </div>
        <span className="text-3xl">{icon}</span>
      </div>
    </div>
  );
}

function OverviewTab() {
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div>
          <h3 className="text-lg font-bold mb-4">Recent Activity</h3>
          <div className="space-y-3">
            {['New user registered', 'Booking completed', 'Payment received', 'Review posted'].map(
              (activity, idx) => (
                <div key={idx} className="border-l-4 border-purple-600 pl-4 py-2">
                  <p className="text-gray-700">{activity}</p>
                  <p className="text-gray-500 text-sm">2 hours ago</p>
                </div>
              )
            )}
          </div>
        </div>

        <div>
          <h3 className="text-lg font-bold mb-4">System Health</h3>
          <div className="space-y-3">
            <HealthMetric label="API Server" status="online" />
            <HealthMetric label="Database" status="online" />
            <HealthMetric label="Payment Gateway" status="online" />
            <HealthMetric label="Email Service" status="online" />
          </div>
        </div>
      </div>
    </div>
  );
}

function HealthMetric({ label, status }) {
  return (
    <div className="flex justify-between items-center p-3 bg-gray-50 rounded">
      <span className="text-gray-700">{label}</span>
      <span
        className={`px-3 py-1 rounded text-sm font-medium ${
          status === 'online'
            ? 'bg-green-100 text-green-800'
            : 'bg-red-100 text-red-800'
        }`}
      >
        {status}
      </span>
    </div>
  );
}

function UsersTab() {
  return (
    <div>
      <div className="flex justify-between items-center mb-4">
        <h3 className="text-lg font-bold">User Management</h3>
        <input
          type="text"
          placeholder="Search users..."
          className="px-4 py-2 border border-gray-300 rounded-lg"
        />
      </div>
      <table className="w-full">
        <thead className="bg-gray-50">
          <tr>
            <th className="px-6 py-3 text-left text-sm font-semibold text-gray-700">Name</th>
            <th className="px-6 py-3 text-left text-sm font-semibold text-gray-700">Email</th>
            <th className="px-6 py-3 text-left text-sm font-semibold text-gray-700">Status</th>
            <th className="px-6 py-3 text-left text-sm font-semibold text-gray-700">Actions</th>
          </tr>
        </thead>
        <tbody>
          {[1, 2, 3].map((user) => (
            <tr key={user} className="border-b hover:bg-gray-50">
              <td className="px-6 py-4">User {user}</td>
              <td className="px-6 py-4">user{user}@example.com</td>
              <td className="px-6 py-4">
                <span className="bg-green-100 text-green-800 px-3 py-1 rounded text-sm">
                  Active
                </span>
              </td>
              <td className="px-6 py-4 space-x-2">
                <button className="text-blue-600 hover:text-blue-800">View</button>
                <button className="text-red-600 hover:text-red-800">Block</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function AstrologersTab() {
  return (
    <div>
      <h3 className="text-lg font-bold mb-4">Astrologer Management</h3>
      <div className="space-y-4">
        {[1, 2, 3].map((ast) => (
          <div key={ast} className="border rounded-lg p-4 flex justify-between items-center">
            <div>
              <h4 className="font-bold">Astrologer {ast}</h4>
              <p className="text-gray-600 text-sm">Specialization: Vedic Astrology</p>
              <p className="text-gray-600 text-sm">Rating: ⭐ 4.{ast + 2}/5</p>
            </div>
            <div className="space-x-2">
              <button className="bg-purple-600 text-white px-4 py-2 rounded">Approve</button>
              <button className="bg-red-600 text-white px-4 py-2 rounded">Reject</button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function BookingsTab() {
  return (
    <div>
      <h3 className="text-lg font-bold mb-4">Booking Management</h3>
      <table className="w-full">
        <thead className="bg-gray-50">
          <tr>
            <th className="px-6 py-3 text-left text-sm font-semibold">Booking ID</th>
            <th className="px-6 py-3 text-left text-sm font-semibold">Date</th>
            <th className="px-6 py-3 text-left text-sm font-semibold">Status</th>
            <th className="px-6 py-3 text-left text-sm font-semibold">Action</th>
          </tr>
        </thead>
        <tbody>
          {[1, 2, 3].map((booking) => (
            <tr key={booking} className="border-b hover:bg-gray-50">
              <td className="px-6 py-4">BK#{1000 + booking}</td>
              <td className="px-6 py-4">2024-01-{15 + booking}</td>
              <td className="px-6 py-4">
                <span className="bg-blue-100 text-blue-800 px-3 py-1 rounded text-sm">
                  Confirmed
                </span>
              </td>
              <td className="px-6 py-4">
                <button className="text-blue-600 hover:text-blue-800">Details</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function PaymentsTab() {
  return (
    <div>
      <h3 className="text-lg font-bold mb-4">Payment Management</h3>
      <table className="w-full">
        <thead className="bg-gray-50">
          <tr>
            <th className="px-6 py-3 text-left text-sm font-semibold">Transaction ID</th>
            <th className="px-6 py-3 text-left text-sm font-semibold">Amount</th>
            <th className="px-6 py-3 text-left text-sm font-semibold">Status</th>
            <th className="px-6 py-3 text-left text-sm font-semibold">Date</th>
          </tr>
        </thead>
        <tbody>
          {[1, 2, 3].map((payment) => (
            <tr key={payment} className="border-b hover:bg-gray-50">
              <td className="px-6 py-4">TXN#{Math.random().toString(36).substring(7)}</td>
              <td className="px-6 py-4">₹{500 + payment * 100}</td>
              <td className="px-6 py-4">
                <span className="bg-green-100 text-green-800 px-3 py-1 rounded text-sm">
                  Success
                </span>
              </td>
              <td className="px-6 py-4">2024-01-{10 + payment}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function ReportsTab() {
  return (
    <div>
      <h3 className="text-lg font-bold mb-4">Reports & Analytics</h3>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-gray-50 rounded-lg p-6">
          <h4 className="font-bold mb-4">User Growth (Last 30 Days)</h4>
          <div className="h-40 bg-white rounded flex items-center justify-center">
            <p className="text-gray-500">Chart Placeholder</p>
          </div>
        </div>
        <div className="bg-gray-50 rounded-lg p-6">
          <h4 className="font-bold mb-4">Revenue Analytics</h4>
          <div className="h-40 bg-white rounded flex items-center justify-center">
            <p className="text-gray-500">Chart Placeholder</p>
          </div>
        </div>
      </div>
      <div className="mt-6 space-y-2">
        <button className="bg-purple-600 text-white px-4 py-2 rounded">Download User Report (CSV)</button>
        <button className="bg-purple-600 text-white px-4 py-2 rounded">Download Revenue Report (PDF)</button>
      </div>
    </div>
  );
}
