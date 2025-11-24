# Digital Stylist Chat - Extensão do Navegador

Widget de chat que pode ser injetado em qualquer página web.

## 📦 Instalação

### Chrome/Edge/Brave

1. Baixe a pasta `chatbot-extension`
2. Abra `chrome://extensions/` (ou `edge://extensions/`)
3. Ative o "Modo do desenvolvedor" no canto superior direito
4. Clique em "Carregar sem compactação"
5. Selecione a pasta `chatbot-extension`

### Ícones (Opcional)

A extensão precisa de ícones. Você pode:
- Criar ícones simples nos tamanhos 16x16, 48x48 e 128x128 pixels
- Ou remover as linhas de "icons" do manifest.json

## 🚀 Como Usar

1. Após instalar, clique no ícone da extensão na barra de ferramentas
2. Ou use o atalho **Alt+C** para abrir/fechar o chat
3. O widget aparecerá no canto direito da página

## ⚙️ Configuração

### Backend Local

Certifique-se de que seu backend está rodando em:
```
http://127.0.0.1:8000/api/chat
```

### Personalização

Edite o arquivo `content.js` na linha onde está `window.ChatbotWidgetConfig`:

```javascript
window.ChatbotWidgetConfig = {
  endpoint: "http://127.0.0.1:8000/api/chat", // URL do seu backend
  title: "Fale com a gente",
  themeColor: "#e5dfd2",
  position: "right", // ou "left"
  greeting: "Oie! Eu sou sua Digital Stylist...",
  enableSounds: true,
  enableVibration: true
};
```

## 🔧 CORS (Importante!)

Como o backend está em localhost, você precisa permitir CORS. Adicione no seu backend FastAPI:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, especifique os domínios
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 🎨 Recursos

- ✅ Funciona em qualquer site
- ✅ Modo escuro/claro automático
- ✅ Notificações sonoras e visuais
- ✅ Suporte a markdown
- ✅ Responsivo para mobile
- ✅ Atalhos de teclado (Alt+C, ESC)
- ✅ Contador de caracteres
- ✅ Indicador de digitação
- ✅ Reconexão automática

## 🐛 Troubleshooting

**Chat não aparece:**
- Verifique o console do navegador (F12)
- Confirme que a extensão está ativa
- Recarregue a página

**Erro de conexão:**
- Verifique se o backend está rodando
- Confirme a URL do endpoint
- Verifique as configurações de CORS

**Ícones faltando:**
- Crie ícones PNG nos tamanhos especificados
- Ou remova a seção "icons" do manifest.json

## 📝 Notas

- A extensão não coleta dados
- Tudo roda localmente
- Ideal para desenvolvimento e testes
