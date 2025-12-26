"""
Ethical Stealer - Arquivo de Configuração
===========================================
Todas as configurações do agente estão centralizadas aqui.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class WebhookConfig:
    """Configuração do webhook do Discord."""
    url: str = "YOUR_WEBHOOK_URL_HERE"
    username: str = "Ethical Stealer"
    avatar_url: str = "https://i.imgur.com/8nLFCVP.png"


@dataclass
class CollectionConfig:
    """Configurações de coleta de dados."""
    interval: int = 300
    screenshot_interval: int = 600
    
    collect_system: bool = True
    collect_network: bool = True
    collect_processes: bool = True
    collect_browser: bool = True
    collect_software: bool = True
    collect_clipboard: bool = True
    collect_screenshot: bool = True
    collect_wifi: bool = True


@dataclass
class AppConfig:
    """Configuração principal da aplicação."""
    app_name: str = "Ethical Stealer"
    version: str = "1.0.0"
    
    debug: bool = False
    
    temp_dir: str = "temp"
    
    webhook: WebhookConfig = None
    collection: CollectionConfig = None
    
    def __post_init__(self):
        if self.webhook is None:
            self.webhook = WebhookConfig()
        if self.collection is None:
            self.collection = CollectionConfig()


config = AppConfig()
