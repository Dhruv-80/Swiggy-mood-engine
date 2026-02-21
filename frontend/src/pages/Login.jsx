import { useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Login() {
    const { isAuthenticated, loading, login } = useAuth();
    const navigate = useNavigate();

    useEffect(() => {
        if (!loading && isAuthenticated) {
            navigate('/', { replace: true });
        }
    }, [loading, isAuthenticated, navigate]);

    return (
        <div className="min-h-screen flex items-center justify-center px-4">
            <div className="w-full max-w-md text-center">
                {/* Logo & branding */}
                <div className="animate-fade-in mb-8">
                    <div className="text-6xl mb-4">🧠</div>
                    <h1 className="text-4xl font-bold mb-2">
                        <span className="bg-gradient-to-r from-[#ff6b35] to-[#ff8c42] bg-clip-text text-transparent">
                            Mood Engine
                        </span>
                    </h1>
                    <p className="text-[#94a3b8] text-sm">
                        AI-powered food recommendations based on your mood
                    </p>
                </div>

                {/* Login card */}
                <div className="glass-card p-8 animate-fade-in-delay">
                    <div className="mb-6">
                        <div className="w-16 h-16 rounded-full bg-gradient-to-br from-[#ff6b35] to-[#ff8c42] flex items-center justify-center mx-auto mb-4">
                            <svg className="w-8 h-8 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                                <path strokeLinecap="round" strokeLinejoin="round" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                            </svg>
                        </div>
                        <h2 className="text-xl font-semibold text-white mb-1">Welcome</h2>
                        <p className="text-[#64748b] text-sm">
                            Sign in with your Swiggy account to get personalized food recommendations.
                        </p>
                    </div>

                    <button
                        onClick={login}
                        disabled={loading}
                        className="btn-glow w-full text-sm flex items-center justify-center gap-3 py-3"
                    >
                        {loading ? (
                            <span className="flex items-center gap-2">
                                <span className="animate-spin">🔄</span> Checking...
                            </span>
                        ) : (
                            <>
                                <span className="text-lg">🍊</span>
                                Login with Swiggy
                            </>
                        )}
                    </button>

                    <p className="text-[#475569] text-xs mt-4">
                        Uses Swiggy OAuth — your credentials are never shared with us.
                    </p>
                </div>

                {/* Features preview */}
                <div className="mt-8 grid grid-cols-3 gap-4 animate-fade-in-delay">
                    {[
                        { emoji: '🧠', label: 'Mood Analysis' },
                        { emoji: '🍽️', label: 'Smart Picks' },
                        { emoji: '📊', label: 'Insights' },
                    ].map((f) => (
                        <div key={f.label} className="glass-card p-3 text-center">
                            <div className="text-2xl mb-1">{f.emoji}</div>
                            <p className="text-[#94a3b8] text-xs">{f.label}</p>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    );
}

/**
 * Auth callback page — handles redirect from MCP proxy after Swiggy login.
 */
export function AuthCallback() {
    const { checkAuth } = useAuth();
    const navigate = useNavigate();
    const [searchParams] = useSearchParams();

    useEffect(() => {
        const success = searchParams.get('success');
        const error = searchParams.get('error');

        if (error) {
            navigate('/login?error=' + error, { replace: true });
            return;
        }

        // Re-check auth and redirect to home
        checkAuth().then(() => {
            navigate('/', { replace: true });
        });
    }, [searchParams, checkAuth, navigate]);

    return (
        <div className="min-h-screen flex items-center justify-center">
            <div className="glass-card p-8 text-center animate-fade-in">
                <div className="animate-spin text-4xl mb-4">🔄</div>
                <p className="text-white font-medium">Logging you in...</p>
                <p className="text-[#64748b] text-xs mt-1">Please wait</p>
            </div>
        </div>
    );
}
