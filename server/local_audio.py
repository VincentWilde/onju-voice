import os
import threading
import subprocess
import platform
from rich import print

class LocalAudioPlayer:
    def __init__(self, config):
        self.config = config
        self.enabled = config.get('local_audio_playback', False)
        
        if self.enabled:
            self.audio_command = self._get_audio_command()
            print(f"\n🔊 Audio locale abilitato - comando: {self.audio_command}")
        else:
            print(f"\n🔇 Audio locale disabilitato")
    
    def _get_audio_command(self):
        system = platform.system()
        if system == "Darwin":  # macOS
            return ["afplay"]
        elif system == "Linux":
            # Prova diversi player audio per Linux
            for cmd in ["paplay", "aplay", "mpg123", "mpv", "ffplay"]:
                if subprocess.run(["which", cmd], capture_output=True).returncode == 0:
                    if cmd == "paplay":
                        return ["paplay", "--device=@DEFAULT_SINK@"]
                    elif cmd == "ffplay":
                        return ["ffplay", "-nodisp", "-autoexit"]
                    else:
                        return [cmd]
            return ["echo", "No audio player found on Linux"]
        elif system == "Windows":
            return ["powershell", "-c", "(New-Object Media.SoundPlayer '{}').PlaySync()"]
        else:
            return ["echo", "Unsupported system for audio playback"]
    
    def play_audio_async(self, audio_file_path):
        if not self.enabled:
            return
            
        def play_audio():
            try:
                full_path = os.path.abspath(audio_file_path)
                if not os.path.exists(full_path):
                    print(f"[red]❌ File audio non trovato: {full_path}[/red]")
                    return
                
                cmd = self.audio_command.copy()
                if "powershell" in cmd:
                    cmd[-1] = cmd[-1].format(full_path)
                else:
                    cmd.append(full_path)
                
                print(f"[dim]🎵 Riproduzione locale: {os.path.basename(full_path)}[/dim]")
                result = subprocess.run(cmd, capture_output=True, text=True)
                
                if result.returncode != 0:
                    print(f"[yellow]⚠️  Errore riproduzione audio: {result.stderr}[/yellow]")
                
            except Exception as e:
                print(f"[red]❌ Errore nella riproduzione audio locale: {e}[/red]")
        
        # Avvia la riproduzione in un thread separato per non bloccare
        audio_thread = threading.Thread(target=play_audio, daemon=True)
        audio_thread.start()