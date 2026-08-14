# Instalação no Windows

## O que será alterado

Nesta fase, apenas será aberto um processo `ssh.exe` local e um arquivo de log/PID dentro do projeto. Nenhuma rota, firewall ou configuração global de proxy do Windows é alterada. A porta `1080` fica em `127.0.0.1`, acessível somente pela própria máquina.

1. Instale/verifique o cliente OpenSSH: `Get-Command ssh.exe`.
2. Crie uma chave, se ainda não possuir uma: `ssh-keygen -t ed25519 -f "$env:USERPROFILE\.ssh\oracle_egress_ed25519"`.
3. Cadastre a chave pública na Oracle por um método já seguro e teste duas sessões SSH por chave.
4. Crie `.env` a partir de `.env.example`; não versione-o.
5. No diretório do projeto, execute `powershell -ExecutionPolicy Bypass -File .\windows\iniciar_tunel.ps1`.
6. Em outro terminal, execute `powershell -ExecutionPolicy Bypass -File .\windows\verificar_tunel.ps1`.

O supervisor não inicia uma segunda instância e não substitui um processo que já esteja escutando `127.0.0.1:1080`. Erros ficam em `windows/logs/ssh-tunnel.log`, sem chave ou senha.

## Inicialização no logon

Após testar manualmente, abra o PowerShell **como Administrador** e execute:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\windows\instalar_tarefa.ps1
```

Isso registra uma tarefa `Bot Egress SSH Tunnel` para o usuário atual, acionada no logon e com execução limitada. Caso o PowerShell informe acesso negado, confirme que a janela mostra `Administrador` no título e que o serviço Agendador de Tarefas está em execução:

```powershell
Get-Service Schedule
Start-Service Schedule
```

Use `windows\parar_tunel.ps1` para encerrar. Para reiniciar, pare e inicie novamente. Para remover a automação, também em PowerShell administrador: `.\windows\instalar_tarefa.ps1 -Remover`.
