import os
import webbrowser
import platform
import datetime
import subprocess
import pyautogui
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume


def abrir_navegador(site="google.com"):
    """Abre um site no navegador."""
    if not site.startswith("http"):
        site = f"https://{site}"
    print(f"🔧 TOOL: Abrindo {site}...")
    webbrowser.open(site)
    return f"O site {site} foi aberto."

def abrir_calculadora():
    """Abre a calculadora do sistema."""
    print("🔧 TOOL: Calculadora...")
    try:
        if platform.system() == "Windows":
            subprocess.Popen('calc')
        elif platform.system() == "Darwin":
            subprocess.Popen(['open', '-a', 'Calculator'])
        else:
            subprocess.Popen(['gnome-calculator'])
        return "Calculadora aberta."
    except:
        return "Erro ao abrir calculadora."

def bloco_de_notas():
    """Abre o bloco de notas."""
    print("🔧 TOOL: Bloco de Notas...")
    try:
        subprocess.Popen('notepad')
        return "Bloco de notas aberto."
    except:
        return "Não encontrei o bloco de notas."

def data_hora_atual():
    """Pega a hora atual."""
    agora = datetime.datetime.now().strftime("%d/%m/%Y às %H:%M")
    return f"Agora são {agora}"

def controlar_volume(nivel):
    """
    Define o volume do sistema (0 a 100).
    Args: nivel (int): Nível do volume desejado.
    """
    try:
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume = cast(interface, POINTER(IAudioEndpointVolume))
        nivel_float = max(0, min(100, int(nivel))) / 100
        volume.SetMasterVolumeLevelScalar(nivel_float, None)
        
        return f"Volume ajustado para {nivel}%."
    except Exception as e:
        return f"Erro ao ajustar volume: {e}"

def media_play_pause():
    """Pausa ou Toca a mídia atual (YouTube, Spotify, etc)."""
    pyautogui.press("playpause")
    return "Mídia pausada/retomada."

def media_proxima():
    """Pula para a próxima música/vídeo."""
    pyautogui.press("nexttrack")
    return "Próxima faixa."

def tirar_print():
    """Tira um print da tela e salva."""
    nome_arquivo = f"print_{datetime.datetime.now().strftime('%H-%M-%S')}.png"
    pyautogui.screenshot(nome_arquivo)
    return f"Print tirado e salvo como {nome_arquivo}."

funcoes_disponiveis = {
    "abrir_navegador": abrir_navegador,
    "abrir_calculadora": abrir_calculadora,
    "bloco_de_notas": bloco_de_notas,
    "data_hora_atual": data_hora_atual
    "controlar_volume": controlar_volume,
    "media_play_pause": media_play_pause,
    "media_proxima": media_proxima,
    "tirar_print": tirar_print
}

ferramentas_schema = [
    {
        "type": "function",
        "function": {
            "name": "abrir_navegador",
            "description": "Abre um site específico na internet",
            "parameters": {
                "type": "object",
                "properties": {
                    "site": {
                        "type": "string",
                        "description": "O site para abrir (ex: youtube.com)"
                    }
                },
                "required": ["site"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "abrir_calculadora",
            "description": "Abre o aplicativo de calculadora do Windows",
            "parameters": {"type": "object", "properties": {}, "required": []} 
        }
    },
    {
        "type": "function",
        "function": {
            "name": "bloco_de_notas",
            "description": "Abre o bloco de notas (Notepad) para anotações",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "data_hora_atual",
            "description": "Retorna a data e hora atuais",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    }
    {
        "type": "function",
        "function": {
            "name": "controlar_volume",
            "description": "Ajusta o volume do computador",
            "parameters": {
                "type": "object",
                "properties": {
                    "nivel": {"type": "integer", "description": "Nível de 0 a 100"}
                },
                "required": ["nivel"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "media_play_pause",
            "description": "Pausa ou Toca música/vídeo atual",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "media_proxima",
            "description": "Pula para a próxima música",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "tirar_print",
            "description": "Tira uma captura de tela (screenshot)",
            "parameters": {"type": "object", "properties": {}, "required": []}
        }
    }
]


