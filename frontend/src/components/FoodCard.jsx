export default function FoodCard({ item, index }) {
    const score = item.scores || {};
    const delay = `${index * 0.1}s`;

    const scoreColor = (val) => {
        if (val >= 0.7) return '#10b981';
        if (val >= 0.4) return '#f59e0b';
        return '#ef4444';
    };

    return (
        <div
            className="glass-card p-5 animate-fade-in"
            style={{ animationDelay: delay }}
        >
            <div className="flex justify-between items-start mb-3">
                <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-1">
                        {item.is_veg !== null && (
                            <span className={`text-xs px-1.5 py-0.5 rounded ${item.is_veg ? 'bg-green-900/50 text-green-400' : 'bg-red-900/50 text-red-400'
                                }`}>
                                {item.is_veg ? '🟢 Veg' : '🔴 Non-veg'}
                            </span>
                        )}
                        {item.category && (
                            <span className="text-xs px-1.5 py-0.5 rounded bg-purple-900/50 text-purple-400">
                                {item.category}
                            </span>
                        )}
                    </div>
                    <h3 className="text-white font-semibold text-base truncate">{item.name}</h3>
                    {item.restaurant && (
                        <p className="text-[#64748b] text-xs mt-0.5 truncate">{item.restaurant}</p>
                    )}
                </div>
                <div className="text-right ml-3 shrink-0">
                    <p className="text-[#ff6b35] font-bold text-lg">₹{item.price}</p>
                    {item.rating > 0 && (
                        <p className="text-[#f59e0b] text-xs mt-0.5">⭐ {item.rating}</p>
                    )}
                </div>
            </div>

            {item.description && (
                <p className="text-[#94a3b8] text-xs mb-3 line-clamp-2">{item.description}</p>
            )}

            {/* Score Breakdown */}
            {score.final_score !== undefined && (
                <div className="space-y-2 pt-3 border-t border-white/5">
                    <div className="flex justify-between items-center mb-2">
                        <span className="text-xs text-[#94a3b8]">Match Score</span>
                        <span className="text-sm font-bold" style={{ color: scoreColor(score.final_score) }}>
                            {(score.final_score * 100).toFixed(0)}%
                        </span>
                    </div>
                    {[
                        { label: 'Mood', value: score.mood_score },
                        { label: 'Budget', value: score.budget_score },
                        { label: 'Health', value: score.health_score },
                        { label: 'Rating', value: score.rating_score },
                    ].map(({ label, value }) =>
                        value !== undefined ? (
                            <div key={label} className="flex items-center gap-2">
                                <span className="text-[10px] text-[#64748b] w-12">{label}</span>
                                <div className="score-bar flex-1">
                                    <div
                                        className="score-bar-fill"
                                        style={{
                                            width: `${(value * 100).toFixed(0)}%`,
                                            background: scoreColor(value),
                                        }}
                                    />
                                </div>
                                <span className="text-[10px] text-[#94a3b8] w-7 text-right">
                                    {(value * 100).toFixed(0)}
                                </span>
                            </div>
                        ) : null
                    )}
                </div>
            )}
        </div>
    );
}
