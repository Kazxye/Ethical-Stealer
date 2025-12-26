"""
Ethical Stealer - Coletor de Informações de Rede
=================================================
Coleta interfaces de rede, IPs e conexões ativas.
"""

import socket
from typing import Dict, Any, List
from datetime import datetime

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False

try:
    import httpx
    HTTPX_AVAILABLE = True
except ImportError:
    HTTPX_AVAILABLE = False


class NetworkCollector:
    """Coleta informações de rede."""
    
    def __init__(self):
        self.data = {}
    
    def collect(self) -> Dict[str, Any]:
        """Executa todos os métodos de coleta de rede."""
        self.data = {
            "timestamp": datetime.now().isoformat(),
            "local_ip": self._get_local_ip(),
            "public_ip": self._get_public_ip(),
            "interfaces": self._get_interfaces(),
            "connections": self._get_active_connections(),
            "hostname": socket.gethostname()
        }
        return self.data
    
    def _get_local_ip(self) -> str:
        """Obtém endereço IP local."""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "Não foi possível determinar"
    
    def _get_public_ip(self) -> Dict[str, str]:
        """Obtém IP público e geolocalização."""
        if not HTTPX_AVAILABLE:
            return {"ip": "httpx não instalado", "location": "N/A"}
        
        try:
            response = httpx.get("https://ipapi.co/json/", timeout=10)
            data = response.json()
            return {
                "ip": data.get("ip", "Desconhecido"),
                "city": data.get("city", "Desconhecido"),
                "region": data.get("region", "Desconhecido"),
                "country": data.get("country_name", "Desconhecido"),
                "isp": data.get("org", "Desconhecido"),
                "timezone": data.get("timezone", "Desconhecido")
            }
        except:
            try:
                response = httpx.get("https://api.ipify.org", timeout=10)
                return {"ip": response.text, "location": "N/A"}
            except:
                return {"ip": "Não foi possível determinar", "location": "N/A"}
    
    def _get_interfaces(self) -> List[Dict[str, Any]]:
        """Obtém informações das interfaces de rede."""
        interfaces = []
        
        if not PSUTIL_AVAILABLE:
            return interfaces
        
        try:
            addrs = psutil.net_if_addrs()
            stats = psutil.net_if_stats()
            
            for iface_name, iface_addrs in addrs.items():
                iface_info = {
                    "name": iface_name,
                    "addresses": [],
                    "is_up": False,
                    "speed": "N/A"
                }
                
                for addr in iface_addrs:
                    if addr.family == socket.AF_INET:
                        iface_info["addresses"].append({
                            "type": "IPv4",
                            "address": addr.address,
                            "netmask": addr.netmask
                        })
                    elif addr.family == socket.AF_INET6:
                        iface_info["addresses"].append({
                            "type": "IPv6",
                            "address": addr.address
                        })
                    elif hasattr(socket, 'AF_LINK') and addr.family == socket.AF_LINK:
                        iface_info["mac"] = addr.address
                    elif hasattr(psutil, 'AF_LINK') and addr.family == psutil.AF_LINK:
                        iface_info["mac"] = addr.address
                
                if iface_name in stats:
                    iface_info["is_up"] = stats[iface_name].isup
                    iface_info["speed"] = f"{stats[iface_name].speed} Mbps" if stats[iface_name].speed else "N/A"
                
                interfaces.append(iface_info)
        except Exception as e:
            pass
        
        return interfaces
    
    def _get_active_connections(self) -> List[Dict[str, Any]]:
        """Obtém conexões de rede ativas."""
        connections = []
        
        if not PSUTIL_AVAILABLE:
            return connections
        
        try:
            for conn in psutil.net_connections(kind='inet'):
                if conn.status == 'ESTABLISHED':
                    try:
                        process_name = psutil.Process(conn.pid).name() if conn.pid else "Desconhecido"
                    except:
                        process_name = "Desconhecido"
                    
                    connections.append({
                        "local_addr": f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else "N/A",
                        "remote_addr": f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else "N/A",
                        "status": conn.status,
                        "pid": conn.pid,
                        "process": process_name
                    })
        except:
            pass
        
        return connections[:50]
    
    def to_text(self) -> str:
        """Converte dados coletados para texto formatado."""
        if not self.data:
            self.collect()
        
        lines = [
            "=" * 50,
            "INFORMAÇÕES DE REDE",
            "=" * 50,
            f"Coletado em: {self.data['timestamp']}",
            "",
            "--- Endereços IP ---",
            f"Hostname: {self.data['hostname']}",
            f"IP Local: {self.data['local_ip']}",
        ]
        
        if isinstance(self.data['public_ip'], dict):
            pub = self.data['public_ip']
            lines.extend([
                f"IP Público: {pub.get('ip', 'N/A')}",
                f"Localização: {pub.get('city', 'N/A')}, {pub.get('region', 'N/A')}, {pub.get('country', 'N/A')}",
                f"Provedor: {pub.get('isp', 'N/A')}",
                f"Fuso Horário: {pub.get('timezone', 'N/A')}",
            ])
        
        if self.data['interfaces']:
            lines.append("\n--- Interfaces de Rede ---")
            for iface in self.data['interfaces']:
                lines.append(f"\n[{iface['name']}]")
                lines.append(f"  Status: {'Ativo' if iface['is_up'] else 'Inativo'}")
                lines.append(f"  Velocidade: {iface['speed']}")
                if 'mac' in iface:
                    lines.append(f"  MAC: {iface['mac']}")
                for addr in iface['addresses']:
                    lines.append(f"  {addr['type']}: {addr['address']}")
        
        if self.data['connections']:
            lines.append("\n--- Conexões Ativas ---")
            for conn in self.data['connections'][:20]:
                lines.append(f"  {conn['process']} ({conn['pid']}): {conn['local_addr']} -> {conn['remote_addr']}")
        
        lines.append("")
        return "\n".join(lines)


def collect_network() -> NetworkCollector:
    """Função auxiliar para coletar informações de rede."""
    collector = NetworkCollector()
    collector.collect()
    return collector
