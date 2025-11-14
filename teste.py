import os
import re
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.chrome.options import Options
from yt_dlp import YoutubeDL

# === CONFIGURAÇÕES ===
DOWNLOAD_DIR = "downloads"
COOKIES_FILE = "all_cookies.txt"  # opcional
MAX_VIDEOS = 50  # quantidade máxima de vídeos para baixar

# === FUNÇÕES AUXILIARES ===
def safe_filename(name, max_len=180):
    """Remove caracteres inválidos e limita tamanho."""
    name = re.sub(r'[\\/*?:"<>|]', '', name)
    name = re.sub(r'\s+', ' ', name).strip()
    return name[:max_len].rstrip()

def abrir_navegador(url_inicial):
    """Abre o Chrome configurado e acessa o link inicial."""
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-notifications")
    # chrome_options.add_argument("--headless")  # opcional
    driver = webdriver.Chrome(options=chrome_options)
    driver.get(url_inicial)
    return driver

def obter_link_watch(driver):
    """Converte link de Shorts para formato /watch?v= (yt-dlp entende melhor)."""
    url = driver.current_url
    if "shorts/" in url:
        url = url.replace("shorts/", "watch?v=")
    return url

def esperar_video_carregar(driver, timeout=10):
    """Aguarda até que o título da página apareça."""
    try:
        WebDriverWait(driver, timeout).until(lambda d: d.title and "YouTube" in d.title)
        return True
    except TimeoutException:
        return False

def clicar_proximo(driver):
    """Tenta avançar para o próximo vídeo (Shorts) via tecla ou botão."""
    try:
        # tecla seta para direita
        body = driver.find_element(By.TAG_NAME, "body")
        body.send_keys("\ue014")
        time.sleep(2)
        return True
    except Exception:
        pass

    # caso falhe, tenta botão
    try:
        btn = WebDriverWait(driver, 3).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[aria-label*="Próximo"]'))
        )
        btn.click()
        time.sleep(2)
        return True
    except Exception:
        return False

def baixar_video_yt(url, titulo_sugerido):
    """Baixa um vídeo do YouTube com yt-dlp."""
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)
    nome_base = safe_filename(titulo_sugerido or "video")
    caminho_saida = os.path.join(DOWNLOAD_DIR, nome_base + ".mp4")

    ydl_opts = {
        "format": "bestvideo+bestaudio/best",
        "merge_output_format": "mp4",
        "outtmpl": caminho_saida,
        "quiet": False,
        "noprogress": True,
        "ignoreerrors": True,
        "geo_bypass": True,
    }

    if os.path.exists(COOKIES_FILE):
        ydl_opts["cookiefile"] = COOKIES_FILE

    try:
        with YoutubeDL(ydl_opts) as ydl:
            print(f"\n🎬 Extraindo informações: {url}")
            info = ydl.extract_info(url, download=False)

            if not info:
                print("❌ Não foi possível extrair informações.")
                return False

            title = info.get("title") or nome_base
            print(f"📌 Título detectado: {title}")
            print("⬇️ Baixando vídeo...")
            ydl.download([url])
        print(f"✅ Concluído: {caminho_saida}")
        return True

    except Exception as e:
        print(f"❌ Erro no download: {e}")
        return False

# === EXECUÇÃO PRINCIPAL ===
if __name__ == "__main__":
    start_url = "https://www.youtube.com/shorts/I9FxdgbJFl4"

    driver = abrir_navegador(start_url)
    print("🌐 Navegador iniciado.")

    try:
        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    except TimeoutException:
        print("⚠️ Página demorou a carregar.")

    for i in range(1, MAX_VIDEOS + 1):
        try:
            if not esperar_video_carregar(driver, 8):
                print("⏱️ Timeout aguardando vídeo.")
                continue

            url = obter_link_watch(driver)
            titulo = driver.title or f"video_{i}"
            print(f"\n[{i}] 🔗 {url}")
            print(f"[{i}] 🏷️ {titulo}")

            baixar_video_yt(url, titulo)
            print(f"➡️ Avançando para o próximo vídeo...\n")
            if not clicar_proximo(driver):
                print("⚠️ Não conseguiu avançar, tentando novamente...")
                time.sleep(2)
                clicar_proximo(driver)

        except KeyboardInterrupt:
            print("\n🛑 Interrompido pelo usuário.")
            break
        except Exception as e:
            print(f"⚠️ Erro inesperado: {e}")
            time.sleep(3)

    print("\n✅ Finalizado. Fechando navegador...")
    driver.quit()
