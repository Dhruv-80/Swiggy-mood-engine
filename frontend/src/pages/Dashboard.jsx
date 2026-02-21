import { useEffect, useState } from 'react';
import { getDashboard } from '../api/endpoints';
import StatCard from '../components/StatCard';

export default function Dashboard() {
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        getDashboard()
            .then(setData)
            .catch((err) => setError(err.response?.data?.error || 'Failed to load dashboard'))
            .finally(() => setLoading(false));
    }, []);

    if (loading) {
        return (
            <div className="min-h-screen flex items-center justify-center pt-20">
                <span className="text-2xl animate-spin">🔄</span>
            </div>
        );
    }

    if (error) {
        return (
            <div className="min-h-screen flex items-center justify-center pt-20 px-4">
                <div className="glass-card p-6 text-center max-w-sm">
                    <span className="text-3xl mb-3 block">❌</span>
                    <p className="text-red-400 text-sm">{error}</p>
                </div>
            </div>
        );
    }

    const moodFreq = data?.mood_frequency || {};
    const avgSpend = data?.avg_spend_per_mood || {};
    const topMood = Object.entries(moodFreq).sort((a, b) => b[1] - a[1])[0];

    const moodColors = {
        Stress: '#ef4444', Happy: '#10b981', Tired: '#8b5cf6',
        Gym: '#3b82f6', Lonely: '#f59e0b', Neutral: '#94a3b8',
    };

    const moodEmojis = {
        Stress: '😰', Happy: '😊', Tired: '😴',
        Gym: '💪', Lonely: '😔', Neutral: '😐',
    };

    return (
        <div className="min-h-screen px-4 pt-20 pb-10">
            <div className="max-w-4xl mx-auto">
                {/* Header */}
                <div className="mb-8 animate-fade-in">
                    <h1 className="text-3xl font-bold text-white mb-1">📊 Dashboard</h1>
                    <p className="text-[#94a3b8] text-sm">Your eating patterns and mood insights</p>
                </div>

                {/* Stat Cards Row */}
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
                    <StatCard
                        icon="📝"
                        label="Mood Logs"
                        value={data.total_mood_logs}
                        color="#8b5cf6"
                    />
                    <StatCard
                        icon="🛒"
                        label="Orders"
                        value={data.total_orders}
                        color="#ff6b35"
                    />
                    <StatCard
                        icon="🌙"
                        label="Late Night"
                        value={data.late_night_orders}
                        sub="orders after 10 PM"
                        color="#f59e0b"
                    />
                    <StatCard
                        icon="🍔"
                        label="Junk Ratio"
                        value={`${(data.junk_ratio * 100).toFixed(0)}%`}
                        sub="of all orders"
                        color={data.junk_ratio > 0.5 ? '#ef4444' : '#10b981'}
                    />
                </div>

                {/* Mood Frequency */}
                <div className="glass-card p-6 mb-6 animate-fade-in">
                    <h2 className="text-lg font-semibold text-white mb-4">🎭 Mood Frequency</h2>
                    {Object.keys(moodFreq).length > 0 ? (
                        <div className="space-y-3">
                            {Object.entries(moodFreq)
                                .sort((a, b) => b[1] - a[1])
                                .map(([mood, count]) => {
                                    const maxCount = Math.max(...Object.values(moodFreq));
                                    const pct = maxCount > 0 ? (count / maxCount) * 100 : 0;
                                    return (
                                        <div key={mood} className="flex items-center gap-3">
                                            <span className="text-lg w-6">{moodEmojis[mood] || '🤔'}</span>
                                            <span className="text-sm text-[#94a3b8] w-16">{mood}</span>
                                            <div className="flex-1 h-3 rounded-full bg-white/5 overflow-hidden">
                                                <div
                                                    className="h-full rounded-full transition-all duration-700"
                                                    style={{
                                                        width: `${pct}%`,
                                                        background: moodColors[mood] || '#64748b',
                                                    }}
                                                />
                                            </div>
                                            <span className="text-sm font-medium text-white w-8 text-right">{count}</span>
                                        </div>
                                    );
                                })}
                        </div>
                    ) : (
                        <p className="text-[#64748b] text-sm">No mood data yet. Start by analyzing your mood!</p>
                    )}
                </div>

                {/* Avg Spend per Mood */}
                <div className="glass-card p-6 animate-fade-in">
                    <h2 className="text-lg font-semibold text-white mb-4">💸 Avg Spend per Mood</h2>
                    {Object.keys(avgSpend).length > 0 ? (
                        <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
                            {Object.entries(avgSpend).map(([mood, avg]) => (
                                <div key={mood} className="text-center p-3 rounded-xl bg-white/[0.03]">
                                    <span className="text-2xl">{moodEmojis[mood] || '🤔'}</span>
                                    <p className="text-xs text-[#94a3b8] mt-1">{mood}</p>
                                    <p className="text-lg font-bold text-[#ff6b35] mt-0.5">₹{avg}</p>
                                </div>
                            ))}
                        </div>
                    ) : (
                        <p className="text-[#64748b] text-sm">No order data yet. Place some orders to see spending patterns!</p>
                    )}
                </div>

                {/* Top Mood Badge */}
                {topMood && (
                    <div className="mt-6 text-center animate-fade-in">
                        <div className="inline-block glass-card px-6 py-3">
                            <span className="text-xs text-[#64748b]">Your most frequent mood</span>
                            <div className="flex items-center justify-center gap-2 mt-1">
                                <span className="text-2xl">{moodEmojis[topMood[0]]}</span>
                                <span className="text-lg font-bold" style={{ color: moodColors[topMood[0]] }}>
                                    {topMood[0]}
                                </span>
                                <span className="text-sm text-[#94a3b8]">({topMood[1]}x)</span>
                            </div>
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}
