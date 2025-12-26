"""
Ethical Stealer - Coletor de Informações do Sistema
=====================================================
Coleta informações do sistema operacional, hardware e usuário.
"""

import platform
import socket
import getpass
import os
import uuid
from datetime import datetime
from typing import Dict, Any

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False

try:
    import wmi
    WMI_AVAILABLE = True
except ImportError:
    WMI_AVAILABLE = False


class SystemCollector:
    """Coleta informações do sistema e hardware."""
    
    def __init__(self):
        self.data = {}
    
    def collect(self) -> Dict[str, Any]:
        """Executa todos os métodos de coleta do sistema."""
        self.data = {
            "timestamp": datetime.now().isoformat(),
            "os": self._get_os_info(),
            "hardware": self._get_hardware_info(),
            "user": self._get_user_info(),
            "machine": self._get_machine_info()
        }
        return self.data
    
    def _get_os_info(self) -> Dict[str, str]:
        """Obtém informações do sistema operacional."""
        return {
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "architecture": platform.machine(),
            "platform": platform.platform()
        }
    
    def _get_hardware_info(self) -> Dict[str, Any]:
        """Obtém especificações do hardware."""
        info = {
            "processor": platform.processor(),
            "cpu_cores": os.cpu_count()
        }
        
        if PSUTIL_AVAILABLE:
            info["cpu_percent"] = psutil.cpu_percent(interval=1)
            info["cpu_freq"] = None
            
            try:
                freq = psutil.cpu_freq()
                if freq:
                    info["cpu_freq"] = f"{freq.current:.0f} MHz"
            except:
                pass
            
            mem = psutil.virtual_memory()
            info["ram_total"] = f"{mem.total / (1024**3):.2f} GB"
            info["ram_available"] = f"{mem.available / (1024**3):.2f} GB"
            info["ram_percent"] = f"{mem.percent}%"
            
            disks = []
            for partition in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    disks.append({
                        "device": partition.device,
                        "mountpoint": partition.mountpoint,
                        "fstype": partition.fstype,
                        "total": f"{usage.total / (1024**3):.2f} GB",
                        "used": f"{usage.used / (1024**3):.2f} GB",
                        "free": f"{usage.free / (1024**3):.2f} GB",
                        "percent": f"{usage.percent}%"
                    })
                except:
                    continue
            info["disks"] = disks
            
            try:
                battery = psutil.sensors_battery()
                if battery:
                    info["battery"] = {
                        "percent": f"{battery.percent}%",
                        "plugged": battery.power_plugged,
                        "time_left": str(battery.secsleft // 60) + " min" if battery.secsleft > 0 else "N/A"
                    }
            except:
                info["battery"] = None
        
        if WMI_AVAILABLE:
            try:
                c = wmi.WMI()
                gpus = []
                for gpu in c.Win32_VideoController():
                    gpus.append({
                        "name": gpu.Name,
                        "driver_version": gpu.DriverVersion,
                        "ram": f"{int(gpu.AdapterRAM or 0) / (1024**3):.2f} GB" if gpu.AdapterRAM else "N/A"
                    })
                info["gpus"] = gpus
            except:
                info["gpus"] = []
        
        return info
    
    def _get_user_info(self) -> Dict[str, str]:
        """Obtém informações do usuário atual."""
        return {
            "username": getpass.getuser(),
            "home_dir": os.path.expanduser("~"),
            "current_dir": os.getcwd()
        }
    
    def _get_machine_info(self) -> Dict[str, str]:
        """Obtém informações de identificação da máquina."""
        return {
            "hostname": socket.gethostname(),
            "mac_address": ':'.join(['{:02x}'.format((uuid.getnode() >> i) & 0xff) 
                                     for i in range(0, 48, 8)][::-1]),
            "machine_id": self._get_machine_id()
        }
    
    def _get_machine_id(self) -> str:
        """Obtém identificador único da máquina."""
        try:
            if platform.system() == "Windows":
                import subprocess
                result = subprocess.run(
                    ["wmic", "csproduct", "get", "uuid"],
                    capture_output=True,
                    text=True
                )
                return result.stdout.split("\n")[1].strip()
            elif platform.system() == "Linux":
                with open("/etc/machine-id", "r") as f:
                    return f.read().strip()
        except:
            pass
        return str(uuid.getnode())
    
    def to_text(self) -> str:
        """Converte dados coletados para texto formatado."""
        if not self.data:
            self.collect()
        
        lines = [
            "=" * 50,
            "SYSTEM INFORMATION",
            "=" * 50,
            f"Collected at: {self.data['timestamp']}",
            "",
            "--- Operating System ---",
            f"System: {self.data['os']['system']}",
            f"Release: {self.data['os']['release']}",
            f"Version: {self.data['os']['version']}",
            f"Architecture: {self.data['os']['architecture']}",
            "",
            "--- User ---",
            f"Username: {self.data['user']['username']}",
            f"Home Directory: {self.data['user']['home_dir']}",
            "",
            "--- Machine ---",
            f"Hostname: {self.data['machine']['hostname']}",
            f"MAC Address: {self.data['machine']['mac_address']}",
            f"Machine ID: {self.data['machine']['machine_id']}",
            "",
            "--- Hardware ---",
            f"Processor: {self.data['hardware']['processor']}",
            f"CPU Cores: {self.data['hardware']['cpu_cores']}",
        ]
        
        if PSUTIL_AVAILABLE:
            lines.extend([
                f"CPU Usage: {self.data['hardware'].get('cpu_percent', 'N/A')}%",
                f"RAM Total: {self.data['hardware'].get('ram_total', 'N/A')}",
                f"RAM Available: {self.data['hardware'].get('ram_available', 'N/A')}",
                f"RAM Usage: {self.data['hardware'].get('ram_percent', 'N/A')}",
            ])
            
            if self.data['hardware'].get('disks'):
                lines.append("\n--- Disks ---")
                for disk in self.data['hardware']['disks']:
                    lines.append(f"{disk['device']} ({disk['mountpoint']}): {disk['used']}/{disk['total']} ({disk['percent']})")
            
            if self.data['hardware'].get('battery'):
                bat = self.data['hardware']['battery']
                lines.extend([
                    "\n--- Battery ---",
                    f"Level: {bat['percent']}",
                    f"Plugged In: {bat['plugged']}",
                ])
        
        lines.append("")
        return "\n".join(lines)


def collect_system() -> SystemCollector:
    """Função auxiliar para coletar informações do sistema."""
    collector = SystemCollector()
    collector.collect()
    return collector
