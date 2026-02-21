import { NavLink } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Navbar() {
    const { user, logout } = useAuth();

    return (
        <nav className="fixed top-0 left-0 right-0 z-50 glass-card !rounded-none border-b border-white/5">
            <div className="max-w-5xl mx-auto flex items-center justify-between px-4 py-3">
                {/* Logo */}
                <NavLink to="/" className="flex items-center gap-2 text-lg font-bold">
                    <span>🧠</span>
                    <span className="bg-gradient-to-r from-[#ff6b35] to-[#ff8c42] bg-clip-text text-transparent">
                        Mood Engine
                    </span>
                </NavLink>

                {/* Nav links */}
                <div className="flex items-center gap-4">
                    <NavLink
                        to="/"
                        className={({ isActive }) =>
                            `text-xs px-3 py-1.5 rounded-lg transition-all ${isActive
                                ? 'bg-[#ff6b35]/20 text-[#ff8c42]'
                                : 'text-[#94a3b8] hover:text-white'
                            }`
                        }
                    >
                        🧠 Mood
                    </NavLink>
                    <NavLink
                        to="/recommendations"
                        className={({ isActive }) =>
                            `text-xs px-3 py-1.5 rounded-lg transition-all ${isActive
                                ? 'bg-[#ff6b35]/20 text-[#ff8c42]'
                                : 'text-[#94a3b8] hover:text-white'
                            }`
                        }
                    >
                        🍽️ Picks
                    </NavLink>
                    <NavLink
                        to="/dashboard"
                        className={({ isActive }) =>
                            `text-xs px-3 py-1.5 rounded-lg transition-all ${isActive
                                ? 'bg-[#ff6b35]/20 text-[#ff8c42]'
                                : 'text-[#94a3b8] hover:text-white'
                            }`
                        }
                    >
                        📊 Dashboard
                    </NavLink>

                    {/* User info & logout */}
                    <div className="flex items-center gap-2 ml-2 pl-3 border-l border-white/10">
                        <div className="w-7 h-7 rounded-full bg-gradient-to-br from-[#8b5cf6] to-[#6366f1] flex items-center justify-center text-white text-xs font-bold">
                            {user?.name?.charAt(0)?.toUpperCase() || '?'}
                        </div>
                        <span className="text-xs text-[#94a3b8] hidden sm:inline max-w-[100px] truncate">
                            {user?.name || 'User'}
                        </span>
                        <button
                            onClick={logout}
                            className="text-xs text-[#64748b] hover:text-[#ef4444] transition-colors ml-1"
                            title="Logout"
                        >
                            ↗
                        </button>
                    </div>
                </div>
            </div>
        </nav>
    );
}
