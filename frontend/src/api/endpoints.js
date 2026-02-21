import axios from 'axios';

const client = axios.create({
    baseURL: '/api',
    timeout: 30000,
    headers: { 'Content-Type': 'application/json' },
});

// ─── Auth ────────────────────────────────────────────
export async function getAuthStatus() {
    const { data } = await client.get('/auth/status');
    return data;
}

export async function getLoginUrl() {
    const { data } = await client.get('/auth/login_url');
    return data;
}

export async function logout() {
    const { data } = await client.post('/auth/logout');
    return data;
}

// ─── Mood ────────────────────────────────────────────
export async function analyzeMood(text) {
    const { data } = await client.post('/analyze_mood', { text });
    return data;
}

// ─── Recommendations ────────────────────────────────
export async function getRecommendations({ text, budget, addressId, query }) {
    const { data } = await client.post('/recommend', {
        text,
        budget,
        address_id: addressId,
        query,
    });
    return data;
}

// ─── Nudge Check ────────────────────────────────────
export async function checkNudges({ moodData, userId, orderValue }) {
    const { data } = await client.post('/nudge_check', {
        mood_data: moodData,
        user_id: userId,
        order_value: orderValue,
    });
    return data;
}

// ─── Dashboard ──────────────────────────────────────
export async function getDashboard(userId) {
    const params = userId ? { user_id: userId } : {};
    const { data } = await client.get('/dashboard_data', { params });
    return data;
}

// ─── Addresses ──────────────────────────────────────
export async function getAddresses() {
    const { data } = await client.get('/addresses');
    return data;
}

// ─── Mood Log (store) ───────────────────────────────
export async function storeMoodLog(moodData) {
    const { data } = await client.post('/mood_log', moodData);
    return data;
}

// ─── Order (store) ──────────────────────────────────
export async function storeOrder(orderData) {
    const { data } = await client.post('/order', orderData);
    return data;
}

export default client;
