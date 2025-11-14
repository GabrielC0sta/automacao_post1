from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import NoSuchElementException, ElementNotInteractableException
from selenium.webdriver.common.by import By
import time 
from yt_dlp import YoutubeDL

def abrirNav(linkVideo):
    driver = webdriver.Chrome()
    driver.get(linkVideo)
    driver.implicitly_wait(3)
    return driver

def proximoVideo(driver):
    button = driver.find_element(By.CSS_SELECTOR, 'button[aria-label="Próximo vídeo"]')
    button.click()
    time.sleep(2)
    
    LinkPag = driver.current_url
    print("🔗 Link:", LinkPag)
    title = driver.title
    print("🎬 Título:", title)
    return LinkPag, title

def baixar_video(LinkPag, title):
    cookies_file = 'all_cookies.txt'  # ← usa o arquivo correto de cookies

    ydl_opts = {
        'format': 'bestvideo+bestaudio/best',
        'outtmpl': f'{title}.mp4',
        'merge_output_format': 'mp4',
        'cookies': cookies_file,  # ← usa cookies salvos do arquivo
        'geo_bypass': True,
        'ignoreerrors': True,
        'progress_hooks': [
            lambda d: print(f"⬇️ {d['_percent_str']} ETA: {d.get('_eta_str', '')}", end='\r')
            if d['status'] == 'downloading' else None
        ]
    }

    with YoutubeDL(ydl_opts) as ydl:
        if "shorts/" in LinkPag:
            LinkPag1 = LinkPag.replace("shorts/", "watch?v=")
        ydl.download([LinkPag1])

# --- Execução principal ---
driver = abrirNav("https://www.youtube.com/shorts")

while True:
    LinkPag, title = proximoVideo(driver)
    baixar_video(LinkPag, title)
