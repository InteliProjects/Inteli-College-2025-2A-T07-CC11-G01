// Content script - injeta o chatbot em qualquer página
(function() {
  // Evitar múltiplas injeções
  if (window.chatbotInjected) return;
  window.chatbotInjected = true;

  // Configurações do chatbot
  window.ChatbotWidgetConfig = {
    endpoint: "http://127.0.0.1:8000/api/chat",
    title: "Fale com a gente",
    themeColor: "#e5dfd2",
    position: "right",
    greeting: "Oie! Eu sou sua Digital Stylist. Como posso te ajudar hoje? 😊",
    enableSounds: true,
    enableVibration: true
  };

  // Injetar o código do chatbot
  (function () {
    // Configurações padrão melhoradas
    const defaults = {
      endpoint: "/api/chat",
      title: "Chatbot",
      themeColor: "#e5dfd2",
      position: "right",
      greeting: "Olá! Como posso ajudar você hoje?",
      enableSounds: false,
      enableMarkdown: true,
      enableVibration: false,
      autoSave: true,
      connectionTimeout: 30000
    };

    const config = { ...defaults, ...window.ChatbotWidgetConfig };
    const history = [];
    let isTyping = false;
    let messageId = 0;
    let connectionStatus = 'online';
    let retryCount = 0;
    let lastActivity = Date.now();

    // Som de notificação
    const notificationSound = new Audio('data:audio/wav;base64,UklGRnoGAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQoGAACBhYqFbF1fdJivrJBhNjVgodDbq2EcBj+a2/LDciUFLIHO8tiJNwgZaLvt559NEAxQp+PwtmMcBjiR1/LMeSwFJHfH8N2QQAoUXrTp66hVFApGn+DyvmwhCzSHzfPTgjMGHm7A7+OZURE');

    // Criar elementos do widget
    const widget = document.createElement("div");
    widget.setAttribute("id", "chatbot-widget");
    widget.setAttribute("role", "complementary");
    widget.setAttribute("aria-label", "Chatbot");

    const chatButton = document.createElement("button");
    chatButton.setAttribute("id", "chatbot-button");
    chatButton.setAttribute("aria-label", "Abrir chat");
    chatButton.setAttribute("title", "Conversar conosco (Alt+C)");
    chatButton.innerHTML = `
      <span class="icon" aria-hidden="true">${svgChatIcon()}</span>
      <span class="notification-dot" id="notification-dot" style="display: none;"></span>
      <span class="unread-count" id="unread-count" style="display: none;">0</span>
    `;

    const chatWindow = document.createElement("div");
    chatWindow.setAttribute("id", "chatbot-window");
    chatWindow.setAttribute("role", "dialog");
    chatWindow.setAttribute("aria-labelledby", "chatbot-title");
    chatWindow.style.display = "none";

    const header = document.createElement("div");
    header.setAttribute("id", "chatbot-header");
    header.innerHTML = `
      <div class="header-content">
        <span id="chatbot-title">${escapeHTML(config.title)}</span>
        <div class="status-indicator">
          <span class="status-dot" id="status-dot"></span>
          <span class="status-text" id="status-text">Online</span>
        </div>
      </div>
      <div class="header-actions">
        <button id="chatbot-sound" aria-label="Som" title="Som ${config.enableSounds ? 'ligado' : 'desligado'}">${svgSoundIcon(config.enableSounds)}</button>
        <button id="chatbot-minimize" aria-label="Minimizar" title="Minimizar">${svgMinimizeIcon()}</button>
        <button id="chatbot-close" aria-label="Fechar chat" title="Fechar">${svgCloseIcon()}</button>
      </div>
    `;

    const messagesContainer = document.createElement("div");
    messagesContainer.setAttribute("id", "chatbot-messages-container");

    const messagesEl = document.createElement("div");
    messagesEl.setAttribute("id", "chatbot-messages");
    messagesEl.setAttribute("role", "log");
    messagesEl.setAttribute("aria-live", "polite");
    messagesEl.setAttribute("aria-label", "Mensagens do chat");

    const scrollToBottom = document.createElement("button");
    scrollToBottom.setAttribute("id", "scroll-to-bottom");
    scrollToBottom.setAttribute("aria-label", "Ir para última mensagem");
    scrollToBottom.style.display = "none";
    scrollToBottom.innerHTML = svgArrowDownIcon();

    messagesContainer.appendChild(messagesEl);
    messagesContainer.appendChild(scrollToBottom);

    const form = document.createElement("form");
    form.setAttribute("id", "chatbot-form");

    const inputContainer = document.createElement("div");
    inputContainer.setAttribute("id", "input-container");

    const input = document.createElement("textarea");
    input.setAttribute("id", "chatbot-input");
    input.setAttribute("placeholder", "Digite sua mensagem...");
    input.setAttribute("maxlength", "1000");
    input.setAttribute("rows", "1");
    input.setAttribute("aria-label", "Mensagem");

    const charCounter = document.createElement("span");
    charCounter.setAttribute("id", "char-counter");
    charCounter.textContent = "0/1000";

    const sendButton = document.createElement("button");
    sendButton.setAttribute("type", "submit");
    sendButton.setAttribute("id", "send-button");
    sendButton.setAttribute("aria-label", "Enviar mensagem");
    sendButton.setAttribute("title", "Enviar (Enter)");
    sendButton.innerHTML = svgSendIcon();
    sendButton.disabled = true;

    inputContainer.appendChild(input);
    inputContainer.appendChild(charCounter);
    form.appendChild(inputContainer);
    form.appendChild(sendButton);

    // Toast para notificações
    const toast = document.createElement("div");
    toast.setAttribute("id", "toast");
    toast.setAttribute("role", "status");
    toast.setAttribute("aria-live", "polite");

    // Montar estrutura
    chatWindow.appendChild(header);
    chatWindow.appendChild(messagesContainer);
    chatWindow.appendChild(form);
    widget.appendChild(chatButton);
    widget.appendChild(chatWindow);
    widget.appendChild(toast);
    document.body.appendChild(widget);

    // Estilos aprimorados
    const style = document.createElement("style");
    style.textContent = `
      /* Reset e base */
      #chatbot-widget * {
        box-sizing: border-box;
        font-family: 'Poppins', -apple-system, BlinkMacSystemFont, sans-serif;
      }

      #chatbot-widget {
        position: fixed;
        bottom: 20px;
        ${config.position}: 20px;
        z-index: 2147483647;

        /* 🎨 Paleta ajustada */
        --theme-color: #545454;
        --theme-color-hover: #000000;
        --surface: #ffffff;
        --surface-secondary: #e6e3e4;
        --border: #e6e3e4;
        --text: #000000;
        --text-secondary: #545454;
        --text-on-theme: #e5dfd2;
        --success: #10b981;
        --error: #ef4444;
        --warning: #f59e0b;

        --shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
        --shadow-hover: 0 20px 60px rgba(0, 0, 0, 0.15);
        --radius: 16px;
        --transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        font-feature-settings: "kern";
      }

      /* Botão principal melhorado */
      #chatbot-button {
        position: relative;
        background: var(--theme-color);
        color: var(--text-on-theme);
        border: none;
        border-radius: 50%;
        width: 60px;
        height: 60px;
        cursor: pointer;
        box-shadow: var(--shadow);
        display: flex;
        align-items: center;
        justify-content: center;
        transition: var(--transition);
        overflow: visible;
        transform-origin: center;
      }

      #chatbot-button:hover {
        transform: translateY(-2px) scale(1.05);
        box-shadow: var(--shadow-hover);
        background: var(--theme-color-hover);
      }

      #chatbot-button:focus {
        outline: 2px solid var(--theme-color);
        outline-offset: 3px;
      }

      #chatbot-button .icon {
        width: 24px;
        height: 24px;
        transition: var(--transition);
      }

      #chatbot-button.open .icon {
        transform: rotate(90deg) scale(0.9);
      }

      /* Indicador de notificação e contador */
      .notification-dot {
        position: absolute;
        top: 8px;
        right: 8px;
        width: 12px;
        height: 12px;
        background: var(--error);
        border-radius: 50%;
        border: 2px solid white;
        animation: pulse 2s infinite;
      }

      .unread-count {
        position: absolute;
        top: 4px;
        right: 4px;
        background: var(--error);
        color: white;
        font-size: 10px;
        font-weight: 600;
        padding: 2px 6px;
        border-radius: 10px;
        min-width: 18px;
        text-align: center;
      }

      @keyframes pulse {
        0%, 100% { transform: scale(1); opacity: 1; }
        50% { transform: scale(1.1); opacity: 0.8; }
      }

      /* Janela de chat melhorada */
      #chatbot-window {
        position: absolute;
        bottom: 80px;
        ${config.position}: 0;
        width: clamp(320px, 30vw, 420px);
        height: clamp(400px, 70vh, 600px);
        background: var(--surface);
        border-radius: var(--radius);
        box-shadow: var(--shadow);
        display: none;
        flex-direction: column;
        overflow: hidden;
        transform: translateY(10px) scale(0.95);
        opacity: 0;
        transition: var(--transition);
        border: 1px solid var(--border);
      }

      #chatbot-widget.open #chatbot-window {
        display: flex;
        transform: translateY(0) scale(1);
        opacity: 1;
      }

      /* Header aprimorado */
      #chatbot-header {
        background: linear-gradient(135deg, var(--theme-color) 0%, var(--theme-color-hover) 100%);
        color: var(--text-on-theme);
        padding: 16px 20px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-bottom: 1px solid rgba(63, 63, 63, 0.1);
        user-select: none;
      }

      .header-content {
        display: flex;
        flex-direction: column;
        gap: 2px;
      }

      #chatbot-title {
        font-weight: 600;
        font-size: 16px;
        line-height: 1.2;
      }

      .status-indicator {
        display: flex;
        align-items: center;
        gap: 6px;
        font-size: 12px;
        opacity: 0.9;
      }

      .status-dot {
        width: 6px;
        height: 6px;
        background: var(--success);
        border-radius: 50%;
        transition: background 0.3s;
      }

      .status-dot.offline {
        background: var(--error);
      }

      .status-dot.connecting {
        background: var(--warning);
        animation: pulse 1s infinite;
      }

      .header-actions {
        display: flex;
        gap: 8px;
      }

      .header-actions button {
        background: none;
        border: none;
        color: var(--text-on-theme);
        cursor: pointer;
        padding: 8px;
        border-radius: 8px;
        transition: var(--transition);
        opacity: 0.8;
      }

      .header-actions button:hover {
        opacity: 1;
        background: rgba(63, 63, 63, 0.1);
      }

      .header-actions button:active {
        transform: scale(0.95);
      }

      /* Container de mensagens */
      #chatbot-messages-container {
        position: relative;
        flex: 1;
        overflow: hidden;
      }

      #chatbot-messages {
        height: 100%;
        padding: 20px;
        overflow-y: auto;
        display: flex;
        flex-direction: column;
        gap: 16px;
        scroll-behavior: smooth;
      }

      #chatbot-messages::-webkit-scrollbar {
        width: 6px;
      }

      #chatbot-messages::-webkit-scrollbar-track {
        background: var(--surface-secondary);
      }

      #chatbot-messages::-webkit-scrollbar-thumb {
        background: var(--border);
        border-radius: 3px;
      }

      #chatbot-messages::-webkit-scrollbar-thumb:hover {
        background: var(--text-secondary);
      }

      /* Botão scroll to bottom */
      #scroll-to-bottom {
        position: absolute;
        bottom: 16px;
        right: 16px;
        width: 40px;
        height: 40px;
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 50%;
        cursor: pointer;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        transition: var(--transition);
        z-index: 10;
      }

      #scroll-to-bottom:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.15);
      }

      /* Mensagens melhoradas */
      .message {
        display: flex;
        gap: 12px;
        opacity: 0;
        transform: translateY(10px);
        animation: messageAppear 0.3s ease forwards;
      }

      @keyframes messageAppear {
        to { opacity: 1; transform: translateY(0); }
      }

      .message.user {
        flex-direction: row-reverse;
      }

      .message.error .message-bubble {
        background: var(--error) !important;
        color: white !important;
      }

      .message.sending {
        opacity: 0.6;
      }

      .message-avatar {
        width: 32px;
        height: 32px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
        font-weight: 600;
        font-size: 14px;
        transition: transform 0.2s;
      }

      .message:hover .message-avatar {
        transform: scale(1.1);
      }

      .message.user .message-avatar {
        background: var(--theme-color);
        color: var(--text-on-theme);
      }

      .message.bot .message-avatar {
        background: var(--surface-secondary);
        color: var(--text);
      }

      .message-content {
        flex: 1;
        max-width: calc(100% - 44px);
      }

      .message-bubble {
        padding: 12px 16px;
        border-radius: 18px;
        font-size: 14px;
        line-height: 1.5;
        word-wrap: break-word;
        position: relative;
        transition: transform 0.2s;
      }

      .message:hover .message-bubble {
        transform: translateX(2px);
      }

      .message.user:hover .message-bubble {
        transform: translateX(-2px);
      }

      .message.user .message-bubble {
        background: #e5dfd2;
        color: #3f3f3f;
        border-bottom-right-radius: 6px;
      }

      .message.bot .message-bubble {
        background: #e6e6e6;
        color: var(--text);
        border-bottom-left-radius: 6px;
      }

      .message-time {
        font-size: 11px;
        color: var(--text-secondary);
        margin-top: 4px;
        text-align: right;
        opacity: 0.7;
        transition: opacity 0.2s;
      }

      .message:hover .message-time {
        opacity: 1;
      }

      .message.bot .message-time {
        text-align: left;
      }

      .message-actions {
        display: flex;
        gap: 8px;
        margin-top: 8px;
        opacity: 0;
        transition: opacity 0.2s;
      }

      .message:hover .message-actions {
        opacity: 1;
      }

      .action-button {
        background: none;
        border: 1px solid var(--border);
        color: var(--text-secondary);
        padding: 4px 8px;
        border-radius: 12px;
        font-size: 11px;
        cursor: pointer;
        transition: var(--transition);
      }

      .action-button:hover {
        background: var(--theme-color);
        color: white;
        border-color: var(--theme-color);
      }

      /* Indicador de digitação */
      .typing-indicator {
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 12px 16px;
        background: var(--surface-secondary);
        border-radius: 18px;
        border-bottom-left-radius: 6px;
        animation: messageAppear 0.3s ease forwards;
      }

      .typing-dots {
        display: flex;
        gap: 3px;
      }

      .typing-dot {
        width: 6px;
        height: 6px;
        background: var(--text-secondary);
        border-radius: 50%;
        animation: typingBounce 1.4s infinite ease-in-out both;
      }

      .typing-dot:nth-child(2) { animation-delay: 0.2s; }
      .typing-dot:nth-child(3) { animation-delay: 0.4s; }

      @keyframes typingBounce {
        0%, 80%, 100% { transform: scale(0.8); opacity: 0.5; }
        40% { transform: scale(1); opacity: 1; }
      }

      /* Formulário melhorado */
      #chatbot-form {
        padding: 16px 20px;
        border-top: 1px solid var(--border);
        background: var(--surface);
        display: flex;
        gap: 12px;
        align-items: flex-end;
      }

      #input-container {
        flex: 1;
        position: relative;
      }

      #chatbot-input {
        width: 100%;
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 12px 16px;
        font-size: 14px;
        line-height: 1.4;
        resize: none;
        transition: var(--transition);
        min-height: 20px;
        max-height: 120px;
        background: var(--surface);
        color: var(--text);
      }

      #chatbot-input:focus {
        outline: none;
        border-color: var(--theme-color);
        box-shadow: 0 0 0 3px rgba(84, 84, 84, 0.1);
      }

      #chatbot-input::placeholder {
        color: var(--text-secondary);
      }

      #char-counter {
        position: absolute;
        bottom: -18px;
        right: 0;
        font-size: 11px;
        color: var(--text-secondary);
        transition: color 0.2s;
      }

      #char-counter.warning {
        color: var(--warning);
      }

      #char-counter.error {
        color: var(--error);
      }

      #send-button {
        background: var(--theme-color);
        color: white;
        border: none;
        border-radius: 50%;
        width: 44px;
        height: 44px;
        cursor: pointer;
        display: flex;
        align-items: center;
        justify-content: center;
        transition: var(--transition);
        flex-shrink: 0;
      }

      #send-button svg {
        transition: transform 0.3s;
      }

      #send-button:hover:not(:disabled) {
        background: var(--theme-color-hover);
        transform: translateY(-1px);
      }

      #send-button:hover:not(:disabled) svg {
        transform: rotate(-45deg) translateX(2px);
      }

      #send-button:active:not(:disabled) {
        transform: scale(0.95);
      }

      #send-button:disabled {
        opacity: 0.5;
        cursor: not-allowed;
        transform: none;
      }

      #send-button.sending {
        animation: rotate 1s linear infinite;
      }

      @keyframes rotate {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
      }

      /* Toast notifications */
      #toast {
        position: absolute;
        bottom: 20px;
        left: 50%;
        transform: translateX(-50%) translateY(100px);
        background: var(--text);
        color: white;
        padding: 12px 20px;
        border-radius: 8px;
        font-size: 14px;
        opacity: 0;
        transition: var(--transition);
        pointer-events: none;
        z-index: 100;
      }

      #toast.show {
        transform: translateX(-50%) translateY(0);
        opacity: 0.95;
      }

      #toast.error {
        background: var(--error);
      }

      #toast.success {
        background: var(--success);
      }

      #toast.warning {
        background: var(--warning);
      }

      /* Responsivo melhorado */
      @media (max-width: 768px) {
        #chatbot-widget {
          bottom: 16px;
          ${config.position}: 16px;
        }
        
        #chatbot-window {
          width: calc(100vw - 32px);
          height: calc(100vh - 120px);
          ${config.position}: -4px;
          bottom: 90px;
          max-width: none;
          max-height: none;
        }
        
        #chatbot-messages {
          padding: 16px;
        }
        
        #chatbot-form {
          padding: 12px 16px;
        }
      }

      /* Estados de foco para acessibilidade */
      #chatbot-widget button:focus-visible {
        outline: 2px solid var(--theme-color);
        outline-offset: 2px;
      }

      /* Suporte para markdown simples */
      .message-bubble strong {
        font-weight: 600;
      }
      
      .message-bubble em {
        font-style: italic;
      }
      
      .message-bubble code {
        background: rgba(0, 0, 0, 0.1);
        padding: 2px 4px;
        border-radius: 4px;
        font-family: 'SF Mono', Monaco, monospace;
        font-size: 13px;
      }
    `;

    document.head.appendChild(style);

    // Estado e variáveis
    let unreadCount = 0;
    let soundEnabled = config.enableSounds;
    let vibrationEnabled = config.enableVibration;

    // Funções utilitárias
    function playSound() {
      if (soundEnabled && notificationSound) {
        notificationSound.play().catch(() => {});
      }
    }

    function vibrate(pattern = [100]) {
      if (vibrationEnabled && 'vibrate' in navigator) {
        navigator.vibrate(pattern);
      }
    }

    function showToast(message, type = 'info', duration = 3000) {
      toast.textContent = message;
      toast.className = 'show ' + type;
      setTimeout(() => {
        toast.className = '';
      }, duration);
    }

    function updateConnectionStatus(status) {
      connectionStatus = status;
      const dot = document.getElementById('status-dot');
      const text = document.getElementById('status-text');
      
      if (status === 'online') {
        dot.className = 'status-dot';
        text.textContent = 'Online';
      } else if (status === 'offline') {
        dot.className = 'status-dot offline';
        text.textContent = 'Offline';
      } else if (status === 'connecting') {
        dot.className = 'status-dot connecting';
        text.textContent = 'Conectando...';
      }
    }

    // Funções principais melhoradas
    function openChat() {
      if (widget.classList.contains("open")) return;

      widget.classList.add("open");
      chatButton.classList.add("open");
      chatButton.setAttribute("aria-expanded", "true");

      chatWindow.style.display = "flex";

      // Reset unread count
      unreadCount = 0;
      document.getElementById('unread-count').style.display = 'none';
      document.getElementById('notification-dot').style.display = 'none';

      // Foco no input após abrir
      setTimeout(() => {
        input.focus();
        vibrate([50]);
      }, 300);

      // Primeira mensagem apenas na primeira abertura
      if (messagesEl.children.length === 0) {
        setTimeout(() => {
          addMessage("bot", config.greeting);
        }, 400);
      }

      // Salvar estado
      if (config.autoSave) {
        localStorage.setItem('chatbot-open', 'true');
      }
    }

    function closeChat() {
      if (!widget.classList.contains("open")) return;

      widget.classList.remove("open");
      chatButton.classList.remove("open");
      chatButton.setAttribute("aria-expanded", "false");

      setTimeout(() => {
        if (!widget.classList.contains("open")) {
          chatWindow.style.display = "none";
        }
      }, 300);

      // Salvar estado
      if (config.autoSave) {
        localStorage.setItem('chatbot-open', 'false');
      }
    }

    function showNotification() {
      const dot = document.getElementById("notification-dot");
      const count = document.getElementById("unread-count");
      
      unreadCount++;
      
      if (!widget.classList.contains("open")) {
        dot.style.display = "block";
        if (unreadCount > 1) {
          count.textContent = unreadCount > 9 ? '9+' : unreadCount;
          count.style.display = "block";
          dot.style.display = "none";
        }
        playSound();
        vibrate([100, 50, 100]);
      }
    }

    function updateScrollButton() {
      const isNearBottom = messagesEl.scrollTop + messagesEl.clientHeight >= messagesEl.scrollHeight - 50;
      scrollToBottom.style.display = isNearBottom ? "none" : "flex";
    }

    function scrollToBottomSmooth() {
      messagesEl.scrollTo({
        top: messagesEl.scrollHeight,
        behavior: 'smooth'
      });
    }

    function autoResize(element) {
      element.style.height = 'auto';
      element.style.height = Math.min(element.scrollHeight, 120) + 'px';
    }

    function updateCharCounter() {
      const length = input.value.length;
      charCounter.textContent = `${length}/1000`;
      
      if (length > 950) {
        charCounter.className = 'error';
      } else if (length > 800) {
        charCounter.className = 'warning';
      } else {
        charCounter.className = '';
      }

      sendButton.disabled = length === 0 || length > 1000 || isTyping;
    }

    function formatTime(date) {
      return date.toLocaleTimeString('pt-BR', {
        hour: '2-digit',
        minute: '2-digit'
      });
    }

    function parseMarkdown(text) {
      return text
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/`(.*?)`/g, '<code>$1</code>');
    }

    function addMessage(type, content, showTime = true, status = 'sent') {
      messageId++;
      const time = new Date();

      const messageEl = document.createElement("div");
      messageEl.className = `message ${type} ${status}`;
      messageEl.setAttribute("data-id", messageId);

      const avatar = document.createElement("div");
      avatar.className = "message-avatar";
      avatar.textContent = type === "user" ? "V" : "C";

      const contentEl = document.createElement("div");
      contentEl.className = "message-content";

      const bubble = document.createElement("div");
      bubble.className = "message-bubble";

      if (config.enableMarkdown && type === "bot") {
        bubble.innerHTML = parseMarkdown(escapeHTML(content));
      } else {
        bubble.textContent = content;
      }

      const timeEl = document.createElement("div");
      timeEl.className = "message-time";
      timeEl.textContent = formatTime(time);
      timeEl.style.display = showTime ? "block" : "none";

      contentEl.appendChild(bubble);
      if (showTime) contentEl.appendChild(timeEl);

      // Adicionar ações para mensagens de erro
      if (status === 'error') {
        const actions = document.createElement("div");
        actions.className = "message-actions";
        
        const retryBtn = document.createElement("button");
        retryBtn.className = "action-button";
        retryBtn.textContent = "Tentar novamente";
        retryBtn.onclick = () => retryMessage(messageEl, content);
        
        actions.appendChild(retryBtn);
        contentEl.appendChild(actions);
      }

      messageEl.appendChild(avatar);
      messageEl.appendChild(contentEl);
      messagesEl.appendChild(messageEl);

      // Adicionar ao histórico
      history.push({
        role: type === "user" ? "user" : "assistant",
        content: content,
        timestamp: time.toISOString()
      });

      // Limitar histórico
      if (history.length > 50) {
        history.shift();
      }

      // Notificar se bot e janela fechada
      if (type === "bot" && !widget.classList.contains("open")) {
        showNotification();
      }

      // Scroll suave para nova mensagem
      setTimeout(() => {
        scrollToBottomSmooth();
        updateScrollButton();
      }, 100);

      return messageEl;
    }

    function addTypingIndicator() {
      const typingEl = document.createElement("div");
      typingEl.className = "message bot";
      typingEl.setAttribute("data-typing", "true");

      const avatar = document.createElement("div");
      avatar.className = "message-avatar";
      avatar.textContent = "C";

      const contentEl = document.createElement("div");
      contentEl.className = "message-content";

      const indicator = document.createElement("div");
      indicator.className = "message-bubble";
      indicator.style.display = "flex";
      indicator.style.alignItems = "center";
      indicator.style.justifyContent = "center";
      indicator.style.minHeight = "32px";
      indicator.innerHTML = `
        <div class="typing-dots">
          <div class="typing-dot"></div>
          <div class="typing-dot"></div>
          <div class="typing-dot"></div>
        </div>
      `;

      contentEl.appendChild(indicator);
      typingEl.appendChild(avatar);
      typingEl.appendChild(contentEl);
      messagesEl.appendChild(typingEl);

      scrollToBottomSmooth();
      return typingEl;
    }

    function removeTypingIndicator() {
      const typing = messagesEl.querySelector('[data-typing="true"]');
      if (typing) typing.remove();
    }

    function retryMessage(messageEl, content) {
      messageEl.remove();
      pendingMessages.push({ role: "user", content: content });
      sendMessages();
    }

    // Event listeners melhorados
    chatButton.addEventListener("click", (e) => {
      e.preventDefault();
      e.stopPropagation();
      if (widget.classList.contains("open")) {
        closeChat();
      } else {
        openChat();
      }
    });

    document.getElementById("chatbot-close").addEventListener("click", (e) => {
      e.preventDefault();
      e.stopPropagation();
      closeChat();
    });

    document.getElementById("chatbot-minimize").addEventListener("click", (e) => {
      e.preventDefault();
      e.stopPropagation();
      closeChat();
    });

    // Toggle de som
    document.getElementById("chatbot-sound").addEventListener("click", (e) => {
      e.preventDefault();
      soundEnabled = !soundEnabled;
      e.currentTarget.innerHTML = svgSoundIcon(soundEnabled);
      e.currentTarget.setAttribute("title", `Som ${soundEnabled ? 'ligado' : 'desligado'}`);
      showToast(soundEnabled ? 'Som ativado' : 'Som desativado', 'info', 2000);
    });

    scrollToBottom.addEventListener("click", scrollToBottomSmooth);

    // Fechar ao clicar fora
    document.addEventListener("click", (e) => {
      if (widget.classList.contains("open") && !widget.contains(e.target)) {
        closeChat();
      }
    });

    // Atalhos de teclado
    document.addEventListener("keydown", (e) => {
      // ESC fecha o chat
      if (e.key === "Escape" && widget.classList.contains("open")) {
        closeChat();
      }
      
      // Alt+C abre o chat
      if (e.altKey && e.key === "c") {
        e.preventDefault();
        if (widget.classList.contains("open")) {
          closeChat();
        } else {
          openChat();
        }
      }
    });

    // Input melhorado
    input.addEventListener("input", () => {
      updateCharCounter();
      autoResize(input);
    });

    // Correção do problema do Enter
    input.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        if (!e.shiftKey) {
          e.preventDefault();
          e.stopPropagation();
          if (!sendButton.disabled) {
            form.requestSubmit();
          }
        }
      }
    });

    // Monitoramento de scroll
    messagesEl.addEventListener("scroll", updateScrollButton);

    // Gerenciamento de mensagens pendentes
    let pendingMessages = [];
    let sendTimeout = null;

    // Correção do evento submit
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      e.stopPropagation();
      
      const message = input.value.trim();
      if (!message || isTyping) return;

      // Adiciona mensagem do usuário
      addMessage("user", message);
      pendingMessages.push({ role: "user", content: message });
      
      // Limpa input
      input.value = "";
      updateCharCounter();
      autoResize(input);
      input.focus();

      // Adiciona indicador de digitação
      if (!messagesEl.querySelector('[data-typing="true"]')) {
        addTypingIndicator();
      }

      // Agrupa mensagens por 2 segundos
      if (sendTimeout) clearTimeout(sendTimeout);
      sendTimeout = setTimeout(sendMessages, 2000);
    });

    async function sendMessages() {
      if (pendingMessages.length === 0) return;
      
      isTyping = true;
      updateCharCounter();
      updateConnectionStatus('connecting');

      try {
        // Junta todas as mensagens
        const allMessages = pendingMessages.map(m => m.content).join('. ');

        const payload = {
          "user_id": "user12343425452324424t534",
          "messages": allMessages.trim()
        };

        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), config.connectionTimeout);

        const response = await fetch(config.endpoint, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
          signal: controller.signal
        });
        
        clearTimeout(timeoutId);

        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();

        removeTypingIndicator();
        addMessage("bot", data.resposta || "Desculpe, não consegui processar sua mensagem.");
        updateConnectionStatus('online');
        retryCount = 0;
        
      } catch (err) {
        console.error('Erro:', err);
        removeTypingIndicator();
        
        if (err.name === 'AbortError') {
          showToast('Tempo limite excedido. Tentando novamente...', 'warning');
        } else {
          updateConnectionStatus('offline');
        }

        // Tentar reconectar
        if (retryCount < 3) {
          retryCount++;
          showToast(`Tentando reconectar... (${retryCount}/3)`, 'warning');
          setTimeout(() => {
            if (pendingMessages.length > 0) {
              addTypingIndicator();
              sendMessages();
            }
          }, 2000 * retryCount);
        } else {
          addMessage("bot", "Desculpe, não foi possível enviar sua mensagem. Por favor, verifique sua conexão e tente novamente.", true, 'error');
          showToast('Erro de conexão', 'error');
          retryCount = 0;
          pendingMessages = [];
        }
      } finally {
        isTyping = false;
        updateCharCounter();
        sendTimeout = null;
        if (retryCount === 0) {
          pendingMessages = [];
        }
      }
    }

    // Monitoramento de inatividade
    setInterval(() => {
      if (Date.now() - lastActivity > 300000) { // 5 minutos
        updateConnectionStatus('offline');
      }
    }, 60000);

    // Atualizar última atividade
    widget.addEventListener('click', () => {
      lastActivity = Date.now();
      if (connectionStatus === 'offline') {
        updateConnectionStatus('online');
      }
    });

    // Inicialização
    updateCharCounter();

    // Restaurar estado se configurado
    if (config.autoSave && localStorage.getItem('chatbot-open') === 'true') {
      setTimeout(openChat, 1000);
    }

    // Funções de ícones SVG
    function svgChatIcon() {
      return `
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/>
        </svg>
      `;
    }

    function svgCloseIcon() {
      return `
        <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <line x1="18" y1="6" x2="6" y2="18"></line>
          <line x1="6" y1="6" x2="18" y2="18"></line>
        </svg>
      `;
    }

    function svgMinimizeIcon() {
      return `
        <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <line x1="5" y1="12" x2="19" y2="12"></line>
        </svg>
      `;
    }

    function svgSendIcon() {
      return `
        <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <line x1="22" y1="2" x2="11" y2="13"></line>
          <polygon points="22,2 15,22 11,13 2,9"></polygon>
        </svg>
      `;
    }

    function svgArrowDownIcon() {
      return `
        <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <line x1="12" y1="5" x2="12" y2="19"></line>
          <polyline points="19,12 12,19 5,12"></polyline>
        </svg>
      `;
    }

    function svgSoundIcon(enabled) {
      if (enabled) {
        return `
          <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <polygon points="11,5 6,9 2,9 2,15 6,15 11,19 11,5"></polygon>
            <path d="M19.07 4.93a10 10 0 0 1 0 14.14"></path>
            <path d="M15.54 8.46a5 5 0 0 1 0 7.07"></path>
          </svg>
        `;
      }
      return `
        <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <polygon points="11,5 6,9 2,9 2,15 6,15 11,19 11,5"></polygon>
          <line x1="23" y1="9" x2="17" y2="15"></line>
          <line x1="17" y1="9" x2="23" y2="15"></line>
        </svg>
      `;
    }

    function escapeHTML(text) {
      const div = document.createElement('div');
      div.textContent = text;
      return div.innerHTML;
    }
  })();

  // Listener para mensagens da extensão
  chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === "toggleChat") {
      const widget = document.getElementById('chatbot-widget');
      const button = document.getElementById('chatbot-button');
      if (widget && button) {
        button.click();
      }
    }
  });
})();
