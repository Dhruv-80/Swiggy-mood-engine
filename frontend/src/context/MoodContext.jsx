import { createContext, useContext, useState } from 'react';

const MoodContext = createContext(null);

export function MoodProvider({ children }) {
    const [moodData, setMoodData] = useState(null);
    const [recommendations, setRecommendations] = useState(null);
    const [nudges, setNudges] = useState(null);
    const [inputText, setInputText] = useState('');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    const value = {
        moodData, setMoodData,
        recommendations, setRecommendations,
        nudges, setNudges,
        inputText, setInputText,
        loading, setLoading,
        error, setError,
        reset: () => {
            setMoodData(null);
            setRecommendations(null);
            setNudges(null);
            setInputText('');
            setError(null);
        },
    };

    return (
        <MoodContext.Provider value={value}>
            {children}
        </MoodContext.Provider>
    );
}

export function useMood() {
    const context = useContext(MoodContext);
    if (!context) throw new Error('useMood must be used within MoodProvider');
    return context;
}
