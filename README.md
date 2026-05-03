# 🤖 Bot de Figurinhas para WhatsApp

Este é um projeto pessoal que criei para automatizar a criação e o envio de figurinhas no WhatsApp.
Ele monitora uma pasta específica, converte imagens (JPG, PNG, GIF) para WebP (o formato nativo das figurinhas do WhatsApp) mantendo a transparência, e envia automaticamente para um contato ou grupo usando a API do WhatsApp Web.

## 🛠️ Tecnologias Utilizadas

- **Python**
- **WPP_Whatsapp**: Biblioteca para interação com o WhatsApp Web via Playwright.
- **Playwright**: Para automação de browser (usando Firefox neste projeto).
- **FFmpeg**: Poderosa ferramenta de linha de comando para conversão e redimensionamento das imagens.
- **python-dotenv**: Para gerenciamento de variáveis de ambiente.

## ✨ Funcionalidades

- Monitoramento contínuo de uma pasta (`imgs/`).
- Conversão automática de imagens para formato `.webp` com redimensionamento correto (512x512) e preservação de transparência.
- Envio automático via WhatsApp Web.
- Organização das imagens processadas (movendo-as para uma subpasta após o envio).
- Retentativas e fallback de conversão.

## 🚀 Como usar

### Pré-requisitos

1. **Python 3.8+**
2. **FFmpeg** instalado no seu sistema.
   - Linux (Ubuntu/Debian): `sudo apt install ffmpeg`
   - Linux (Arch): `sudo pacman -S ffmpeg`
   - Windows/Mac: Baixe pelo site oficial ou use gerenciadores de pacote (brew, choco).
3. **Firefox** (pois o projeto usa o canal do Firefox via Playwright).

### Instalação

1. Clone este repositório:

   ```bash
   git clone https://github.com/SEU_USUARIO/NOME_DO_REPOSITORIO.git
   cd NOME_DO_REPOSITORIO
   ```

2. Crie um ambiente virtual (opcional, mas recomendado):

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # No Linux/Mac
   # .venv\Scripts\activate   # No Windows
   ```

3. Instale as dependências Python:

   ```bash
   pip install -r requirements.txt
   ```

4. Instale o navegador do Playwright (Firefox):

   ```bash
   python -m playwright install firefox
   ```

### Configuração

1. Copie o arquivo de exemplo `.env.example` para `.env`:

   ```bash
   cp .env.example .env
   ```

2. Edite o arquivo `.env` e configure o número de destino:

   ```env
   # Para números brasileiros, geralmente o formato é 55 + DDD + 9 + os 8 dígitos:
   NUMERO_DESTINO="5511999999999@c.us"
   # Para grupos, utilize a formatação de grupo: ID_DO_GRUPO@g.us
   ```

   Você também pode personalizar:

   ```env
   # Pasta monitorada
   PASTA_ORIGEM="imgs"
   # Reenviar os arquivos já existentes ao iniciar
   REENVIAR_EXISTENTES="true"
   # Mover arquivo após envio bem-sucedido
   MOVER_APOS_ENVIO="true"
   # Intervalo entre verificações (segundos)
   INTERVALO_VERIFICACAO="3"
   ```

### Execução

1. Crie uma pasta chamada `imgs` na raiz do projeto (se não existir).
2. Execute o script:

   ```bash
   python script-fig.py
   ```

3. O script irá iniciar um navegador controlado pelo Playwright.
4. **Escaneie o QR Code** com o seu WhatsApp.
5. Coloque suas imagens (JPG, PNG, GIF) dentro da pasta `imgs/`. O bot detectará, fará a conversão e enviará automaticamente!

## 🔒 Aviso de Segurança

Este projeto interage com a API do WhatsApp de forma não oficial. O uso abusivo (como spam) pode resultar no banimento da sua conta do WhatsApp. Use com moderação e responsabilidade.
