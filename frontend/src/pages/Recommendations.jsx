import { useNavigate } from 'react-router-dom';
import { useMood } from '../context/MoodContext';
import FoodCard from '../components/FoodCard';
import NudgeWarning from '../components/NudgeWarning';

const moodEmojis = {
    Stress: '😰', Happy: '😊', Tired: '😴',
    Gym: '💪', Lonely: '😔', Neutral: '😐',
};

export default function Recommendations() {
    const navigate = useNavigate();
    const { moodData, recommendations, nudges } = useMood();

    if (!recommendations) {
        return (
            <div className="min-h-screen flex items-center justify-center px-4 pt-20">
                <div className="text-center animate-fade-in">
                    <span className="text-5xl mb-4 block">🍽️</span>
                    <h2 className="text-xl font-semibold text-white mb-2">No recommendations yet</h2>
                    <p className="text-[#94a3b8] text-sm mb-6">
                        Tell us how you're feeling first.
                    </p>
                    <button onClick={() => navigate('/')} className="btn-glow text-sm">
                        🎭 Go to Mood Input
                    </button>
                </div>
            </div>
        );
    }

    const items = recommendations.recommendations || [];
    const query = recommendations.search_query || '';

    return (
        <div className="min-h-screen px-4 pt-20 pb-10">
            <div className="max-w-3xl mx-auto">
                {/* Header */}
                <div className="mb-6 animate-fade-in">
                    <div className="flex items-center gap-3 mb-2">
                        {moodData && (
                            <span className="text-3xl">{moodEmojis[moodData.mood] || '🤔'}</span>
                        )}
                        <div>
                            <h1 className="text-2xl font-bold text-white">Your Mood Picks</h1>
                            {moodData && (
                                <p className="text-sm text-[#94a3b8]">
                                    Mood: <span className="text-[#ff6b35] font-medium">{moodData.mood}</span>
                                    {' · '}Searched: <span className="text-[#8b5cf6]">{query}</span>
                                    {' · '}{items.length} results
                                </p>
                            )}
                        </div>
                    </div>
                </div>

                {/* Nudge Warnings */}
                {nudges?.nudges_triggered && nudges.warnings?.length > 0 && (
                    <div className="space-y-3 mb-6">
                        {nudges.warnings.map((w, i) => (
                            <NudgeWarning key={i} warning={w} />
                        ))}
                    </div>
                )}

                {/* Food Cards */}
                {items.length > 0 ? (
                    <div className="grid gap-4 sm:grid-cols-2">
                        {items.map((item, i) => (
                            <FoodCard key={item.item_id || i} item={item} index={i} />
                        ))}
                    </div>
                ) : (
                    <div className="glass-card p-8 text-center animate-fade-in">
                        <span className="text-4xl mb-3 block">😕</span>
                        <p className="text-[#94a3b8]">
                            No items found for "{query}". Try a different mood or query.
                        </p>
                    </div>
                )}

                {/* Back */}
                <div className="text-center mt-8">
                    <button
                        onClick={() => navigate('/')}
                        className="text-sm text-[#64748b] hover:text-white transition-colors"
                    >
                        ← Analyze another mood
                    </button>
                </div>
            </div>
        </div>
    );
}
