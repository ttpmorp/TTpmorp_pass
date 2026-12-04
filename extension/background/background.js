/**
 * ArcVault - Service Worker de Fundo
 * Gerencia comunicação com API, autenticação e mensagens dos content scripts
 */

/**
 * Configuração
 *
 * O endereco da API e resolvido pelo popup (descoberta automatica) e
 * memorizado em chrome.storage.local. O service worker usa o valor salvo
 * e cai nos candidatos padrao enquanto o popup nao roda.
 */
const DEFAULT_API_URL = 'http://localhost:5011/api';
const SERVER_CANDIDATES = [
    'http://localhost:5011',
    'http://127.0.0.1:5011',
    'http://200.20.100.111:5011',
    'http://200.20.100.25:5011'
];

let resolvedApiUrl = DEFAULT_API_URL;

/** Recupera (ou deduce) o endereco da API. */
async function getApiBaseUrl() {
    const stored = await chrome.storage.local.get(['serverUrl']);

    if (stored.serverUrl) {
        resolvedApiUrl = String(stored.serverUrl).replace(/\/+$/, '') + '/api';
        return resolvedApiUrl;
    }

    // Sem configuracao: sonda os candidatos uma vez e memoriza o primeiro valido
    for (const candidate of SERVER_CANDIDATES) {
        try {
            const response = await fetch(`${candidate}/api/health`, { method: 'GET' });
            if (response.ok) {
                resolvedApiUrl = candidate + '/api';
                await chrome.storage.local.set({ serverUrl: candidate });
                return resolvedApiUrl;
            }
        } catch (error) {
            // tenta o proximo candidato
        }
    }

    return resolvedApiUrl;
}

// Inicializar extensão
chrome.runtime.onInstalled.addListener((details) => {
    console.log('ArcVault instalado:', details.reason);
    
    // Definir configurações padrão
    chrome.storage.local.set({
        autoFill: true,
        autoFillDelay: 1000
    });
});

// Lidar com mensagens dos content scripts e popup
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    (async () => {
        try {
            switch (request.action) {
                case 'getPasswordsForDomain':
                    const passwords = await getPasswordsForDomain(request.domain);
                    sendResponse({ success: true, passwords });
                    break;
                    
                case 'getDecryptedPassword':
                    const password = await getDecryptedPassword(request.passwordId);
                    sendResponse({ success: true, password });
                    break;
                    
                case 'logAccess':
                    await logPasswordAccess(request.passwordId);
                    sendResponse({ success: true });
                    break;
                    
                case 'checkAuth':
                    const isAuth = await checkAuthentication();
                    sendResponse({ isAuthenticated: isAuth });
                    break;
                    
                case 'getApiUrl':
                    const apiUrl = await getApiUrl();
                    sendResponse({ apiUrl });
                    break;
                    
                default:
                    sendResponse({ error: 'Ação desconhecida' });
            }
        } catch (error) {
            console.error('Erro no script de background:', error);
            sendResponse({ error: error.message });
        }
    })();
    
    return true; // Manter canal de mensagem aberto para async
});

// Helper de requisição API
async function apiRequest(endpoint, options = {}) {
    const { authToken } = await chrome.storage.local.get(['authToken']);
    const apiUrl = await getApiBaseUrl();

    const url = `${apiUrl}${endpoint}`;
    
    const config = {
        headers: {
            'Content-Type': 'application/json',
            ...options.headers
        },
        ...options
    };
    
    if (authToken) {
        config.headers['Authorization'] = `Bearer ${authToken}`;
    }
    
    if (config.body && typeof config.body === 'object') {
        config.body = JSON.stringify(config.body);
    }
    
    const response = await fetch(url, config);
    const data = await response.json();
    
    if (!response.ok) {
        throw new Error(data.error || 'Falha na requisição');
    }
    
    return data;
}

// Obter senhas para um domínio específico
async function getPasswordsForDomain(domain) {
    try {
        const data = await apiRequest(`/passwords/?domain=${encodeURIComponent(domain)}`);
        return data.passwords || [];
    } catch (error) {
        console.error('Falha ao obter senhas:', error);
        return [];
    }
}

// Obter senha descriptografada
async function getDecryptedPassword(passwordId) {
    try {
        const data = await apiRequest(`/passwords/${passwordId}`);
        return data.password;
    } catch (error) {
        console.error('Falha ao obter senha:', error);
        throw error;
    }
}

// Registrar acesso à senha
async function logPasswordAccess(passwordId) {
    try {
        await apiRequest('/audit/logs', {
            method: 'POST',
            body: {
                password_id: passwordId,
                action: 'AUTOFILL'
            }
        });
    } catch (error) {
        console.error('Falha ao registrar acesso:', error);
    }
}

// Verificar se usuário está autenticado
async function checkAuthentication() {
    const { authToken } = await chrome.storage.local.get(['authToken']);
    
    if (!authToken) {
        return false;
    }
    
    try {
        await apiRequest('/auth/verify');
        return true;
    } catch (error) {
        // Token é inválido, limpar
        await chrome.storage.local.remove(['authToken', 'user']);
        return false;
    }
}

// Obter URL da API
async function getApiUrl() {
    return await getApiBaseUrl();
}

// Lidar com atualizações de abas para detectar páginas de login
chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
    if (changeInfo.status === 'complete' && tab.url) {
        // Verificar se esta é uma página de login
        checkForLoginPage(tabId, tab.url);
    }
});

// Verificar se a página atual é uma página de login
async function checkForLoginPage(tabId, url) {
    // Pular URLs não-http
    if (!url.startsWith('http')) return;
    
    try {
        // Verificar se usuário está autenticado
        const isAuth = await checkAuthentication();
        if (!isAuth) return;
        
        // Executar script para detectar formulários de login
        chrome.scripting.executeScript({
            target: { tabId },
            func: detectLoginForm
        }, (results) => {
            if (results && results[0] && results[0].result) {
                // Formulário de login detectado, notificar content script
                chrome.tabs.sendMessage(tabId, { 
                    action: 'loginFormDetected',
                    domain: extractDomain(url)
                }).catch(() => {
                    // Content script ainda não carregado, ignorar
                });
            }
        });
    } catch (error) {
        console.error('Erro ao verificar página de login:', error);
    }
}

// Função para detectar formulários de login (executa no contexto da página)
function detectLoginForm() {
    const passwordInputs = document.querySelectorAll('input[type="password"]');
    
    if (passwordInputs.length > 0) {
        // Verificar se também há um campo de usuário/email
        const textInputs = document.querySelectorAll('input[type="text"], input[type="email"]');
        const hasUsernameField = Array.from(textInputs).some(input => {
            const name = (input.name || input.id || '').toLowerCase();
            return name.includes('user') || name.includes('email') || name.includes('login');
        });
        
        return hasUsernameField || passwordInputs.length === 1;
    }
    
    return false;
}

// Extrair domínio da URL
function extractDomain(url) {
    try {
        const urlObj = new URL(url);
        return urlObj.hostname;
    } catch {
        return '';
    }
}

// Lidar com atalhos de teclado
chrome.commands.onCommand.addListener((command) => {
    if (command === 'open-popup') {
        chrome.action.openPopup();
    }
});

// Menu de contexto para acesso rápido
chrome.runtime.onInstalled.addListener(() => {
    // Remove menus anteriores: evita duplicação ao recarregar a extensão
    chrome.contextMenus.removeAll(() => {
        chrome.contextMenus.create({
            id: 'arcvault-generate',
            title: 'ArcVault — Gerar Senha',
            contexts: ['editable']
        });

        chrome.contextMenus.create({
            id: 'arcvault-fill',
            title: 'ArcVault — Preencher Senha',
            contexts: ['editable']
        });
    });
});

chrome.contextMenus.onClicked.addListener((info, tab) => {
    if (info.menuItemId === 'arcvault-generate') {
        // Abrir popup com aba do gerador
        chrome.storage.local.set({ openTab: 'generator' });
        chrome.action.openPopup();
    } else if (info.menuItemId === 'arcvault-fill') {
        // Acionar autofill
        chrome.tabs.sendMessage(tab.id, { action: 'triggerAutofill' });
    }
});

// Validação periódica do token
setInterval(async () => {
    const isAuth = await checkAuthentication();
    if (!isAuth) {
        console.log('Validação de token: Usuário não autenticado');
    }
}, 5 * 60 * 1000); // Verificar a cada 5 minutos
