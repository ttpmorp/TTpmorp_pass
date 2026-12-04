// ===========================================================
// ArcVault - JavaScript do Popup
// Gerenciador de credenciais corporativo por setores
// ===========================================================

// Endereco padrao e candidatos sondados na inicializacao.
// O primeiro que responder /api/health e usado e memorizado.
const DEFAULT_SERVER_URL = 'http://localhost:5011';
const SERVER_CANDIDATES = [
    'http://localhost:5011',
    'http://127.0.0.1:5011',
    'http://200.20.100.111:5011',
    'http://200.20.100.25:5011'
];

let API_BASE_URL = DEFAULT_SERVER_URL + '/api';

let currentUser = null;
let authToken = null;
let passwords = [];
let currentPasswordId = null;
let loginInProgress = false;
let serverUrl = DEFAULT_SERVER_URL;

const loginView = document.getElementById('loginView');
const mainView = document.getElementById('mainView');
const loadingOverlay = document.getElementById('loadingOverlay');
const statusChip = document.getElementById('statusChip');
const statusLabel = document.getElementById('statusLabel');
const statusServer = document.getElementById('statusServer');
const statusUser = document.getElementById('statusUser');

const profileAvatar = document.getElementById('profileAvatar');
const profileName = document.getElementById('profileName');
const profileRole = document.getElementById('profileRole');
const profileEmail = document.getElementById('profileEmail');
const profileUsername = document.getElementById('profileUsername');
const profileSector = document.getElementById('profileSector');
const profileCompany = document.getElementById('profileCompany');
const profileLastLogin = document.getElementById('profileLastLogin');

const ROLE_LABELS = {
    viewer: 'Visualizador',
    admin: 'Gestor',
    superadmin: 'Super Admin',
    mestre: 'Mestre'
};

// ===========================================================
// Inicialização
// ===========================================================
async function init() {
    setupEventListeners();
    await resolveServerUrl();
    checkServerHealth();

    const result = await chrome.storage.local.get(['authToken', 'user', 'openTab']);

    if (result.authToken && result.user) {
        authToken = result.authToken;
        currentUser = result.user;
        showMainView();
        loadPasswords();
    } else {
        showLoginView();
    }

    // Aba solicitada pelo menu de contexto do navegador
    if (result.openTab) {
        await chrome.storage.local.remove(['openTab']);
        const target = document.getElementById(result.openTab + 'Tab');
        if (target && mainView && mainView.style.display !== 'none') {
            switchTab(result.openTab);
        }
    }
}

// ===========================================================
// Resolução do endereço do servidor
// ===========================================================
function normalizeServerUrl(url) {
    let u = (url || '').trim();
    if (!u) return DEFAULT_SERVER_URL;
    if (!/^https?:\/\//i.test(u)) u = 'http://' + u;
    return u.replace(/\/+$/, '');
}

async function probeServer(url, timeoutMs = 2500) {
    // Verifica se a API responde em /api/health
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    try {
        const response = await fetch(`${url}/api/health`, {
            method: 'GET',
            signal: controller.signal
        });
        return response.ok;
    } catch (error) {
        return false;
    } finally {
        clearTimeout(timer);
    }
}

/**
 * Descobre o endereco da API ArcVault.
 * Prioridade: URL configurada pelo usuario > candidatos automaticos > padrao.
 */
async function resolveServerUrl() {
    const stored = await chrome.storage.local.get(['serverUrl']);

    if (stored.serverUrl) {
        const custom = normalizeServerUrl(stored.serverUrl);
        if (await probeServer(custom)) {
            serverUrl = custom;
            API_BASE_URL = custom + '/api';
            applyServerUrl();
            return;
        }
    }

    for (const candidate of SERVER_CANDIDATES) {
        if (await probeServer(candidate)) {
            serverUrl = candidate;
            API_BASE_URL = candidate + '/api';
            await chrome.storage.local.set({ serverUrl: candidate });
            applyServerUrl();
            return;
        }
    }

    // Nenhum endereco respondeu: mantem o configurado (ou o padrao) para exibir o erro
    serverUrl = normalizeServerUrl(stored.serverUrl || DEFAULT_SERVER_URL);
    API_BASE_URL = serverUrl + '/api';
    applyServerUrl();
}

/** Salva um endereco digitado pelo usuario e valida a conexao. */
async function saveServerUrl(rawUrl) {
    const candidate = normalizeServerUrl(rawUrl);
    setStatus('busy', 'TESTANDO');

    const ok = await probeServer(candidate, 4000);
    if (!ok) {
        setStatus('offline', 'SEM RESPOSTA');
        return { ok: false, url: candidate };
    }

    serverUrl = candidate;
    API_BASE_URL = candidate + '/api';
    await chrome.storage.local.set({ serverUrl: candidate });
    applyServerUrl();
    setStatus('online', 'PROTEGIDO');
    return { ok: true, url: candidate };
}

/** Reflete o endereco atual na interface. */
function applyServerUrl() {
    if (statusServer) {
        statusServer.textContent = serverUrl.replace(/^https?:\/\//, '');
    }
    const input = document.getElementById('serverUrlInput');
    if (input && document.activeElement !== input) {
        input.value = serverUrl;
    }
}

// ===========================================================
// Status de conexão
// ===========================================================
function setStatus(state, label) {
    if (!statusChip || !statusLabel) return;
    statusChip.dataset.state = state;
    statusLabel.textContent = label;
}

async function checkServerHealth() {
    setStatus('busy', 'CONECTANDO');
    try {
        const response = await fetch(`${API_BASE_URL}/health`, { method: 'GET' });
        if (response.ok) {
            setStatus('online', 'PROTEGIDO');
        } else {
            setStatus('offline', 'OFFLINE');
        }
    } catch (error) {
        setStatus('offline', 'OFFLINE');
    }
}

// ===========================================================
// Listeners de Eventos
// ===========================================================
function setupEventListeners() {
    // --- Login
    const loginBtn = document.getElementById('loginBtn');
    const loginPassword = document.getElementById('loginPassword');
    const loginUsername = document.getElementById('loginUsername');
    const loginForm = document.getElementById('loginForm');

    if (loginBtn) {
        loginBtn.addEventListener('click', handleLogin);
    }

    if (loginForm) {
        loginForm.addEventListener('submit', (e) => {
            e.preventDefault();
            handleLogin();
        });
    }

    if (loginPassword) {
        loginPassword.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') handleLogin();
        });
    }

    const toggleLoginPassword = document.getElementById('toggleLoginPassword');
    if (toggleLoginPassword) {
        toggleLoginPassword.addEventListener('click', () => {
            togglePasswordVisibility('loginPassword', 'toggleLoginPassword');
        });
    }

    // --- Logout
    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', handleLogout);
    }

    // --- Trocar Senha
    const changePasswordBtn = document.getElementById('changePasswordBtn');
    if (changePasswordBtn) {
        changePasswordBtn.addEventListener('click', openChangePasswordModal);
    }

    const closeChangePasswordModal = document.getElementById('closeChangePasswordModal');
    if (closeChangePasswordModal) {
        closeChangePasswordModal.addEventListener('click', closeChangePasswordModalHandler);
    }

    const cancelChangePassword = document.getElementById('cancelChangePassword');
    if (cancelChangePassword) {
        cancelChangePassword.addEventListener('click', closeChangePasswordModalHandler);
    }

    const submitChangePassword = document.getElementById('submitChangePassword');
    if (submitChangePassword) {
        submitChangePassword.addEventListener('click', handleChangePassword);
    }

    const toggleCurrentPassword = document.getElementById('toggleCurrentPassword');
    if (toggleCurrentPassword) {
        toggleCurrentPassword.addEventListener('click', () => {
            togglePasswordVisibility('currentPassword', 'toggleCurrentPassword');
        });
    }

    const toggleNewPassword = document.getElementById('toggleNewPassword');
    if (toggleNewPassword) {
        toggleNewPassword.addEventListener('click', () => {
            togglePasswordVisibility('newPassword', 'toggleNewPassword');
        });
    }

    const toggleConfirmPassword = document.getElementById('toggleConfirmPassword');
    if (toggleConfirmPassword) {
        toggleConfirmPassword.addEventListener('click', () => {
            togglePasswordVisibility('confirmNewPassword', 'toggleConfirmPassword');
        });
    }

    // --- Abas de Navegação
    document.querySelectorAll('.nav-tab').forEach(tab => {
        tab.addEventListener('click', () => switchTab(tab.dataset.tab));
    });

    // --- Adicionar Senha
    const addPasswordForm = document.getElementById('addPasswordForm');
    if (addPasswordForm) {
        addPasswordForm.addEventListener('submit', handleAddPassword);
    }

    const togglePassword = document.getElementById('togglePassword');
    if (togglePassword) {
        togglePassword.addEventListener('click', () => {
            togglePasswordVisibility('sitePassword', 'togglePassword');
        });
    }

    // --- Gerador acessível a partir da aba "Nova"
    const openGeneratorBtn = document.getElementById('openGeneratorBtn');
    if (openGeneratorBtn) {
        openGeneratorBtn.addEventListener('click', () => {
            switchTab('generator');
            generatePassword();
        });
    }

    const useGeneratedBtn = document.getElementById('useGeneratedBtn');
    if (useGeneratedBtn) {
        useGeneratedBtn.addEventListener('click', () => {
            const generatedPassword = document.getElementById('generatedPassword');
            const sitePassword = document.getElementById('sitePassword');
            if (!generatedPassword || !sitePassword) return;
            if (!generatedPassword.value) {
                generatePassword();
            }
            sitePassword.value = generatedPassword.value;
            sitePassword.type = 'text';
            switchTab('add');
        });
    }

    // --- Gerador de Senha
    const generateBtn = document.getElementById('generateBtn');
    if (generateBtn) {
        generateBtn.addEventListener('click', generatePassword);
    }

    const copyGenerated = document.getElementById('copyGenerated');
    if (copyGenerated) {
        copyGenerated.addEventListener('click', () => {
            const generatedPassword = document.getElementById('generatedPassword');
            if (generatedPassword && generatedPassword.value) {
                copyToClipboard(generatedPassword.value);
            }
        });
    }

    const passwordLength = document.getElementById('passwordLength');
    if (passwordLength) {
        passwordLength.addEventListener('input', (e) => {
            const lengthValue = document.getElementById('lengthValue');
            if (lengthValue) {
                lengthValue.textContent = e.target.value;
            }
        });
    }

    // --- Pesquisa
    const searchPasswords = document.getElementById('searchPasswords');
    if (searchPasswords) {
        searchPasswords.addEventListener('input', (e) => {
            filterPasswords(e.target.value);
        });
    }

    // --- Atualizar
    const refreshBtn = document.getElementById('refreshBtn');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', loadPasswords);
    }

    // --- Modal de detalhes
    const closeModal = document.getElementById('closeModal');
    if (closeModal) {
        closeModal.addEventListener('click', closeModalFn);
    }

    const toggleModalPassword = document.getElementById('toggleModalPassword');
    if (toggleModalPassword) {
        toggleModalPassword.addEventListener('click', () => {
            togglePasswordVisibility('modalPassword', 'toggleModalPassword');
        });
    }

    const fillPasswordBtn = document.getElementById('fillPasswordBtn');
    if (fillPasswordBtn) {
        fillPasswordBtn.addEventListener('click', fillPasswordOnPage);
    }

    const deletePasswordBtn = document.getElementById('deletePasswordBtn');
    if (deletePasswordBtn) {
        deletePasswordBtn.addEventListener('click', deletePassword);
    }

    // --- Editar senha
    const editPasswordBtn = document.getElementById('editPasswordBtn');
    if (editPasswordBtn) {
        editPasswordBtn.addEventListener('click', openEditPasswordModal);
    }

    const closeEditPasswordModal = document.getElementById('closeEditPasswordModal');
    if (closeEditPasswordModal) {
        closeEditPasswordModal.addEventListener('click', closeEditPasswordModalHandler);
    }

    const cancelEditPassword = document.getElementById('cancelEditPassword');
    if (cancelEditPassword) {
        cancelEditPassword.addEventListener('click', closeEditPasswordModalHandler);
    }

    const submitEditPassword = document.getElementById('submitEditPassword');
    if (submitEditPassword) {
        submitEditPassword.addEventListener('click', handleEditPassword);
    }

    // Evita recarregar o popup ao pressionar Enter dentro do formulario de edicao
    const editPasswordForm = document.getElementById('editPasswordForm');
    if (editPasswordForm) {
        editPasswordForm.addEventListener('submit', (e) => {
            e.preventDefault();
            handleEditPassword();
        });
    }

    const toggleEditPassword = document.getElementById('toggleEditPassword');
    if (toggleEditPassword) {
        toggleEditPassword.addEventListener('click', () => {
            togglePasswordVisibility('editPassword', 'toggleEditPassword');
        });
    }

    // --- Botões de copiar no modal
    document.querySelectorAll('.copy-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const field = btn.dataset.field;
            if (field === 'username') {
                const modalUsername = document.getElementById('modalUsername');
                if (modalUsername) {
                    copyToClipboard(modalUsername.textContent);
                }
            } else if (field === 'password') {
                const modalPassword = document.getElementById('modalPassword');
                if (modalPassword) {
                    copyToClipboard(modalPassword.value);
                }
            }
        });
    });

    // --- Fechar modais com ESC
    document.addEventListener('keydown', (e) => {
        if (e.key !== 'Escape') return;
        const editModal = document.getElementById('editPasswordModal');
        const changeModal = document.getElementById('changePasswordModal');
        const detailModal = document.getElementById('passwordModal');
        if (editModal && editModal.style.display === 'flex') {
            closeEditPasswordModalHandler();
        } else if (changeModal && changeModal.style.display === 'flex') {
            closeChangePasswordModalHandler();
        } else if (detailModal && detailModal.style.display === 'flex') {
            closeModalFn();
        }
    });

    // --- Configuracao do servidor
    const saveServerBtn = document.getElementById('saveServerBtn');
    if (saveServerBtn) {
        saveServerBtn.addEventListener('click', async () => {
            const input = document.getElementById('serverUrlInput');
            const hint = document.getElementById('serverHint');
            if (!input) return;

            const result = await saveServerUrl(input.value);
            if (!hint) return;

            if (result.ok) {
                hint.textContent = `Conectado em ${result.url}`;
                hint.className = 'server-hint ok';
            } else {
                hint.textContent = `Sem resposta em ${result.url}. Confira o endereco e se a API esta no ar.`;
                hint.className = 'server-hint error';
            }
        });
    }

    const serverUrlInput = document.getElementById('serverUrlInput');
    if (serverUrlInput) {
        serverUrlInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                e.preventDefault();
                document.getElementById('saveServerBtn')?.click();
            }
        });
    }

    setupAdminEventListeners();
}

// ===========================================================
// Gerenciamento de Views
// ===========================================================
function showLoginView() {
    if (loginView) loginView.style.display = 'flex';
    if (mainView) mainView.style.display = 'none';
}

function showMainView() {
    if (loginView) loginView.style.display = 'none';
    if (mainView) mainView.style.display = 'flex';

    updateProfileInfo();
}

function switchTab(tabName) {
    document.querySelectorAll('.nav-tab').forEach(tab => {
        tab.classList.toggle('active', tab.dataset.tab === tabName);
    });

    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });

    const tabContent = document.getElementById(tabName + 'Tab');
    if (tabContent) {
        tabContent.classList.add('active');
    }

    const addPasswordError = document.getElementById('addPasswordError');
    const addPasswordSuccess = document.getElementById('addPasswordSuccess');

    if (addPasswordError) addPasswordError.textContent = '';
    if (addPasswordSuccess) addPasswordSuccess.textContent = '';
}

function updateProfileInfo() {
    if (!currentUser) return;

    if (profileAvatar) {
        const initial = currentUser.username.charAt(0).toUpperCase();
        profileAvatar.textContent = initial;
    }

    if (profileName) {
        profileName.textContent = currentUser.username;
    }

    if (profileRole) {
        profileRole.textContent = ROLE_LABELS[currentUser.role] || currentUser.role;
    }

    if (profileEmail) {
        profileEmail.textContent = currentUser.email || 'N/A';
    }

    if (profileUsername) {
        profileUsername.textContent = currentUser.username;
    }

    if (profileSector) {
        let sectorText = currentUser.sector_name || 'N/A';
        if (currentUser.extra_sectors && currentUser.extra_sectors.length > 0) {
            const extraNames = currentUser.extra_sectors.map(s => s.name).join(', ');
            sectorText += ` (+${extraNames})`;
        }
        profileSector.textContent = sectorText;
    }

    if (profileCompany) {
        profileCompany.textContent = extractCompanyFromEmail(currentUser.email);
    }

    if (profileLastLogin) {
        if (currentUser.last_login) {
            profileLastLogin.textContent = formatDate(new Date(currentUser.last_login));
        } else {
            profileLastLogin.textContent = 'Primeiro acesso';
        }
    }

    if (statusUser) {
        statusUser.textContent = currentUser.username;
    }

    if (currentUser.must_change_password) {
        const profileSection = document.querySelector('.profile-section');
        if (profileSection) {
            let alertDiv = document.getElementById('mustChangePasswordAlert');
            if (!alertDiv) {
                alertDiv = document.createElement('div');
                alertDiv.id = 'mustChangePasswordAlert';
                alertDiv.className = 'alert-warning';
                alertDiv.innerHTML = `
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path>
                        <line x1="12" y1="9" x2="12" y2="13"></line>
                        <line x1="12" y1="17" x2="12.01" y2="17"></line>
                    </svg>
                    <div>
                        <strong>Ação necessária</strong>
                        <p>Você precisa trocar sua senha. Clique em "Trocar Senha" abaixo.</p>
                    </div>
                `;
                const changePasswordBtn = document.getElementById('changePasswordBtn');
                if (changePasswordBtn) {
                    profileSection.insertBefore(alertDiv, changePasswordBtn);
                }
            }
        }
    }

    applyRoleBasedUI();
}

function applyRoleBasedUI() {
    const isViewer = currentUser.role === 'viewer';
    const isSuperadmin = currentUser.role === 'superadmin' || currentUser.role === 'mestre';

    const addTab = document.querySelector('.nav-tab[data-tab="add"]');
    if (addTab) {
        addTab.style.display = isViewer ? 'none' : '';
    }

    const adminTab = document.getElementById('adminTabBtn');
    if (adminTab) {
        adminTab.style.display = isSuperadmin ? '' : 'none';
    }

    const editPasswordBtn = document.getElementById('editPasswordBtn');
    if (editPasswordBtn) {
        editPasswordBtn.style.display = isViewer ? 'none' : '';
    }

    const deletePasswordBtn = document.getElementById('deletePasswordBtn');
    if (deletePasswordBtn) {
        deletePasswordBtn.style.display = isViewer ? 'none' : '';
    }

    document.querySelectorAll('.role-mestre-only').forEach(el => {
        el.style.display = currentUser.role === 'mestre' ? '' : 'none';
    });
}

function extractCompanyFromEmail(email) {
    if (!email) return 'N/A';

    try {
        const domain = email.split('@')[1];
        if (!domain) return 'N/A';

        const parts = domain.split('.');
        if (parts.length > 0) {
            return parts[0].toUpperCase();
        }

        return domain.toUpperCase();
    } catch (error) {
        return 'N/A';
    }
}

function formatDate(date) {
    const now = new Date();
    const diff = now - date;

    if (diff < 60000) {
        return 'Agora mesmo';
    }

    if (diff < 3600000) {
        const minutes = Math.floor(diff / 60000);
        return `${minutes} min atrás`;
    }

    if (diff < 86400000) {
        const hours = Math.floor(diff / 3600000);
        return `${hours}h atrás`;
    }

    const day = date.getDate().toString().padStart(2, '0');
    const month = (date.getMonth() + 1).toString().padStart(2, '0');
    const year = date.getFullYear();
    const hours = date.getHours().toString().padStart(2, '0');
    const minutes = date.getMinutes().toString().padStart(2, '0');

    return `${day}/${month}/${year} ${hours}:${minutes}`;
}

// ===========================================================
// Funções da API
// ===========================================================
async function apiRequest(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;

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

    try {
        const response = await fetch(url, config);

        let data;
        const contentType = response.headers.get('content-type');
        if (contentType && contentType.includes('application/json')) {
            data = await response.json();
        } else {
            data = await response.text();
        }

        if (!response.ok) {
            const errorMsg = data.error || data.message || `HTTP ${response.status}: ${response.statusText}`;
            throw new Error(errorMsg);
        }

        return data;
    } catch (error) {
        // Falha de rede (servidor fora do ar, IP errado, CORS bloqueado)
        if (error instanceof TypeError) {
            setStatus('offline', 'OFFLINE');
            const hint = document.getElementById('serverHint');
            if (hint) {
                hint.textContent = `Sem conexao com ${serverUrl}. Ajuste o endereco do servidor.`;
                hint.className = 'server-hint error';
            }
            throw new Error(`Nao foi possivel conectar em ${serverUrl}. Verifique se a API esta no ar e se o endereco esta correto.`);
        }
        console.error('Erro na API:', error);
        throw error;
    }
}

// ===========================================================
// Autenticação
// ===========================================================
async function handleLogin() {
    const loginUsername = document.getElementById('loginUsername');
    const loginPassword = document.getElementById('loginPassword');
    const loginError = document.getElementById('loginError');

    if (!loginUsername || !loginPassword) {
        console.error('Elementos de login não encontrados');
        return;
    }

    const username = loginUsername.value.trim();
    const password = loginPassword.value;

    if (!username || !password) {
        if (loginError) {
            loginError.textContent = 'Informe usuário e senha para entrar no cofre';
        }
        return;
    }

    // Evita requisicoes duplicadas (Enter no campo + clique no botao)
    if (loginInProgress) return;
    loginInProgress = true;

    showLoading(true);

    try {
        const data = await apiRequest('/auth/login', {
            method: 'POST',
            body: { username, password }
        });

        if (!data.token || !data.user) {
            throw new Error('Resposta do servidor inválida');
        }

        authToken = data.token;
        currentUser = data.user;

        await chrome.storage.local.set({
            authToken,
            user: currentUser
        });

        if (loginError) loginError.textContent = '';

        loginUsername.value = '';
        loginPassword.value = '';

        showMainView();
        loadPasswords();
    } catch (error) {
        console.error('Erro no login:', error);
        if (loginError) {
            loginError.textContent = error.message || 'Falha no login. Verifique usuário e senha.';
            loginError.style.display = 'block';

            setTimeout(() => {
                loginError.textContent = '';
            }, 5000);
        }
    } finally {
        showLoading(false);
        loginInProgress = false;
    }
}

async function handleLogout() {
    showLoading(true);

    try {
        if (authToken) {
            await apiRequest('/auth/logout', { method: 'POST' });
        }
    } catch (error) {
        console.error('Erro no logout:', error);
    }

    await chrome.storage.local.remove(['authToken', 'user']);

    authToken = null;
    currentUser = null;
    passwords = [];

    showLoginView();
    showLoading(false);
}

// ===========================================================
// Gerenciamento de Senhas
// ===========================================================
async function loadPasswords() {
    showLoading(true);

    try {
        const data = await apiRequest('/passwords/');
        passwords = data.passwords || [];
        renderPasswords();
        setStatus('online', 'PROTEGIDO');
    } catch (error) {
        console.error('Falha ao carregar senhas:', error);
        if (error.message.includes('token') || error.message.includes('unauthorized') || error.message.includes('401')) {
            handleLogout();
        } else {
            setStatus('offline', 'OFFLINE');
        }
    } finally {
        showLoading(false);
    }
}

function renderPasswords(filterText = '') {
    const container = document.getElementById('passwordsList');
    if (!container) return;

    const search = filterText.trim().toLowerCase();
    const filtered = passwords.filter(p => {
        return (p.site_name && p.site_name.toLowerCase().includes(search)) ||
               (p.site_url && p.site_url.toLowerCase().includes(search)) ||
               (p.username_credential && p.username_credential.toLowerCase().includes(search));
    });

    if (filtered.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round">
                    <rect x="3" y="10" width="18" height="11" rx="2"></rect>
                    <path d="M7 10V6a5 5 0 0 1 10 0v4"></path>
                </svg>
                <span>${search ? 'Nenhuma credencial corresponde à busca' : 'Nenhuma credencial salva ainda'}</span>
            </div>`;
        return;
    }

    container.innerHTML = filtered.map(p => `
        <div class="password-item" data-id="${p.id}" tabindex="0" role="button" title="Abrir detalhes">
            <div class="password-icon">${p.site_name ? escapeHtml(p.site_name.charAt(0).toUpperCase()) : '?'}</div>
            <div class="password-details">
                <h4>${escapeHtml(p.site_name || 'Sem nome')}</h4>
                <p>${escapeHtml(p.username_credential || 'Sem usuário')}</p>
            </div>
            <div class="password-meta">
                ${p.sector_name ? `<span class="password-sector">${escapeHtml(p.sector_name)}</span>` : ''}
                <button class="btn-icon quick-copy" data-copy-id="${p.id}" title="Copiar usuário">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <rect x="9" y="9" width="13" height="13" rx="2"></rect>
                        <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>
                    </svg>
                </button>
            </div>
        </div>
    `).join('');

    container.querySelectorAll('.password-item').forEach(item => {
        item.addEventListener('click', (e) => {
            if (e.target.closest('.quick-copy')) return;
            showPasswordDetail(item.dataset.id);
        });
        item.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                showPasswordDetail(item.dataset.id);
            }
        });
    });

    container.querySelectorAll('.quick-copy').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.stopPropagation();
            const pw = passwords.find(p => p.id == btn.dataset.copyId);
            if (pw && pw.username_credential) {
                copyToClipboard(pw.username_credential);
            }
        });
    });
}

function filterPasswords(searchText) {
    renderPasswords(searchText);
}

async function showPasswordDetail(passwordId) {
    const password = passwords.find(p => p.id == passwordId);
    if (!password) return;

    currentPasswordId = passwordId;

    const modalSiteName = document.getElementById('modalSiteName');
    const modalSiteUrl = document.getElementById('modalSiteUrl');
    const modalUsername = document.getElementById('modalUsername');
    const passwordModal = document.getElementById('passwordModal');

    if (modalSiteName) modalSiteName.textContent = password.site_name || 'Sem nome';
    if (modalSiteUrl) modalSiteUrl.textContent = password.site_url || 'N/A';
    if (modalUsername) modalUsername.textContent = password.username_credential || 'N/A';

    if (passwordModal) passwordModal.style.display = 'flex';

    showLoading(true);
    try {
        const data = await apiRequest(`/passwords/${passwordId}`);
        const modalPassword = document.getElementById('modalPassword');
        if (modalPassword) {
            modalPassword.value = data.password?.password || '';
        }

        const modalNotes = document.getElementById('modalNotes');
        const modalNotesRow = document.getElementById('modalNotesRow');

        if (modalNotes && modalNotesRow) {
            if (data.password?.notes) {
                modalNotes.textContent = data.password.notes;
                modalNotesRow.style.display = 'block';
            } else {
                modalNotesRow.style.display = 'none';
            }
        }
    } catch (error) {
        console.error('Falha ao carregar senha:', error);
        const modalPassword = document.getElementById('modalPassword');
        if (modalPassword) {
            modalPassword.value = 'Erro ao carregar senha';
        }
    } finally {
        showLoading(false);
    }
}

function closeModalFn() {
    const passwordModal = document.getElementById('passwordModal');
    if (passwordModal) passwordModal.style.display = 'none';
    currentPasswordId = null;

    const modalPassword = document.getElementById('modalPassword');
    if (modalPassword) modalPassword.type = 'password';
}

async function handleAddPassword(e) {
    e.preventDefault();

    const siteName = document.getElementById('siteName');
    const sitePassword = document.getElementById('sitePassword');
    const addPasswordError = document.getElementById('addPasswordError');

    if (!siteName || !sitePassword) return;

    const name = siteName.value.trim();
    const password = sitePassword.value;

    if (!name || !password) {
        if (addPasswordError) {
            addPasswordError.textContent = 'Nome do site e senha são obrigatórios';
        }
        return;
    }

    const siteUrl = document.getElementById('siteUrl');
    const siteUsername = document.getElementById('siteUsername');
    const siteNotes = document.getElementById('siteNotes');

    showLoading(true);

    try {
        await apiRequest('/passwords/', {
            method: 'POST',
            body: {
                site_name: name,
                site_url: siteUrl ? siteUrl.value.trim() : '',
                username_credential: siteUsername ? siteUsername.value.trim() : '',
                password: password,
                notes: siteNotes ? siteNotes.value.trim() : ''
            }
        });

        const addPasswordForm = document.getElementById('addPasswordForm');
        if (addPasswordForm) addPasswordForm.reset();

        if (addPasswordError) addPasswordError.textContent = '';

        const addPasswordSuccess = document.getElementById('addPasswordSuccess');
        if (addPasswordSuccess) {
            addPasswordSuccess.textContent = 'Credencial salva com sucesso no cofre';

            setTimeout(() => {
                addPasswordSuccess.textContent = '';
            }, 3000);
        }

        loadPasswords();

    } catch (error) {
        if (addPasswordError) {
            addPasswordError.textContent = error.message || 'Falha ao salvar credencial';
        }
    } finally {
        showLoading(false);
    }
}

async function deletePassword() {
    if (!currentPasswordId) return;

    if (!confirm('Tem certeza que deseja excluir esta credencial?')) {
        return;
    }

    showLoading(true);

    try {
        await apiRequest(`/passwords/${currentPasswordId}`, { method: 'DELETE' });
        closeModalFn();
        loadPasswords();
    } catch (error) {
        alert('Falha ao excluir credencial: ' + error.message);
    } finally {
        showLoading(false);
    }
}

async function fillPasswordOnPage() {
    if (!currentPasswordId) return;

    const password = passwords.find(p => p.id == currentPasswordId);
    if (!password) return;

    const username = password.username_credential || '';
    const modalPassword = document.getElementById('modalPassword');
    const pass = modalPassword ? modalPassword.value : '';

    try {
        const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });

        if (tab && tab.id) {
            await chrome.scripting.executeScript({
                target: { tabId: tab.id },
                func: (user, pass) => {
                    const usernameSelectors = [
                        'input[type="text"]',
                        'input[type="email"]',
                        'input[name*="user" i]',
                        'input[name*="email" i]',
                        'input[id*="user" i]',
                        'input[id*="email" i]'
                    ];

                    for (const selector of usernameSelectors) {
                        const fields = document.querySelectorAll(selector);
                        for (const field of fields) {
                            if (field.type !== 'hidden' && field.offsetParent !== null) {
                                field.value = user;
                                field.dispatchEvent(new Event('input', { bubbles: true }));
                                field.dispatchEvent(new Event('change', { bubbles: true }));
                                break;
                            }
                        }
                    }

                    const passwordFields = document.querySelectorAll('input[type="password"]');
                    for (const field of passwordFields) {
                        if (field.offsetParent !== null) {
                            field.value = pass;
                            field.dispatchEvent(new Event('input', { bubbles: true }));
                            field.dispatchEvent(new Event('change', { bubbles: true }));
                            break;
                        }
                    }
                },
                args: [username, pass]
            });
        }

        window.close();
    } catch (error) {
        console.error('Falha ao preencher senha:', error);
        alert('Não foi possível preencher a senha nesta página. Verifique as permissões da extensão.');
    }
}

// ===========================================================
// Gerador de Senha
// ===========================================================
function generatePassword() {
    const passwordLength = document.getElementById('passwordLength');
    const includeUppercase = document.getElementById('includeUppercase');
    const includeLowercase = document.getElementById('includeLowercase');
    const includeNumbers = document.getElementById('includeNumbers');
    const includeSymbols = document.getElementById('includeSymbols');

    if (!passwordLength) return;

    const length = parseInt(passwordLength.value);
    const useUppercase = includeUppercase ? includeUppercase.checked : true;
    const useLowercase = includeLowercase ? includeLowercase.checked : true;
    const useNumbers = includeNumbers ? includeNumbers.checked : true;
    const useSymbols = includeSymbols ? includeSymbols.checked : true;

    let charset = '';
    if (useLowercase) charset += 'abcdefghijklmnopqrstuvwxyz';
    if (useUppercase) charset += 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
    if (useNumbers) charset += '0123456789';
    if (useSymbols) charset += '!@#$%^&*()_+-=[]{}|;:,.<>?';

    if (charset === '') {
        const generatedPassword = document.getElementById('generatedPassword');
        if (generatedPassword) generatedPassword.value = '';
        return;
    }

    let password = '';
    const array = new Uint32Array(length);
    crypto.getRandomValues(array);

    for (let i = 0; i < length; i++) {
        password += charset[array[i] % charset.length];
    }

    const generatedPassword = document.getElementById('generatedPassword');
    if (generatedPassword) generatedPassword.value = password;
}

// ===========================================================
// Utilitários
// ===========================================================
function showLoading(show) {
    if (loadingOverlay) {
        loadingOverlay.style.display = show ? 'flex' : 'none';
    }
}

function togglePasswordVisibility(inputId, buttonId) {
    const input = document.getElementById(inputId);
    if (input) {
        input.type = input.type === 'password' ? 'text' : 'password';
    }
}

async function copyToClipboard(text) {
    if (!text) return;

    try {
        await navigator.clipboard.writeText(text);
        if (chrome.notifications) {
            chrome.notifications.create({
                type: 'basic',
                iconUrl: '../icons/arcvault-icon48.png',
                title: 'ArcVault',
                message: 'Copiado para a área de transferência!'
            });
        }
    } catch (error) {
        console.error('Falha ao copiar:', error);
    }
}

function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// ===========================================================
// Troca de Senha
// ===========================================================
function openChangePasswordModal() {
    const modal = document.getElementById('changePasswordModal');
    if (modal) {
        modal.style.display = 'flex';
        document.getElementById('currentPassword').value = '';
        document.getElementById('newPassword').value = '';
        document.getElementById('confirmNewPassword').value = '';
        document.getElementById('changePasswordError').textContent = '';
        document.getElementById('changePasswordSuccess').textContent = '';
    }
}

function closeChangePasswordModalHandler() {
    const modal = document.getElementById('changePasswordModal');
    if (modal) {
        modal.style.display = 'none';
    }
}

async function handleChangePassword() {
    const currentPassword = document.getElementById('currentPassword').value;
    const newPassword = document.getElementById('newPassword').value;
    const confirmNewPassword = document.getElementById('confirmNewPassword').value;
    const errorDiv = document.getElementById('changePasswordError');
    const successDiv = document.getElementById('changePasswordSuccess');

    errorDiv.textContent = '';
    successDiv.textContent = '';

    if (!currentPassword || !newPassword || !confirmNewPassword) {
        errorDiv.textContent = 'Todos os campos são obrigatórios';
        return;
    }

    if (newPassword.length < 6) {
        errorDiv.textContent = 'A nova senha deve ter pelo menos 6 caracteres';
        return;
    }

    if (newPassword !== confirmNewPassword) {
        errorDiv.textContent = 'As senhas não coincidem';
        return;
    }

    if (currentPassword === newPassword) {
        errorDiv.textContent = 'A nova senha deve ser diferente da atual';
        return;
    }

    showLoading(true);

    try {
        const response = await fetch(`${API_BASE_URL}/auth/change-password`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify({
                current_password: currentPassword,
                new_password: newPassword
            })
        });

        const data = await response.json();

        if (response.ok) {
            successDiv.textContent = 'Senha alterada com sucesso!';

            setTimeout(() => {
                closeChangePasswordModalHandler();
            }, 2000);
        } else {
            errorDiv.textContent = data.error || 'Erro ao alterar senha';
        }
    } catch (error) {
        console.error('Erro ao trocar senha:', error);
        errorDiv.textContent = 'Erro de conexão com o servidor';
    } finally {
        showLoading(false);
    }
}

// ===========================================================
// Edição de Senha
// ===========================================================
function openEditPasswordModal() {
    const passwordModal = document.getElementById('passwordModal');
    if (passwordModal) {
        passwordModal.style.display = 'none';
    }

    const editModal = document.getElementById('editPasswordModal');
    if (editModal) {
        editModal.style.display = 'flex';

        const modalSiteName = document.getElementById('modalSiteName');
        const modalSiteUrl = document.getElementById('modalSiteUrl');
        const modalUsername = document.getElementById('modalUsername');
        const modalPassword = document.getElementById('modalPassword');
        const modalNotes = document.getElementById('modalNotes');

        document.getElementById('editSiteName').value = modalSiteName ? modalSiteName.textContent : '';
        document.getElementById('editSiteUrl').value = modalSiteUrl ? modalSiteUrl.textContent : '';
        document.getElementById('editUsername').value = modalUsername ? modalUsername.textContent : '';
        document.getElementById('editPassword').value = modalPassword ? modalPassword.value : '';
        document.getElementById('editNotes').value = modalNotes ? modalNotes.textContent : '';

        document.getElementById('editPasswordError').textContent = '';
        document.getElementById('editPasswordSuccess').textContent = '';
    }
}

function closeEditPasswordModalHandler() {
    const editModal = document.getElementById('editPasswordModal');
    if (editModal) {
        editModal.style.display = 'none';
    }

    const passwordModal = document.getElementById('passwordModal');
    if (passwordModal && currentPasswordId) {
        passwordModal.style.display = 'flex';
    }
}

async function handleEditPassword() {
    const siteName = document.getElementById('editSiteName').value.trim();
    const siteUrl = document.getElementById('editSiteUrl').value.trim();
    const username = document.getElementById('editUsername').value.trim();
    const password = document.getElementById('editPassword').value;
    const notes = document.getElementById('editNotes').value.trim();

    const errorDiv = document.getElementById('editPasswordError');
    const successDiv = document.getElementById('editPasswordSuccess');

    errorDiv.textContent = '';
    successDiv.textContent = '';

    if (!siteName || !password) {
        errorDiv.textContent = 'Nome do site e senha são obrigatórios';
        return;
    }

    showLoading(true);

    try {
        const response = await fetch(`${API_BASE_URL}/passwords/${currentPasswordId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify({
                site_name: siteName,
                site_url: siteUrl || null,
                username_credential: username || null,
                password: password,
                notes: notes || null
            })
        });

        const data = await response.json();

        if (response.ok) {
            successDiv.textContent = 'Credencial atualizada com sucesso!';

            setTimeout(() => {
                closeEditPasswordModalHandler();
                loadPasswords();
            }, 1500);
        } else {
            errorDiv.textContent = data.error || 'Erro ao atualizar credencial';
        }
    } catch (error) {
        console.error('Erro ao editar senha:', error);
        errorDiv.textContent = 'Erro de conexão com o servidor';
    } finally {
        showLoading(false);
    }
}

// ===========================================================
// Admin - Gerenciamento de Usuários
// ===========================================================
async function loadSectors() {
    try {
        const data = await apiRequest('/sectors/');
        const select = document.getElementById('newSector');
        if (!select) return;
        select.innerHTML = '<option value="">Selecione um setor</option>';
        if (data.sectors) {
            data.sectors.filter(s => s.name !== 'Julia').forEach(s => {
                const opt = document.createElement('option');
                opt.value = s.id;
                opt.textContent = s.name;
                select.appendChild(opt);
            });
        }
    } catch (error) {
        console.error('Falha ao carregar setores:', error);
    }
}

async function loadUsers() {
    try {
        const data = await apiRequest('/auth/users');
        const container = document.getElementById('usersList');
        if (!container) return;
        const users = data.users || [];
        if (users.length === 0) {
            container.innerHTML = '<div class="empty-state">Nenhum usuário encontrado</div>';
            return;
        }
        container.innerHTML = users.map(u => `
            <div class="user-item">
                <div class="user-avatar">${escapeHtml(u.username.charAt(0).toUpperCase())}</div>
                <div class="user-details">
                    <h4>${escapeHtml(u.username)}</h4>
                    <p>${escapeHtml(u.sector_name || 'Sem setor')} &middot; ${escapeHtml(u.email)}</p>
                </div>
                <span class="user-role-badge ${u.role}">${ROLE_LABELS[u.role] || u.role}</span>
                ${currentUser.role === 'mestre' && u.id !== currentUser.id ? `<button class="btn-delete-user" data-user-id="${u.id}" data-user-name="${escapeHtml(u.username)}">Excluir</button>` : ''}
            </div>
        `).join('');
        container.querySelectorAll('.btn-delete-user').forEach(btn => {
            btn.addEventListener('click', () => handleDeleteUser(btn.dataset.userId, btn.dataset.userName));
        });
    } catch (error) {
        console.error('Falha ao carregar usuários:', error);
    }
}

async function handleCreateUser(e) {
    e.preventDefault();
    const username = document.getElementById('newUsername').value.trim();
    const email = document.getElementById('newEmail').value.trim();
    const sectorId = document.getElementById('newSector').value;
    const role = document.getElementById('newRole').value;
    const errorDiv = document.getElementById('createUserError');
    const successDiv = document.getElementById('createUserSuccess');

    errorDiv.textContent = '';
    successDiv.textContent = '';

    if (!username || !email || (!sectorId && role !== 'superadmin' && role !== 'mestre')) {
        errorDiv.textContent = 'Preencha todos os campos obrigatórios';
        return;
    }

    showLoading(true);
    try {
        const body = { username, email, role };
        if (sectorId) body.sector_id = parseInt(sectorId);
        await apiRequest('/auth/register', {
            method: 'POST',
            body
        });
        successDiv.textContent = `Usuário "${username}" criado com sucesso! Senha inicial: ${username}`;
        document.getElementById('createUserForm').reset();
        loadUsers();
    } catch (error) {
        errorDiv.textContent = error.message || 'Erro ao criar usuário';
    } finally {
        showLoading(false);
    }
}

async function handleDeleteUser(userId, userName) {
    if (!confirm(`Tem certeza que deseja excluir o usuário "${userName}"?`)) return;
    showLoading(true);
    try {
        await apiRequest(`/auth/users/${userId}`, { method: 'DELETE' });
        loadUsers();
    } catch (error) {
        alert('Erro ao excluir usuário: ' + (error.message || 'Erro desconhecido'));
    } finally {
        showLoading(false);
    }
}

function setupAdminEventListeners() {
    const createForm = document.getElementById('createUserForm');
    if (createForm) {
        createForm.addEventListener('submit', handleCreateUser);
    }
    const refreshUsersBtn = document.getElementById('refreshUsersBtn');
    if (refreshUsersBtn) {
        refreshUsersBtn.addEventListener('click', loadUsers);
    }
}

// Sobrescrever switchTab para carregar dados da aba Equipe
const originalSwitchTab = switchTab;
switchTab = function(tabName) {
    originalSwitchTab(tabName);
    if (tabName === 'admin') {
        loadSectors();
        loadUsers();
    }
    if (tabName === 'generator') {
        generatePassword();
    }
};

if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}
