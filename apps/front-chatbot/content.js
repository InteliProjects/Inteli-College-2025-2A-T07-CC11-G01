// content.js
(() => {
  const iframe = document.createElement('iframe');
  iframe.src = chrome.runtime.getURL('chatbot.html');
  iframe.style.position = 'fixed';
  iframe.style.bottom = '0';
  iframe.style.right = '0';
  iframe.style.width = '0';
  iframe.style.height = '0';
  iframe.style.border = 'none';
  iframe.style.zIndex = '2147483647';
  iframe.allow = 'microphone; clipboard-read; clipboard-write';
  document.body.appendChild(iframe);

  // Ajusta o tamanho do iframe automaticamente quando o widget abrir
  window.addEventListener('message', (event) => {
    if (event.data?.type === 'resizeChatbot') {
      iframe.style.width = event.data.width;
      iframe.style.height = event.data.height;
    }
  });
})();
