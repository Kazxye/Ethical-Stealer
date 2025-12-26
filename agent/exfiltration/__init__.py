"""
Ethical Stealer - Exfiltration Module
======================================
Handles data exfiltration to Discord.
"""

from .discord import DiscordWebhook, DiscordEmbed, create_embed

__all__ = ["DiscordWebhook", "DiscordEmbed", "create_embed"]
