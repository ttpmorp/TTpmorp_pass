/**
 * ttpmorp_pass Content Script
 * Detecta formulários de login e fornece funcionalidade de autofill
 */

// Estado
let detectedForms = [];
let isAuthenticated = false;

// Inicializar
async function init() {
    // Verificar status de autenticação
    try {
        const response = await sendMessage({ action: 'checkAuth' });
        isAuthenticated = response.isAuthenticated;
    } catch (error) {
        console.log('ttpmorp_pass: Não autenticado');
        return;
    }
    
    if (!isAuthenticated) return;
    
    // Escanear formulários de login
    scanForLoginForms();
    
    // Observar mudanças no DOM para formulários adicionados dinamicamente
    observeDOMChanges();
}

// Enviar mensagem para o script de background
function sendMessage(message) {
    return new Promise((resolve, reject) => {
        chrome.runtime.sendMessage(message, (response) => {
            if (chrome.runtime.lastError) {
                reject(chrome.runtime.lastError);
            } else {
                resolve(response);
            }
        });
    });
}

// Escanear página por formulários de login
function scanForLoginForms() {
    const forms = document.querySelectorAll('form');
    
    forms.forEach((form, index) => {
        const passwordField = form.querySelector('input[type="password"]');
        
        if (passwordField && !form.dataset.ttpmorp_passProcessed) {
            const usernameField = findUsernameField(form);
            
            if (usernameField || form.querySelectorAll('input').length <= 3) {
                processLoginForm(form, usernameField, passwordField);
            }
        }
    });
    
    // Também verificar campos de senha standalone (não em formulários)
    const standalonePasswords = document.querySelectorAll('input[type="password"]:not(form input)');
    standalonePasswords.forEach((field) => {
        if (!field.dataset.ttpmorp_passProcessed) {
            processStandaloneField(field);
        }
    });
}

// Encontrar campo de usuário em um formulário
function findUsernameField(form) {
    const selectors = [
        'input[type="email"]',
        'input[name*="email" i]',
        'input[id*="email" i]',
        'input[name*="user" i]',
        'input[id*="user" i]',
        'input[name*="login" i]',
        'input[id*="login" i]',
        'input[type="text"]'
    ];
    
    for (const selector of selectors) {
        const field = form.querySelector(selector);
        if (field && field.type !== 'password' && field.type !== 'hidden') {
            return field;
        }
    }
    
    return null;
}

// Processar um formulário de login
function processLoginForm(form, usernameField, passwordField) {
    form.dataset.ttpmorp_passProcessed = 'true';
    
    const formInfo = {
        form: form,
        usernameField: usernameField,
        passwordField: passwordField,
        domain: window.location.hostname
    };
    
    detectedForms.push(formInfo);
    
    // Adicionar ícone do ttpmorp_pass ao campo de senha
    addttpmorp_passIcon(passwordField, formInfo);
    
    // Verificar senhas salvas para este domínio
    checkForSavedPasswords(window.location.hostname);
}

// Processar campo de senha standalone
function processStandaloneField(passwordField) {
    passwordField.dataset.ttpmorp_passProcessed = 'true';
    
    const formInfo = {
        form: null,
        usernameField: null,
        passwordField: passwordField,
        domain: window.location.hostname
    };
    
    detectedForms.push(formInfo);
    
    addttpmorp_passIcon(passwordField, formInfo);
}

// Adicionar ícone do ttpmorp_pass ao campo de senha
function addttpmorp_passIcon(passwordField, formInfo) {
    // Criar container do ícone
    const iconContainer = document.createElement('div');
    iconContainer.className = 'ttpmorp_pass-icon-container';
    iconContainer.innerHTML = `
        <img src="${chrome.runtime.getURL('icons/ttpmorp-inicial.png')}" alt="ttpmorp_pass" class="ttpmorp_pass-icon">
    `;
    
    // Estilizar o container
    Object.assign(iconContainer.style, {
        position: 'absolute',
        right: '10px',
        top: '50%',
        transform: 'translateY(-50%)',
        cursor: 'pointer',
        zIndex: '1000',
        display: 'none'
    });
    
    // Estilizar o ícone
    const icon = iconContainer.querySelector('.ttpmorp_pass-icon');
    Object.assign(icon.style, {
        width: '16px',
        height: '16px',
        opacity: '0.6'
    });
    
    // Envolver campo de senha em container relativo se necessário
    const parent = passwordField.parentElement;
    if (getComputedStyle(parent).position === 'static') {
        parent.style.position = 'relative';
    }
    
    parent.appendChild(iconContainer);
    
    // Mostrar ícone no foco
    passwordField.addEventListener('focus', () => {
        iconContainer.style.display = 'block';
    });
    
    passwordField.addEventListener('blur', (e) => {
        // Atrasar ocultação para permitir clique
        setTimeout(() => {
            if (document.activeElement !== iconContainer) {
                iconContainer.style.display = 'none';
            }
        }, 200);
    });
    
    // Handler de clique
    iconContainer.addEventListener('click', (e) => {
        e.preventDefault();
        e.stopPropagation();
        showPasswordDropdown(iconContainer, formInfo);
    });
}

// Mostrar dropdown de senhas
async function showPasswordDropdown(iconContainer, formInfo) {
    // Remover dropdown existente
    const existingDropdown = document.querySelector('.ttpmorp_pass-dropdown');
    if (existingDropdown) {
        existingDropdown.remove();
    }
    
    try {
        // Obter senhas para este domínio
        const response = await sendMessage({ 
            action: 'getPasswordsForDomain',
            domain: formInfo.domain
        });
        
        const passwords = response.passwords || [];
        
        if (passwords.length === 0) {
            showNotification('Nenhuma senha salva para este site');
            return;
        }
        
        // Criar dropdown
        const dropdown = document.createElement('div');
        dropdown.className = 'ttpmorp_pass-dropdown';
        
        let dropdownHTML = '';
        passwords.forEach(pwd => {
            dropdownHTML += `
                <div class="ttpmorp_pass-dropdown-item" data-id="${pwd.id}">
                    <div class="ttpmorp_pass-dropdown-site">${escapeHtml(pwd.site_name)}</div>
                    <div class="ttpmorp_pass-dropdown-user">${escapeHtml(pwd.username_credential || 'Sem usuário')}</div>
                </div>
            `;
        });
        
        dropdown.innerHTML = dropdownHTML;
        
        // Estilizar dropdown
        Object.assign(dropdown.style, {
            position: 'absolute',
            top: '100%',
            right: '0',
            background: 'white',
            border: '1px solid #ddd',
            borderRadius: '4px',
            boxShadow: '0 2px 8px rgba(0,0,0,0.15)',
            minWidth: '200px',
            maxHeight: '250px',
            overflowY: 'auto',
            zIndex: '10000'
        });
        
        // Adicionar estilos para itens
        const style = document.createElement('style');
        style.textContent = `
            .ttpmorp_pass-dropdown-item {
                padding: 10px 12px;
                cursor: pointer;
                border-bottom: 1px solid #eee;
            }
            .ttpmorp_pass-dropdown-item:last-child {
                border-bottom: none;
            }
            .ttpmorp_pass-dropdown-item:hover {
                background: #f5f5f5;
            }
            .ttpmorp_pass-dropdown-site {
                font-weight: 600;
                font-size: 13px;
                color: #333;
            }
            .ttpmorp_pass-dropdown-user {
                font-size: 11px;
                color: #666;
                margin-top: 2px;
            }
        `;
        document.head.appendChild(style);
        
        iconContainer.appendChild(dropdown);
        
        // Lidar com cliques nos itens
        dropdown.querySelectorAll('.ttpmorp_pass-dropdown-item').forEach(item => {
            item.addEventListener('click', async (e) => {
                e.stopPropagation();
                const passwordId = item.dataset.id;
                await fillPassword(formInfo, passwordId);
                dropdown.remove();
            });
        });
        
        // Fechar dropdown ao clicar fora
        setTimeout(() => {
            document.addEventListener('click', function closeDropdown(e) {
                if (!dropdown.contains(e.target)) {
                    dropdown.remove();
                    document.removeEventListener('click', closeDropdown);
                }
            });
        }, 100);
        
    } catch (error) {
        console.error('ttpmorp_pass: Falha ao obter senhas:', error);
        showNotification('Erro ao carregar senhas');
    }
}

// Preencher senha no formulário
async function fillPassword(formInfo, passwordId) {
    try {
        // Obter senha descriptografada
        const response = await sendMessage({
            action: 'getDecryptedPassword',
            passwordId: passwordId
        });
        
        const passwordData = response.password;
        
        // Preencher usuário
        if (formInfo.usernameField && passwordData.username_credential) {
            fillField(formInfo.usernameField, passwordData.username_credential);
        }
        
        // Preencher senha
        if (formInfo.passwordField && passwordData.password) {
            fillField(formInfo.passwordField, passwordData.password);
        }
        
        // Registrar acesso
        sendMessage({
            action: 'logAccess',
            passwordId: passwordId
        }).catch(() => {});
        
        showNotification('Senha preenchida com sucesso');
        
    } catch (error) {
        console.error('ttpmorp_pass: Falha ao preencher senha:', error);
        showNotification('Erro ao preencher senha');
    }
}

// Preencher um campo com valor e disparar eventos
function fillField(field, value) {
    field.value = value;
    
    // Disparar eventos
    field.dispatchEvent(new Event('input', { bubbles: true }));
    field.dispatchEvent(new Event('change', { bubbles: true }));
    field.dispatchEvent(new Event('keyup', { bubbles: true }));
    
    // Focar o campo
    field.focus();
}

// Verificar senhas salvas e oferecer preenchimento
async function checkForSavedPasswords(domain) {
    try {
        const response = await sendMessage({
            action: 'getPasswordsForDomain',
            domain: domain
        });
        
        const passwords = response.passwords || [];
        
        if (passwords.length === 1) {
            // Auto-preencher se houver apenas uma senha
            const settings = await chrome.storage.local.get(['autoFill']);
            if (settings.autoFill !== false) {
                setTimeout(() => {
                    const formInfo = detectedForms.find(f => f.domain === domain);
                    if (formInfo) {
                        fillPassword(formInfo, passwords[0].id);
                    }
                }, 1000);
            }
        } else if (passwords.length > 1) {
            showNotification(`${passwords.length} senhas disponíveis para este site. Clique no ícone do ttpmorp_pass para preencher.`);
        }
    } catch (error) {
        console.error('ttpmorp_pass: Falha ao verificar senhas salvas:', error);
    }
}

// Observar mudanças no DOM para formulários adicionados dinamicamente
function observeDOMChanges() {
    const observer = new MutationObserver((mutations) => {
        let shouldScan = false;
        
        mutations.forEach((mutation) => {
            if (mutation.type === 'childList') {
                mutation.addedNodes.forEach((node) => {
                    if (node.nodeType === Node.ELEMENT_NODE) {
                        if (node.tagName === 'FORM' || 
                            node.querySelector('form') ||
                            node.querySelector('input[type="password"]')) {
                            shouldScan = true;
                        }
                    }
                });
            }
        });
        
        if (shouldScan) {
            setTimeout(scanForLoginForms, 500);
        }
    });
    
    observer.observe(document.body, {
        childList: true,
        subtree: true
    });
}

// Mostrar notificação
function showNotification(message) {
    // Remover notificação existente
    const existing = document.querySelector('.ttpmorp_pass-notification');
    if (existing) {
        existing.remove();
    }
    
    const notification = document.createElement('div');
    notification.className = 'ttpmorp_pass-notification';
    notification.textContent = message;
    
    Object.assign(notification.style, {
        position: 'fixed',
        top: '20px',
        right: '20px',
        background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        color: 'white',
        padding: '12px 20px',
        borderRadius: '6px',
        boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
        zIndex: '100000',
        fontSize: '14px',
        fontFamily: '-apple-system, BlinkMacSystemFont, sans-serif',
        maxWidth: '300px',
        wordWrap: 'break-word'
    });
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.opacity = '0';
        notification.style.transition = 'opacity 0.3s';
        setTimeout(() => notification.remove(), 300);
    }, 4000);
}

// Escapar HTML
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Ouvir mensagens do script de background
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === 'loginFormDetected') {
        // Re-escanear formulários
        scanForLoginForms();
    } else if (request.action === 'triggerAutofill') {
        // Acionar autofill para formulário atual
        const activeElement = document.activeElement;
        if (activeElement && activeElement.type === 'password') {
            const formInfo = detectedForms.find(f => f.passwordField === activeElement);
            if (formInfo) {
                checkForSavedPasswords(window.location.hostname);
            }
        }
    }
    sendResponse({ received: true });
});

// Inicializar quando o DOM estiver pronto
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}
