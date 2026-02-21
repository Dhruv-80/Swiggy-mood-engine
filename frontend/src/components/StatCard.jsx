export default function StatCard({ icon, label, value, sub, color = '#ff6b35' }) {
    return (
        <div className="glass-card p-5 animate-fade-in">
            <div className="flex items-center gap-3 mb-3">
                <span className="text-2xl">{icon}</span>
                <span className="text-sm text-[#94a3b8] font-medium">{label}</span>
            </div>
            <p className="text-3xl font-bold" style={{ color }}>{value}</p>
            {sub && <p className="text-xs text-[#64748b] mt-1">{sub}</p>}
        </div>
    );
}
