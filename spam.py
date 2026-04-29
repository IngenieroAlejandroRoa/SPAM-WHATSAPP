from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
import time

CONTACTO = "Mama"
MENSAJE = "Mensaje de prueba"
REPETICIONES = 1
INTERVALO = 0  # segundos

# --- Setup Chrome ---
options = Options()
options.add_argument("--start-maximized")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
# Perfil persistente para no escanear QR cada vez (opcional)
options.add_argument("--user-data-dir=/tmp/selenium-profile-test")

driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 60)

SEARCH_XPATH = '//input[@placeholder="Search or start a new chat"]'
CONTACT_XPATH = f'//span[@title="{CONTACTO}"]'
MESSAGE_XPATH = '//div[@contenteditable="true"]'

# --- Helpers robustos ---
def find_clickable(xpath, timeout=30):
    return WebDriverWait(driver, timeout).until(
        EC.element_to_be_clickable((By.XPATH, xpath))
    )

def safe_click(xpath, intentos=4):
    for _ in range(intentos):
        try:
            el = find_clickable(xpath)
            el.click()
            return True
        except StaleElementReferenceException:
            time.sleep(1)
    return False

def safe_type(xpath, texto, intentos=4, clear=False):
    for _ in range(intentos):
        try:
            el = find_clickable(xpath)
            el.click()
            if clear:
                try:
                    el.clear()
                except Exception:
                    pass
            el.send_keys(texto)
            return True
        except StaleElementReferenceException:
            time.sleep(1)
    return False

def enviar_mensaje(texto, intentos=5):
    for _ in range(intentos):
        try:
            box = find_clickable(MESSAGE_XPATH)
            box.click()
            box.send_keys(texto)
            box.send_keys(Keys.ENTER)
            return True
        except StaleElementReferenceException:
            time.sleep(1)
    return False

# --- Flujo ---
try:
    driver.get("https://web.whatsapp.com")

    input("Escanea el QR (si hace falta) y espera a ver tus chats. Luego ENTER...")

    # Buscar contacto (usar input actual de WA)
    if not safe_type(SEARCH_XPATH, CONTACTO):
        raise Exception("No se pudo escribir en la caja de búsqueda")

    time.sleep(2)

    # Seleccionar contacto
    if not safe_click(CONTACT_XPATH):
        raise Exception(f"No se pudo abrir el chat de {CONTACTO}")

    time.sleep(1)

    # Enviar mensajes (rebusca la caja en cada iteración)
    for i in range(REPETICIONES):
        ok = enviar_mensaje(MENSAJE)
        if ok:
            print(f"Mensaje {i+1} enviado")
        else:
            print(f"Fallo al enviar mensaje {i+1}")
        time.sleep(INTERVALO)

    print("Proceso terminado.")

except TimeoutException as e:
    print("Timeout esperando elementos:", repr(e))
except Exception as e:
    print("Error:", repr(e))
finally:
    input("ENTER para cerrar...")
    driver.quit()