import os
import time
import shutil
import subprocess  # Para converter imagem para WebP
from WPP_Whatsapp import Create
from dotenv import load_dotenv

load_dotenv()

# Some environments set PLAYWRIGHT_BROWSERS_PATH to a tmp dir that gets cleaned,
# which makes Playwright fail to find the downloaded browsers.
os.environ["PLAYWRIGHT_BROWSERS_PATH"] = os.path.expanduser("~/.cache/ms-playwright")

# --- Configurações Iniciais ---
NUMERO_DESTINO = os.getenv("NUMERO_DESTINO")  # Lido do arquivo .env
# Para grupos, use algo como: "SEU_ID_DO_GRUPO@g.us"
PASTA_ORIGEM = "imgs"  # Pasta onde você vai colocar as imagens
EXTENSOES_CONVERSAO = (".jpg", ".jpeg", ".png", ".gif")
EXTENSOES_PERMITIDAS = EXTENSOES_CONVERSAO + (".webp",)
REENVIAR_EXISTENTES = True  # Reenvia arquivos ja na pasta ao iniciar
if not NUMERO_DESTINO:
    raise ValueError("NUMERO_DESTINO nao definido. Configure no arquivo .env")

DESTINO_RESOLVIDO = NUMERO_DESTINO


# --- Função para Converter Imagem para WebP (o formato de figurinha do WhatsApp)---
def converter_para_webp(caminho_imagem):
    """Converte uma imagem para WebP 512x512 e retorna o caminho do arquivo WebP"""
    nome_arquivo_sem_extensao = os.path.splitext(os.path.basename(caminho_imagem))[0]
    caminho_webp = os.path.join(PASTA_ORIGEM, f"{nome_arquivo_sem_extensao}.webp")

    # Comando do FFmpeg para redimensionar e converter para WebP
    comando = [
        "ffmpeg",
        "-i",
        caminho_imagem,
        "-vf",
        "scale=512:512:force_original_aspect_ratio=1,"
        "pad=512:512:(ow-iw)/2:(oh-ih)/2:color=0x00000000,"
        "format=rgba",
        "-pix_fmt",
        "yuva420p",
        "-q:v",
        "80",  # Qualidade (0 a 100)
        "-loop",
        "0",  # Loop infinito para figurinhas animadas (GIF)
        "-y",  # Sobrescrever se existir
        caminho_webp,
    ]

    try:
        subprocess.run(comando, check=True, capture_output=True)
        print(f"✅ Convertido: {os.path.basename(caminho_imagem)} -> {caminho_webp}")
        return caminho_webp
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro na conversão de {caminho_imagem}: {e.stderr.decode()}")
        return None


# --- Função para Enviar a Figurinha usando a API do WPP_Whatsapp---
def enviar_figurinha(arquivo_webp):
    """Envia o arquivo WebP como figurinha"""
    try:
        # Usa o método nativo da biblioteca para enviar a figurinha
        destino = DESTINO_RESOLVIDO or NUMERO_DESTINO
        resultado = client.sendImageAsSticker(destino, arquivo_webp)
        if resultado:
            print(f"🚀 Figurinha '{os.path.basename(arquivo_webp)}' enviada!")
            return True
        else:
            print(f"⚠️ Falha ao enviar '{arquivo_webp}'. Resultado da API: {resultado}")
            return False
    except Exception as e:
        print(f"❌ Erro ao enviar figurinha: {e}")
        return False


def preparar_destino():
    """Tenta validar e abrir o chat do destino"""
    global DESTINO_RESOLVIDO

    def extrair_destino(info):
        if not isinstance(info, dict):
            return None
        for key in ("lid", "id", "wid"):
            value = info.get(key)
            if isinstance(value, dict):
                serialized = value.get("_serialized") or value.get("serialized")
                if serialized:
                    return serialized
            elif isinstance(value, str) and value:
                return value
        return None

    try:
        status = client.checkNumberStatus(NUMERO_DESTINO)
        if isinstance(status, dict) and status.get("numberExists") is False:
            print("⚠️ Numero nao existe no WhatsApp: verifique o formato.")
        destino_status = extrair_destino(status) or extrair_destino(status.get("result", {}))
        if destino_status:
            DESTINO_RESOLVIDO = destino_status
    except Exception as e:
        print(f"⚠️ Nao foi possivel validar o numero: {e}")

    try:
        contato = client.getContact(NUMERO_DESTINO)
        destino_contato = extrair_destino(contato)
        if destino_contato:
            DESTINO_RESOLVIDO = destino_contato
    except Exception as e:
        print(f"⚠️ Nao foi possivel carregar o contato: {e}")

    try:
        client.openChat(DESTINO_RESOLVIDO)
    except Exception as e:
        print(f"⚠️ Nao foi possivel abrir o chat: {e}")


# --- Função Principal que Monitora a Pasta e Processa as Imagens---
def processar_imagens():
    """Verifica a pasta, converte e envia novas imagens"""
    arquivos_processados = set()
    processar_todos = REENVIAR_EXISTENTES

    while True:
        # Lista todos os arquivos na pasta
        for arquivo in os.listdir(PASTA_ORIGEM):
            caminho_completo = os.path.join(PASTA_ORIGEM, arquivo)

            # Verifica se é um arquivo (e não uma pasta) e se é um formato suportado
            if os.path.isfile(caminho_completo) and not arquivo.startswith("."):
                extensao = os.path.splitext(arquivo)[1].lower()
                if extensao in EXTENSOES_PERMITIDAS:
                    if not processar_todos and caminho_completo in arquivos_processados:
                        continue

                    if caminho_completo not in arquivos_processados:
                        print(f"\n🖼️ Nova imagem detectada: {arquivo}")

                    if extensao == ".webp":
                        base_nome = os.path.splitext(arquivo)[0]
                        if any(
                            os.path.exists(os.path.join(PASTA_ORIGEM, base_nome + ext))
                            for ext in EXTENSOES_CONVERSAO
                        ):
                            continue
                        arquivo_webp = caminho_completo
                    else:
                        # Converte a imagem
                        arquivo_webp = converter_para_webp(caminho_completo)

                    if arquivo_webp and os.path.exists(arquivo_webp):
                        # Envia a figurinha
                        enviado = enviar_figurinha(arquivo_webp)

                        if enviado:
                            arquivos_processados.add(caminho_completo)
                            arquivos_processados.add(arquivo_webp)

                            # (Opcional) Move a imagem para uma subpasta 'processadas'
                            pasta_processadas = os.path.join(
                                PASTA_ORIGEM, "processadas"
                            )
                            os.makedirs(pasta_processadas, exist_ok=True)

                            if caminho_completo != arquivo_webp:
                                shutil.move(
                                    arquivo_webp,
                                    os.path.join(
                                        pasta_processadas,
                                        os.path.basename(arquivo_webp),
                                    ),
                                )

                            shutil.move(
                                caminho_completo,
                                os.path.join(pasta_processadas, arquivo),
                            )
                            print(f"📁 Original movido para: {pasta_processadas}")
                        else:
                            print(f"⚠️ Envio falhou, mantendo arquivo em: {PASTA_ORIGEM}")
                    else:
                        print(f"⚠️ Falha na conversão de: {arquivo}")
                else:
                    print(f"⚠️ Formato não suportado: {arquivo}")
        processar_todos = False
        time.sleep(3)  # Aguarda 3 segundos antes de verificar novamente


# --- Inicialização do Bot e Conexão com o WhatsApp Web---
if __name__ == "__main__":
    print("🤖 Inicializando o Bot de Figurinhas...")
    print(
        "Por favor, escaneie o QR Code que aparecerá a seguir para conectar seu WhatsApp."
    )

    # Cria e inicia o cliente WhatsApp
    # For Firefox, don't set a Chromium channel (e.g. "chrome").
    creator = Create(session="sessao_bot_figurinhas", browser="firefox", channel=None)
    client = creator.start()

    # Aguarda até que a conexão seja estabelecida
    while creator.state != "CONNECTED":
        time.sleep(1)

    print("✅ Conexão estabelecida com sucesso!")
    print(f"💬 Enviando figurinhas para: {NUMERO_DESTINO}")
    print(f'📂 Coloque suas imagens na pasta: "{PASTA_ORIGEM}"')
    print("⏳ Monitorando a pasta... (pressione Ctrl+C para parar)")

    preparar_destino()

    # Inicia o loop principal de monitoramento
    try:
        processar_imagens()
    except KeyboardInterrupt:
        print("\n🛑 Bot encerrado manualmente.")
