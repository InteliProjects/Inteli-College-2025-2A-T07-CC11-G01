#!/usr/bin/env python3
"""
Script para iniciar todos os serviços do chatbot simultaneamente.

Inicia na ordem:
1. Classificador NLU (porta 9000)
2. Gerador de Texto LLM (porta 9001)
3. API Principal (porta 8000)

Uso:
    python run_all.py

Para parar:
    Ctrl+C (fecha todos os processos)
"""

import subprocess
import sys
import time
import signal
import os
import psutil
import requests
import threading
from typing import List

# ============================================================
# CONFIGURAÇÕES
# ============================================================

SERVICES = [
    {
        "name": "Classificador NLU",
        "command": ["uvicorn", "classify:app", "--host", "127.0.0.1", "--port", "9000", "--reload"],
        "color": "\033[92m",  # Verde
        "port": 9000,
        "health_check_url": "http://127.0.0.1:9000/docs",
        "max_wait_time": 30,  # segundos
    },
    {
        "name": "Gerador LLM",
        "command": ["uvicorn", "text_generator:app", "--host", "127.0.0.1", "--port", "9001"],
        "color": "\033[93m",  # Amarelo
        "port": 9001,
        "health_check_url": "http://127.0.0.1:9001/docs",
        "max_wait_time": 3600,
    },
    {
        "name": "API Principal",
        "command": ["uvicorn", "app.main:app", "--reload", "--port", "8000"],
        "color": "\033[94m",  # Azul
        "port": 8000,
        "health_check_url": "http://127.0.0.1:8000/docs",
        "max_wait_time": 30,
    },
]

RESET_COLOR = "\033[0m"
BOLD = "\033[1m"

# ============================================================
# GERENCIAMENTO DE PROCESSOS
# ============================================================

processes: List[subprocess.Popen] = []


def print_colored(message: str, color: str = "", bold: bool = False):
    """Imprime mensagem colorida."""
    prefix = f"{BOLD if bold else ''}{color}"
    print(f"{prefix}{message}{RESET_COLOR}")


def kill_process_on_port(port: int) -> bool:
    """
    Encerra processos que estão usando uma porta específica.
    
    Args:
        port: Número da porta
    
    Returns:
        bool: True se algum processo foi encerrado
    """
    killed = False
    
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            connections = proc.connections()
            for conn in connections:
                if hasattr(conn, 'laddr') and conn.laddr.port == port:
                    print_colored(f"  → Encerrando processo {proc.info['name']} (PID: {proc.info['pid']}) na porta {port}", "\033[93m")
                    proc.terminate()
                    try:
                        proc.wait(timeout=3)
                    except psutil.TimeoutExpired:
                        proc.kill()
                    killed = True
                    time.sleep(0.5)
                    break
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess, AttributeError):
            pass
    
    return killed


def clean_ports():
    """Limpa todas as portas que serão usadas pelos serviços."""
    print_colored("\n[LIMPEZA] Verificando e liberando portas...", "\033[96m", bold=True)
    
    ports_to_clean = [service["port"] for service in SERVICES]
    any_killed = False
    
    for port in ports_to_clean:
        if kill_process_on_port(port):
            any_killed = True
    
    if any_killed:
        print_colored("  ✓ Portas liberadas com sucesso", "\033[92m")
        time.sleep(1)
    else:
        print_colored("  ✓ Todas as portas já estavam livres", "\033[92m")
    
    print()


def wait_for_service(service: dict) -> bool:
    """Aguarda até que o serviço esteja respondendo."""
    name = service["name"]
    url = service["health_check_url"]
    max_wait = service["max_wait_time"]
    color = service["color"]
    
    print_colored(f"\n⏳ Aguardando {name} ficar pronto...", color)
    
    start_time = time.time()
    dots = 0
    
    while time.time() - start_time < max_wait:
        try:
            response = requests.get(url, timeout=2)
            if response.status_code == 200:
                elapsed = time.time() - start_time
                print_colored(f"  ✓ {name} está pronto! ({elapsed:.1f}s)\n", "\033[92m")
                return True
        except requests.exceptions.RequestException:
            pass
        
        dots = (dots + 1) % 4
        print(f"  {'.' * dots}{' ' * (3 - dots)}", end="\r", flush=True)
        time.sleep(0.5)
    
    print_colored(f"  ✗ Timeout aguardando {name}", "\033[91m")
    return False


def stream_output(process: subprocess.Popen, service_name: str, color: str):
    """Lê continuamente o stdout do processo e imprime no terminal."""
    for line in process.stdout:
        if line.strip():
            print_colored(f"[{service_name}] {line.strip()}", color)
    process.stdout.close()


def start_service(service: dict) -> subprocess.Popen:
    """Inicia um serviço e exibe seu output em tempo real."""
    name = service["name"]
    command = service["command"]
    color = service["color"]
    
    print_colored(f"\n{'='*60}", color, bold=True)
    print_colored(f"[INICIANDO] {name}", color, bold=True)
    print_colored(f"Comando: {' '.join(command)}", color)
    print_colored(f"{'='*60}\n", color, bold=True)
    
    try:
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            bufsize=1,
            text=True
        )

        # Thread para exibir logs do processo
        threading.Thread(
            target=stream_output,
            args=(process, name, color),
            daemon=True
        ).start()

        return process
    
    except FileNotFoundError:
        print_colored(f"\n[ERRO] Comando não encontrado: {command[0]}", "\033[91m", bold=True)
        print_colored(f"Certifique-se de que o uvicorn está instalado:", "\033[91m")
        print_colored(f"  pip install uvicorn\n", "\033[91m")
        sys.exit(1)
    
    except Exception as e:
        print_colored(f"\n[ERRO] Falha ao iniciar {name}: {e}\n", "\033[91m", bold=True)
        sys.exit(1)


def cleanup():
    """Encerra todos os processos de forma limpa."""
    print_colored(f"\n\n{'='*60}", "\033[91m", bold=True)
    print_colored("[ENCERRANDO] Parando todos os serviços...", "\033[91m", bold=True)
    print_colored(f"{'='*60}\n", "\033[91m", bold=True)
    
    for i in range(len(processes) - 1, -1, -1):
        process = processes[i]
        if process and process.poll() is None:
            service_name = SERVICES[i]["name"]
            print_colored(f"  → Parando {service_name}...", "\033[91m")
            
            try:
                process.terminate()
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                print_colored(f"  ⚠ {service_name} não respondeu. Forçando encerramento...", "\033[91m")
                process.kill()
    
    print_colored("\n✓ Todos os serviços foram encerrados.\n", "\033[92m", bold=True)


def signal_handler(sig, frame):
    """Handler para Ctrl+C."""
    cleanup()
    sys.exit(0)


# ============================================================
# VALIDAÇÕES PRÉ-EXECUÇÃO
# ============================================================

def check_requirements():
    """Valida que requisitos básicos estão satisfeitos."""
    errors = []
    
    required_files = ["app/main.py", "classify.py", "text_generator.py"]
    for file in required_files:
        if not os.path.exists(file):
            errors.append(f"Arquivo não encontrado: {file}")
    
    try:
        subprocess.run(["uvicorn", "--version"], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        errors.append("uvicorn não está instalado. Execute: pip install uvicorn")
    
    try:
        import psutil
    except ImportError:
        errors.append("psutil não está instalado. Execute: pip install psutil")
    
    try:
        import requests
    except ImportError:
        errors.append("requests não está instalado. Execute: pip install requests")
    
    if errors:
        print_colored("\n[ERRO] Problemas encontrados:\n", "\033[91m", bold=True)
        for error in errors:
            print_colored(f"  ✗ {error}", "\033[91m")
        print_colored("\nCorrija os problemas acima antes de continuar.\n", "\033[91m")
        sys.exit(1)


# ============================================================
# FUNÇÃO PRINCIPAL
# ============================================================

def main():
    """Função principal."""
    print_colored("\n" + "="*60, "\033[96m", bold=True)
    print_colored("  🤖 CHATBOT B.IA - CURADOBIA", "\033[96m", bold=True)
    print_colored("  Iniciando serviços em sequência...", "\033[96m", bold=True)
    print_colored("="*60 + "\n", "\033[96m", bold=True)
    
    print_colored("[1/3] Verificando requisitos...", "\033[96m")
    check_requirements()
    print_colored("  ✓ Requisitos OK\n", "\033[92m")
    
    print_colored("[2/3] Limpando portas...", "\033[96m")
    clean_ports()
    print_colored("  ✓ Portas limpas\n", "\033[92m")
    
    print_colored("[3/3] Iniciando serviços sequencialmente...\n", "\033[96m")
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        for i, service in enumerate(SERVICES):
            print_colored(f"\n[{i+1}/{len(SERVICES)}] Iniciando {service['name']}...", "\033[96m", bold=True)
            
            process = start_service(service)
            processes.append(process)
            
            time.sleep(2)
            if process.poll() is not None:
                print_colored(f"\n[ERRO] {service['name']} falhou ao iniciar!", "\033[91m", bold=True)
                output = process.stdout.read() if process.stdout else ""
                if output:
                    print_colored(f"Output:\n{output}", "\033[91m")
                cleanup()
                sys.exit(1)
            
            if not wait_for_service(service):
                print_colored(f"\n[ERRO] {service['name']} não ficou pronto a tempo!", "\033[91m", bold=True)
                cleanup()
                sys.exit(1)
        
        print_colored("\n" + "="*60, "\033[92m", bold=True)
        print_colored("  ✓ TODOS OS SERVIÇOS INICIADOS COM SUCESSO!", "\033[92m", bold=True)
        print_colored("="*60, "\033[92m", bold=True)
        
        print_colored("\n📍 Serviços disponíveis (na ordem de inicialização):", "\033[96m", bold=True)
        print_colored("  1. Classificador NLU:  http://127.0.0.1:9000/docs", "\033[92m")
        print_colored("  2. Gerador LLM:        http://127.0.0.1:9001/docs", "\033[93m")
        print_colored("  3. API Principal:      http://127.0.0.1:8000/docs", "\033[94m")
        
        print_colored("\n⚠ Para parar todos os serviços: Ctrl+C\n", "\033[93m", bold=True)
        print_colored("="*60 + "\n", "\033[96m")
        
        while True:
            for i, process in enumerate(processes):
                if process.poll() is not None:
                    service_name = SERVICES[i]["name"]
                    print_colored(f"\n[ERRO] {service_name} encerrou inesperadamente!\n", "\033[91m", bold=True)
                    cleanup()
                    sys.exit(1)
            
            time.sleep(1)
    
    except KeyboardInterrupt:
        cleanup()
        sys.exit(0)
    
    except Exception as e:
        print_colored(f"\n[ERRO CRÍTICO] {e}\n", "\033[91m", bold=True)
        cleanup()
        sys.exit(1)


# ============================================================
# PONTO DE ENTRADA
# ============================================================

if __name__ == "__main__":
    main()
