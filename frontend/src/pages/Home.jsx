import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useMood } from '../context/MoodContext';
import { analyzeMood, getRecommendations, checkNudges, storeMoodLog, getAddresses } from '../api/endpoints';

const moodEmojis = {
    Stress: '😰', Happy: '😊', Tired: '😴',
    Gym: '💪', Lonely: '😔', Neutral: '😐',
};

export default function Home() {
    const navigate = useNavigate();
    const { setMoodData, setRecommendations, setNudges, setInputText, loading, setLoading, setError } = useMood();
    const [text, setText] = useState('');
    const [budget, setBudget] = useState(300);
    const [localMood, setLocalMood] = useState(null);
    const [step, setStep] = useState('input'); // 'input' | 'analyzing' | 'result'
    const [addressId, setAddressId] = useState('');
    const [addresses, setAddresses] = useState([]);

    // Fetch addresses on mount
    useEffect(() => {
        getAddresses()
            .then((res) => {
                const addrs = res?.data?.addresses || [];
                setAddresses(addrs);
                if (addrs.length > 0) {
                    setAddressId(addrs[0].id);
                }
            })
            .catch(() => { });
    }, []);

    const handleAnalyze = async () => {
        if (!text.trim()) return;

        setLoading(true);
        setError(null);
        setStep('analyzing');

        try {
            const mood = await analyzeMood(text);
            setLocalMood(mood);
            setMoodData(mood);
            setInputText(text);
            setStep('result');

            storeMoodLog({ ...mood, input_text: text }).catch(() => { });
        } catch (err) {
            setError(err.response?.data?.error || 'Mood analysis failed');
            setStep('input');
        } finally {
            setLoading(false);
        }
    };

    const handleGetPicks = async () => {
        if (!addressId) {
            setError('No delivery address available. Please add one in Swiggy.');
            return;
        }

        setLoading(true);
        try {
            // Check nudges
            const nudgeResult = await checkNudges({
                moodData: localMood,
                orderValue: budget,
            });
            setNudges(nudgeResult);

            // Get recommendations
            const recs = await getRecommendations({
                text,
                budget,
                addressId,
            });
            setRecommendations(recs);
            navigate('/recommendations');
        } catch (err) {
            setError(err.response?.data?.error || 'Failed to get recommendations');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen flex items-center justify-center px-4 pt-20 pb-10">
            <div className="w-full max-w-lg">
                {/* Header */}
                <div className="text-center mb-8 animate-fade-in">
                    <h1 className="text-4xl font-bold mb-2">
                        <span className="bg-gradient-to-r from-[#ff6b35] to-[#ff8c42] bg-clip-text text-transparent">
                            How are you feeling?
                        </span>
                    </h1>
                    <p className="text-[#94a3b8] text-sm">
                        Tell us your mood and we'll find the perfect meal for you.
                    </p>
                </div>

                {/* Input Card */}
                {(step === 'input' || step === 'analyzing') && (
                    <div className="glass-card p-6 animate-fade-in-delay">
                        <textarea
                            value={text}
                            onChange={(e) => setText(e.target.value)}
                            placeholder="e.g. I'm stressed about deadlines and need comfort food..."
                            rows={4}
                            maxLength={500}
                            disabled={loading}
                            className="w-full bg-transparent border border-white/10 rounded-xl p-4 text-white placeholder-[#64748b] focus:outline-none focus:border-[#ff6b35]/50 focus:ring-1 focus:ring-[#ff6b35]/30 transition-all resize-none text-sm"
                        />
                        <div className="flex items-center justify-between mt-3 mb-4">
                            <span className="text-xs text-[#64748b]">{text.length}/500</span>
                            <div className="flex items-center gap-2">
                                <span className="text-xs text-[#94a3b8]">Budget:</span>
                                <input
                                    type="number"
                                    value={budget}
                                    onChange={(e) => setBudget(Number(e.target.value))}
                                    className="w-20 bg-white/5 border border-white/10 rounded-lg px-2 py-1 text-white text-xs text-center focus:outline-none focus:border-[#ff6b35]/50"
                                />
                            </div>
                        </div>

                        {/* Address selector */}
                        {addresses.length > 1 && (
                            <div className="mb-4">
                                <label className="text-xs text-[#94a3b8] mb-1 block">Deliver to:</label>
                                <select
                                    value={addressId}
                                    onChange={(e) => setAddressId(e.target.value)}
                                    className="w-full bg-white/5 border border-white/10 rounded-lg px-3 py-2 text-white text-xs focus:outline-none focus:border-[#ff6b35]/50 appearance-none"
                                >
                                    {addresses.map((a) => (
                                        <option key={a.id} value={a.id} className="bg-[#1a1a2e]">
                                            {a.addressLine?.substring(0, 60)}...
                                        </option>
                                    ))}
                                </select>
                            </div>
                        )}

                        <button
                            onClick={handleAnalyze}
                            disabled={loading || !text.trim()}
                            className="btn-glow w-full text-sm"
                        >
                            {loading ? (
                                <span className="flex items-center justify-center gap-2">
                                    <span className="animate-spin">🔄</span> Analyzing your mood...
                                </span>
                            ) : (
                                '🧠 Analyze My Mood'
                            )}
                        </button>
                    </div>
                )}

                {/* Mood Result */}
                {step === 'result' && localMood && (
                    <div className="space-y-4 animate-fade-in">
                        <div className="glass-card p-6 text-center animate-pulse-glow">
                            <span className="text-5xl mb-3 block">{moodEmojis[localMood.mood] || '🤔'}</span>
                            <h2 className="text-2xl font-bold text-white mb-1">{localMood.mood}</h2>
                            <div className="flex justify-center gap-6 mt-3">
                                <div>
                                    <p className="text-xs text-[#64748b]">Intensity</p>
                                    <p className="text-lg font-semibold text-[#8b5cf6]">
                                        {(localMood.intensity * 100).toFixed(0)}%
                                    </p>
                                </div>
                                <div>
                                    <p className="text-xs text-[#64748b]">Binge Risk</p>
                                    <p className={`text-lg font-semibold ${localMood.risk_of_binge > 0.7 ? 'text-[#ef4444]' : 'text-[#10b981]'
                                        }`}>
                                        {(localMood.risk_of_binge * 100).toFixed(0)}%
                                    </p>
                                </div>
                            </div>
                        </div>

                        <button
                            onClick={handleGetPicks}
                            disabled={loading}
                            className="btn-glow w-full text-sm"
                        >
                            {loading ? (
                                <span className="flex items-center justify-center gap-2">
                                    <span className="animate-spin">🔄</span> Finding perfect meals...
                                </span>
                            ) : (
                                '🍽️ Get My Mood Picks'
                            )}
                        </button>

                        <button
                            onClick={() => { setStep('input'); setLocalMood(null); }}
                            className="w-full text-sm text-[#64748b] hover:text-white transition-colors py-2"
                        >
                            ← Try different text
                        </button>
                    </div>
                )}
            </div>
        </div>
    );
}
