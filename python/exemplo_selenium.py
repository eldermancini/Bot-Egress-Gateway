"""Exemplo pequeno: copie apenas estas chamadas para um bot autorizado."""
from selenium import webdriver

from egress_proxy import configurar_proxy, verificar_saida

verificar_saida()  # falha antes de abrir o navegador se o gateway estiver incorreto
options = webdriver.ChromeOptions()
configurar_proxy(options)
driver = webdriver.Chrome(options=options)
try:
    driver.get("https://api.ipify.org/")
    print(driver.page_source)
finally:
    driver.quit()

# undetected_chromedriver: use uc.ChromeOptions(), passe-o a configurar_proxy e
# depois execute uc.Chrome(options=options). Para Opera/Opera GX Chromium, use
# options.binary_location antes de configurar_proxy.
