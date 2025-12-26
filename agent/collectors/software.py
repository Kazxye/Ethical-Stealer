"""
Ethical Stealer - Coletor de Software Instalado
================================================
Coleta lista de programas e aplicativos instalados.
"""

import os
import platform
from typing import Dict, Any, List
from datetime import datetime

try:
    import winreg
    WINREG_AVAILABLE = True
except ImportError:
    WINREG_AVAILABLE = False


class SoftwareCollector:
    """Coleta informações de software instalado."""
    
    def __init__(self):
        self.data = {}
        self.os_type = platform.system().lower()
    
    def collect(self) -> Dict[str, Any]:
        """Executa coleta de software."""
        self.data = {
            "timestamp": datetime.now().isoformat(),
            "os": self.os_type,
            "software": [],
            "total_count": 0
        }
        
        if self.os_type == "windows":
            self.data["software"] = self._get_windows_software()
        elif self.os_type == "linux":
            self.data["software"] = self._get_linux_software()
        elif self.os_type == "darwin":
            self.data["software"] = self._get_macos_software()
        
        self.data["total_count"] = len(self.data["software"])
        return self.data
    
    def _get_windows_software(self) -> List[Dict[str, str]]:
        """Obtém software instalado no Windows."""
        software = []
        
        if not WINREG_AVAILABLE:
            return software
        
        reg_paths = [
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
        ]
        
        seen = set()
        
        for hkey, path in reg_paths:
            try:
                with winreg.OpenKey(hkey, path) as key:
                    for i in range(winreg.QueryInfoKey(key)[0]):
                        try:
                            subkey_name = winreg.EnumKey(key, i)
                            with winreg.OpenKey(key, subkey_name) as subkey:
                                try:
                                    name = winreg.QueryValueEx(subkey, "DisplayName")[0]
                                    
                                    if name in seen or not name.strip():
                                        continue
                                    seen.add(name)
                                    
                                    info = {"name": name}
                                    
                                    try:
                                        info["version"] = winreg.QueryValueEx(subkey, "DisplayVersion")[0]
                                    except:
                                        info["version"] = "N/A"
                                    
                                    try:
                                        info["publisher"] = winreg.QueryValueEx(subkey, "Publisher")[0]
                                    except:
                                        info["publisher"] = "N/A"
                                    
                                    try:
                                        info["install_location"] = winreg.QueryValueEx(subkey, "InstallLocation")[0]
                                    except:
                                        info["install_location"] = "N/A"
                                    
                                    try:
                                        info["install_date"] = winreg.QueryValueEx(subkey, "InstallDate")[0]
                                    except:
                                        info["install_date"] = "N/A"
                                    
                                    software.append(info)
                                except:
                                    continue
                        except:
                            continue
            except:
                continue
        
        software.sort(key=lambda x: x['name'].lower())
        return software
    
    def _get_linux_software(self) -> List[Dict[str, str]]:
        """Obtém software instalado no Linux."""
        software = []
        
        import subprocess
        
        try:
            result = subprocess.run(
                ["dpkg-query", "-W", "-f=${Package}\t${Version}\t${Status}\n"],
                capture_output=True, text=True, timeout=30
            )
            if result.returncode == 0:
                for line in result.stdout.strip().split('\n'):
                    parts = line.split('\t')
                    if len(parts) >= 2 and 'installed' in parts[-1].lower():
                        software.append({
                            "name": parts[0],
                            "version": parts[1],
                            "publisher": "N/A",
                            "install_location": "N/A"
                        })
        except:
            pass
        
        if not software:
            try:
                result = subprocess.run(
                    ["rpm", "-qa", "--queryformat", "%{NAME}\t%{VERSION}\n"],
                    capture_output=True, text=True, timeout=30
                )
                if result.returncode == 0:
                    for line in result.stdout.strip().split('\n'):
                        parts = line.split('\t')
                        if len(parts) >= 2:
                            software.append({
                                "name": parts[0],
                                "version": parts[1],
                                "publisher": "N/A",
                                "install_location": "N/A"
                            })
            except:
                pass
        
        if not software:
            try:
                result = subprocess.run(
                    ["pacman", "-Q"],
                    capture_output=True, text=True, timeout=30
                )
                if result.returncode == 0:
                    for line in result.stdout.strip().split('\n'):
                        parts = line.split()
                        if len(parts) >= 2:
                            software.append({
                                "name": parts[0],
                                "version": parts[1],
                                "publisher": "N/A",
                                "install_location": "N/A"
                            })
            except:
                pass
        
        software.sort(key=lambda x: x['name'].lower())
        return software
    
    def _get_macos_software(self) -> List[Dict[str, str]]:
        """Obtém software instalado no macOS."""
        software = []
        
        import subprocess
        
        apps_path = "/Applications"
        try:
            for item in os.listdir(apps_path):
                if item.endswith('.app'):
                    app_name = item[:-4]
                    app_path = os.path.join(apps_path, item)
                    
                    info = {
                        "name": app_name,
                        "version": "N/A",
                        "publisher": "N/A",
                        "install_location": app_path
                    }
                    
                    plist_path = os.path.join(app_path, "Contents", "Info.plist")
                    if os.path.exists(plist_path):
                        try:
                            result = subprocess.run(
                                ["defaults", "read", plist_path, "CFBundleShortVersionString"],
                                capture_output=True, text=True, timeout=5
                            )
                            if result.returncode == 0:
                                info["version"] = result.stdout.strip()
                        except:
                            pass
                    
                    software.append(info)
        except:
            pass
        
        try:
            result = subprocess.run(
                ["brew", "list", "--versions"],
                capture_output=True, text=True, timeout=30
            )
            if result.returncode == 0:
                for line in result.stdout.strip().split('\n'):
                    parts = line.split()
                    if len(parts) >= 2:
                        software.append({
                            "name": f"[brew] {parts[0]}",
                            "version": parts[1],
                            "publisher": "Homebrew",
                            "install_location": "N/A"
                        })
        except:
            pass
        
        software.sort(key=lambda x: x['name'].lower())
        return software
    
    def get_security_software(self) -> List[Dict[str, str]]:
        """Identifica software de segurança/antivírus."""
        if not self.data.get('software'):
            self.collect()
        
        security_keywords = [
            'antivirus', 'security', 'defender', 'norton', 'mcafee', 'kaspersky',
            'avast', 'avg', 'bitdefender', 'malwarebytes', 'eset', 'sophos',
            'firewall', 'vpn', 'endpoint', 'protection'
        ]
        
        security_software = []
        for sw in self.data['software']:
            name_lower = sw['name'].lower()
            if any(kw in name_lower for kw in security_keywords):
                security_software.append(sw)
        
        return security_software
    
    def to_text(self) -> str:
        """Converte dados coletados para texto formatado."""
        if not self.data:
            self.collect()
        
        lines = [
            "=" * 50,
            "SOFTWARE INSTALADO",
            "=" * 50,
            f"Coletado em: {self.data['timestamp']}",
            f"Sistema Operacional: {self.data['os']}",
            f"Total de Programas: {self.data['total_count']}",
            "",
            f"{'Nome':<50} {'Versão':<20} {'Publicador':<30}",
            "-" * 100
        ]
        
        for sw in self.data['software']:
            lines.append(
                f"{sw['name'][:49]:<50} {sw['version'][:19]:<20} {sw['publisher'][:29]:<30}"
            )
        
        security = self.get_security_software()
        if security:
            lines.extend([
                "",
                "--- Software de Segurança Detectado ---"
            ])
            for sw in security:
                lines.append(f"  • {sw['name']} ({sw['version']})")
        
        lines.append("")
        return "\n".join(lines)


def collect_software() -> SoftwareCollector:
    """Função auxiliar para coletar informações de software."""
    collector = SoftwareCollector()
    collector.collect()
    return collector
