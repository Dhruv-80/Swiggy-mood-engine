const icons = {
    binge_risk: '⚠️',
    spend_limit: '💰',
    late_night: '🌙',
};

export default function NudgeWarning({ warning }) {
    const isHigh = warning.severity === 'high';

    return (
        <div className={`nudge-warning ${isHigh ? 'severe' : ''} animate-fade-in`}>
            <div className="flex items-start gap-3">
                <span className="text-xl mt-0.5">{icons[warning.type] || '⚠️'}</span>
                <div className="flex-1 min-w-0">
                    <p className={`text-sm font-medium ${isHigh ? 'text-red-400' : 'text-yellow-400'}`}>
                        {warning.reason}
                    </p>
                    <p className="text-xs text-[#94a3b8] mt-1">
                        💡 {warning.suggestion}
                    </p>
                </div>
                <span className={`text-[10px] px-2 py-0.5 rounded-full font-medium shrink-0 ${isHigh
                        ? 'bg-red-900/50 text-red-400'
                        : 'bg-yellow-900/50 text-yellow-400'
                    }`}>
                    {warning.severity}
                </span>
            </div>
        </div>
    );
}
