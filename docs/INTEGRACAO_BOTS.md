# Integração nos bots

Instale as dependências no ambiente do bot: `pip install -r requirements.txt`. Copie `.env.example` para uma localização segura, complete-o e execute o bot a partir dessa localização, ou informe o caminho com `carregar_configuracao("C:/caminho/.env")`.

## Selenium, Chrome, Opera e Opera GX

```python
from egress_proxy import configurar_proxy, verificar_saida

verificar_saida()
options = webdriver.ChromeOptions()  # ou uc.ChromeOptions()
# Para Opera/GX: options.binary_location = r"C:\\...\\opera.exe"
configurar_proxy(options)
driver = webdriver.Chrome(options=options)  # ou uc.Chrome(options=options)
```

Chromium recebe `socks5://` (o formato que entende), regras que evitam resolução local e `--disable-quic`. Para `requests`, use `socks5h://`, que delega o DNS ao SOCKS:

```python
from egress_proxy import SessaoSegura

http = SessaoSegura()  # valida a saída antes de cada chamada
response = http.get("https://site-autorizado.example/dados", timeout=20)
```

Não use `requests.get(...)` diretamente nem configure fallback. Antes de uma nova etapa longa em Selenium, chame `verificar_saida()` novamente: uma sessão de navegador já aberta não pode ser interrompida retroativamente pelo módulo caso o túnel caia.

## Ritmo e bloqueios

Use `DomainRateLimiter` com intervalo conservador e uma quantidade baixa de workers. Ao receber 403, 429, CAPTCHA, página de espera ou Cloudflare, pause, registre domínio e tipo, aplique espera progressiva somente quando apropriado e solicite intervenção. Não altere IP para continuar.
