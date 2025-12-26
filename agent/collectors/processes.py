"""
Ethical Stealer - Coletor de Processos
========================================
Coleta informações sobre processos em execução.
"""

import os
from typing import Dict, Any, List
from datetime import datetime

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False


class ProcessCollector:
    """Coleta informações de processos em execução."""
    
    def __init__(self):
        self.data = {}
    
    def collect(self) -> Dict[str, Any]:
        """Executa coleta de processos."""
        self.data = {
            "timestamp": datetime.now().isoformat(),
            "total_processes": 0,
            "processes": self._get_processes()
        }
        self.data["total_processes"] = len(self.data["processes"])
        return self.data
    
    def _get_processes(self) -> List[Dict[str, Any]]:
        """Obtém lista de processos em execução."""
        processes = []
        
        if not PSUTIL_AVAILABLE:
            return processes
        
        try:
            for proc in psutil.process_iter(['pid', 'name', 'username', 'cpu_percent', 
                                              'memory_percent', 'status', 'create_time']):
                try:
                    pinfo = proc.info
                    
                    try:
                        create_time = datetime.fromtimestamp(pinfo['create_time']).strftime('%Y-%m-%d %H:%M:%S')
                    except:
                        create_time = "N/A"
                    
                    processes.append({
                        "pid": pinfo['pid'],
                        "name": pinfo['name'],
                        "username": pinfo['username'] or "SYSTEM",
                        "cpu_percent": round(pinfo['cpu_percent'] or 0, 2),
                        "memory_percent": round(pinfo['memory_percent'] or 0, 2),
                        "status": pinfo['status'],
                        "started": create_time
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue
        except Exception as e:
            pass
        
        processes.sort(key=lambda x: x['memory_percent'], reverse=True)
        return processes
    
    def get_top_processes(self, n: int = 10, by: str = "memory") -> List[Dict[str, Any]]:
        """Obtém os N principais processos por CPU ou memória."""
        if not self.data.get('processes'):
            self.collect()
        
        key = 'memory_percent' if by == "memory" else 'cpu_percent'
        sorted_procs = sorted(self.data['processes'], key=lambda x: x[key], reverse=True)
        return sorted_procs[:n]
    
    def get_suspicious_processes(self) -> List[Dict[str, Any]]:
        """Obtém processos potencialmente suspeitos (alto uso de recursos, nomes desconhecidos)."""
        if not self.data.get('processes'):
            self.collect()
        
        suspicious = []
        
        suspicious_names = [
            "powershell", "cmd", "wscript", "cscript", "mshta",
            "regsvr32", "rundll32", "certutil", "bitsadmin"
        ]
        
        for proc in self.data['processes']:
            reasons = []
            
            if proc['cpu_percent'] > 80:
                reasons.append("Alto uso de CPU")
            if proc['memory_percent'] > 20:
                reasons.append("Alto uso de memória")
            
            if any(s in proc['name'].lower() for s in suspicious_names):
                reasons.append("Nome de processo potencialmente suspeito")
            
            if reasons:
                proc['suspicious_reasons'] = reasons
                suspicious.append(proc)
        
        return suspicious
    
    def to_text(self) -> str:
        """Converte dados coletados para texto formatado."""
        if not self.data:
            self.collect()
        
        lines = [
            "=" * 50,
            "PROCESSOS EM EXECUÇÃO",
            "=" * 50,
            f"Coletado em: {self.data['timestamp']}",
            f"Total de Processos: {self.data['total_processes']}",
            "",
            "--- Principais Processos por Memória ---",
            f"{'PID':<8} {'Nome':<30} {'Usuário':<15} {'CPU%':<8} {'MEM%':<8} {'Status':<10}",
            "-" * 85
        ]
        
        for proc in self.data['processes'][:50]:
            lines.append(
                f"{proc['pid']:<8} {proc['name'][:29]:<30} {proc['username'][:14]:<15} "
                f"{proc['cpu_percent']:<8} {proc['memory_percent']:<8} {proc['status']:<10}"
            )
        
        lines.append("")
        return "\n".join(lines)


def collect_processes() -> ProcessCollector:
    """Função auxiliar para coletar informações de processos."""
    collector = ProcessCollector()
    collector.collect()
    return collector
