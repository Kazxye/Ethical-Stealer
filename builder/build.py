"""
Ethical Stealer - Script de Build
==================================
Cria executável standalone usando PyInstaller.
"""

import subprocess
import sys
import os
from pathlib import Path


def check_pyinstaller():
    """Verifica se o PyInstaller está instalado."""
    try:
        import PyInstaller
        return True
    except ImportError:
        return False


def install_pyinstaller():
    """Instala o PyInstaller."""
    print("[*] Instalando PyInstaller...")
    subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)


def build_executable(
    output_name: str = "EthicalStealer",
    one_file: bool = True,
    console: bool = False,
    icon_path: str = None
):
    """Constrói o executável."""
    
    script_dir = Path(__file__).parent
    agent_dir = script_dir.parent / "agent"
    main_script = agent_dir / "main.py"
    
    if not main_script.exists():
        print(f"[!] Script principal não encontrado: {main_script}")
        return False
    
    print(f"[*] Construindo {output_name}...")
    
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name", output_name,
        "--clean",
        "--noconfirm",
    ]
    
    if one_file:
        cmd.append("--onefile")
    
    if not console:
        cmd.append("--noconsole")
    
    if icon_path and Path(icon_path).exists():
        cmd.extend(["--icon", icon_path])
    
    hidden_imports = [
        "httpx",
        "psutil",
        "mss",
        "PIL",
        "pyperclip",
    ]
    
    for module in hidden_imports:
        cmd.extend(["--hidden-import", module])
    
    cmd.append(str(main_script))
    
    print(f"[*] Executando: {' '.join(cmd)}")
    
    result = subprocess.run(cmd, cwd=str(script_dir))
    
    if result.returncode == 0:
        print(f"[+] Build concluído com sucesso!")
        print(f"[+] Executável: dist/{output_name}")
        return True
    else:
        print(f"[!] Build falhou com código: {result.returncode}")
        return False


def main():
    """Ponto de entrada principal do build."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Constrói executável do Ethical Stealer")
    parser.add_argument("--name", "-n", default="EthicalStealer", help="Nome do arquivo de saída")
    parser.add_argument("--console", "-c", action="store_true", help="Mostrar janela do console")
    parser.add_argument("--folder", "-f", action="store_true", help="Construir como pasta (não arquivo único)")
    parser.add_argument("--icon", "-i", help="Caminho para arquivo de ícone (.ico)")
    
    args = parser.parse_args()
    
    if not check_pyinstaller():
        install_pyinstaller()
    
    build_executable(
        output_name=args.name,
        one_file=not args.folder,
        console=args.console,
        icon_path=args.icon
    )


if __name__ == "__main__":
    main()
