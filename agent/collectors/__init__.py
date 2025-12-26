"""
Ethical Stealer - Collectors Module
====================================
All data collection modules.
"""

from .system import SystemCollector, collect_system
from .network import NetworkCollector, collect_network
from .processes import ProcessCollector, collect_processes
from .browser import BrowserCollector, collect_browser
from .software import SoftwareCollector, collect_software
from .clipboard import ClipboardCollector, collect_clipboard
from .screenshot import ScreenshotCollector, collect_screenshot
from .wifi import WifiCollector, collect_wifi

__all__ = [
    "SystemCollector", "collect_system",
    "NetworkCollector", "collect_network",
    "ProcessCollector", "collect_processes",
    "BrowserCollector", "collect_browser",
    "SoftwareCollector", "collect_software",
    "ClipboardCollector", "collect_clipboard",
    "ScreenshotCollector", "collect_screenshot",
    "WifiCollector", "collect_wifi",
]
