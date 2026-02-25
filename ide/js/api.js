/**
 * FlowScript API Client
 * Handles communication with the PHP backend API.
 * Falls back to the client-side JavaScript transpiler when the PHP server
 * is unavailable (e.g. when serving static files only).
 */
const FlowScriptAPI = {
    baseUrl: '',
    _serverAvailable: null,

    async _checkServer() {
        if (this._serverAvailable !== null) return this._serverAvailable;
        try {
            const ctrl     = new AbortController();
            const timeout  = setTimeout(() => ctrl.abort(), 1500);
            const response = await fetch(`${this.baseUrl}/api/health`, { signal: ctrl.signal });
            clearTimeout(timeout);
            this._serverAvailable = response.ok;
        } catch {
            this._serverAvailable = false;
        }
        return this._serverAvailable;
    },

    async transpile(source) {
        const serverUp = await this._checkServer();
        if (serverUp) {
            try {
                const response = await fetch(`${this.baseUrl}/api/transpile`, {
                    method:  'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body:    JSON.stringify({ source }),
                });
                return response.json();
            } catch {
                this._serverAvailable = false;
            }
        }
        return this._clientSideTranspile(source);
    },

    async schema(source) {
        const serverUp = await this._checkServer();
        if (serverUp) {
            try {
                const response = await fetch(`${this.baseUrl}/api/schema`, {
                    method:  'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body:    JSON.stringify({ source }),
                });
                return response.json();
            } catch {
                this._serverAvailable = false;
            }
        }
        const result = this._clientSideTranspile(source);
        return { success: result.success, schema: result.schema, error: result.error };
    },

    async preview(source) {
        return this.transpile(source);
    },

    async health() {
        const serverUp = await this._checkServer();
        return { status: serverUp ? 'ok' : 'offline', mode: serverUp ? 'server' : 'client' };
    },

    _clientSideTranspile(source) {
        try {
            if (!window.FlowScriptTranspiler) {
                return { success: false, error: 'Client-side transpiler not loaded.' };
            }
            return window.FlowScriptTranspiler.transpile(source);
        } catch (err) {
            return { success: false, error: err.message || 'Transpiler error' };
        }
    },
};
