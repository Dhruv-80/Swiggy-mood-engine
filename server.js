const http = require('http');
const https = require('https');
const crypto = require('crypto');
const fs = require('fs');
const path = require('path');
const url = require('url');
const querystring = require('querystring');

const PORT = 3000;
const AUTH_URL = 'https://mcp.swiggy.com/auth/authorize';
const TOKEN_URL = 'https://mcp.swiggy.com/auth/token';
const CLIENT_ID = 'swiggy-mcp';
const REDIRECT_URI = `http://localhost:${PORT}/callback`;
const SCOPE = 'mcp:tools';
const FRONTEND_URL = 'http://localhost:5173';

const SESSION_FILE = path.join(__dirname, 'session.json');

let sessionState = {
    code_verifier: null,
    access_token: null,
    authenticated: false
};

// Load session if exists
if (fs.existsSync(SESSION_FILE)) {
    try {
        sessionState = JSON.parse(fs.readFileSync(SESSION_FILE, 'utf8'));
    } catch (e) {
        console.error('Failed to load session:', e);
    }
}

function saveSession() {
    fs.writeFileSync(SESSION_FILE, JSON.stringify(sessionState, null, 2));
}

function generatePKCE() {
    const verifier = crypto.randomBytes(32).toString('base64url');
    const challenge = crypto.createHash('sha256').update(verifier).digest('base64url');
    return { verifier, challenge };
}

/**
 * Decode JWT payload without verification (we trust our own proxy).
 */
function decodeJWT(token) {
    try {
        const parts = token.split('.');
        if (parts.length !== 3) return null;
        const payload = JSON.parse(Buffer.from(parts[1], 'base64url').toString('utf8'));
        return payload;
    } catch (e) {
        return null;
    }
}

const server = http.createServer((req, res) => {
    const parsedUrl = url.parse(req.url, true);
    const pathname = parsedUrl.pathname;

    // CORS Headers
    res.setHeader('Access-Control-Allow-Origin', '*');
    res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
    res.setHeader('Access-Control-Allow-Headers', 'Content-Type, Authorization');

    if (req.method === 'OPTIONS') {
        res.writeHead(204);
        res.end();
        return;
    }

    if (pathname === '/auth/start') {
        const { verifier, challenge } = generatePKCE();
        sessionState.code_verifier = verifier;
        saveSession();

        const params = querystring.stringify({
            response_type: 'code',
            client_id: CLIENT_ID,
            redirect_uri: REDIRECT_URI,
            scope: SCOPE,
            code_challenge: challenge,
            code_challenge_method: 'S256'
        });

        res.writeHead(302, { Location: `${AUTH_URL}?${params}` });
        res.end();
    } else if (pathname === '/callback') {
        const code = parsedUrl.query.code;
        if (!code) {
            res.writeHead(400);
            res.end('Missing code');
            return;
        }

        const data = querystring.stringify({
            grant_type: 'authorization_code',
            code: code,
            client_id: CLIENT_ID,
            redirect_uri: REDIRECT_URI,
            code_verifier: sessionState.code_verifier
        });

        const tokenReq = https.request(TOKEN_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
                'Content-Length': data.length
            }
        }, (tokenRes) => {
            let body = '';
            tokenRes.on('data', chunk => body += chunk);
            tokenRes.on('end', () => {
                const response = JSON.parse(body);
                if (response.access_token) {
                    sessionState.access_token = response.access_token;
                    sessionState.authenticated = true;
                    saveSession();
                    // Redirect to frontend auth callback
                    res.writeHead(302, { Location: `${FRONTEND_URL}/auth/callback?success=1` });
                    res.end();
                } else {
                    res.writeHead(302, { Location: `${FRONTEND_URL}/auth/callback?error=token_failed` });
                    res.end();
                }
            });
        });

        tokenReq.on('error', err => {
            res.writeHead(302, { Location: `${FRONTEND_URL}/auth/callback?error=${err.message}` });
            res.end();
        });

        tokenReq.write(data);
        tokenReq.end();
    } else if (pathname === '/auth/status') {
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({
            authenticated: sessionState.authenticated,
            has_token: !!sessionState.access_token
        }));
    } else if (pathname === '/auth/user') {
        // Decode JWT to extract user info
        if (!sessionState.access_token || !sessionState.authenticated) {
            res.writeHead(401, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify({ error: 'Not authenticated' }));
            return;
        }

        const payload = decodeJWT(sessionState.access_token);
        if (!payload) {
            res.writeHead(500, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify({ error: 'Failed to decode token' }));
            return;
        }

        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({
            user_id: payload.sub,
            session_id: payload.session_id,
            issued_at: payload.iat,
            expires_at: payload.exp,
        }));
    } else if (pathname === '/auth/logout') {
        sessionState.access_token = null;
        sessionState.authenticated = false;
        sessionState.code_verifier = null;
        saveSession();
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ success: true, message: 'Logged out' }));
    } else if (pathname.startsWith('/mcp/')) {
        const domain = pathname.split('/')[2]; // 'food' or 'im'
        if (req.method !== 'POST') {
            res.writeHead(405);
            res.end('Method Not Allowed');
            return;
        }

        if (!sessionState.access_token) {
            res.writeHead(401, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify({ error: 'Not authenticated' }));
            return;
        }

        let body = '';
        req.on('data', chunk => body += chunk);
        req.on('end', () => {
            const mcpUrl = `https://mcp.swiggy.com/${domain}`;
            const mcpReq = https.request(mcpUrl, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json, text/event-stream',
                    'Authorization': `Bearer ${sessionState.access_token}`
                }
            }, (mcpRes) => {
                res.writeHead(mcpRes.statusCode, { 'Content-Type': 'application/json' });
                mcpRes.pipe(res);
            });

            mcpReq.on('error', err => {
                res.writeHead(500);
                res.end(JSON.stringify({ error: err.message }));
            });

            mcpReq.write(body);
            mcpReq.end();
        });
    } else {
        // Serve static files
        let filePath = path.join(__dirname, 'public', pathname === '/' ? 'index.html' : pathname);
        fs.readFile(filePath, (err, content) => {
            if (err) {
                res.writeHead(404);
                res.end('Not Found');
            } else {
                const ext = path.extname(filePath);
                let contentType = 'text/html';
                if (ext === '.js') contentType = 'application/javascript';
                if (ext === '.css') contentType = 'text/css';
                res.writeHead(200, { 'Content-Type': contentType });
                res.end(content);
            }
        });
    }
});

server.listen(PORT, () => {
    console.log(`Swiggy MCP Proxy running at http://localhost:${PORT}`);
});
