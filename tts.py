"""TTS module using Coqui XTTS v2"""
import os
import threading
import queue
import tempfile
from typing import Optional
import numpy as np
import sounddevice as sd
import soundfile as sf
import torch
from TTS.api import TTS
from TTS.tts.configs.xtts_config import XttsConfig


# Fix per PyTorch 2.6+ weights_only issue
torch.serialization.add_safe_globals([XttsConfig])


class TTSPlayer:
    """Gestisce la sintesi vocale con Coqui XTTS"""
    
    def __init__(self, model_name: str = "tts_models/multilingual/multi-dataset/xtts_v2"):
        self.model_name = model_name
        self.tts: Optional[TTS] = None
        self.speaker_wav: str = "voices/telecronista.wav"
        self.temperature: float = 0.7
        self.length_scale: float = 1.0
        self.language: str = "it"
        
        self._audio_queue: queue.Queue = queue.Queue()
        self._play_thread: Optional[threading.Thread] = None
        self._is_playing: bool = False
        self._is_paused: bool = False
        self._stop_event: threading.Event = threading.Event()
        
        self._init_model()
    
    def _init_model(self) -> None:
        """Inizializza il modello TTS"""
        try:
            # Usa CPU per compatibilità
            self.tts = TTS(self.model_name, gpu=False, progress_bar=True)
            
            # Crea directory voices se non esiste
            os.makedirs("voices", exist_ok=True)
            
            # Se non esiste voce telecronista, useremo quella di default
            if not os.path.exists(self.speaker_wav):
                print(f"Voce personalizzata non trovata in {self.speaker_wav}")
                print("Usando voce di default. Per migliorare, registra una voce da telecronista.")
                self.speaker_wav = None
        except Exception as e:
            print(f"Errore inizializzazione TTS: {e}")
            print("Verifica di avere almeno 2GB di spazio libero per i modelli TTS")
            self.tts = None
    
    def speak(self, text: str) -> None:
        """Avvia la sintesi e riproduzione del testo"""
        if not self.tts:
            print("TTS non inizializzato")
            return
            
        if self._is_playing:
            print("Riproduzione già in corso")
            return
        
        self._stop_event.clear()
        self._is_playing = True
        self._is_paused = False
        
        self._play_thread = threading.Thread(target=self._synthesize_and_play, args=(text,), daemon=True)
        self._play_thread.start()
    
    def _synthesize_and_play(self, text: str) -> None:
        """Thread per sintesi e riproduzione"""
        try:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
                tmp_path = tmp_file.name
            
            print(f"Generazione audio per: {text[:50]}...")
            
            # Genera audio con parametri ottimizzati per italiano
            if self.speaker_wav and os.path.exists(self.speaker_wav):
                # Con clonazione voce
                self.tts.tts_to_file(
                    text=text,
                    speaker_wav=self.speaker_wav,
                    language=self.language,
                    file_path=tmp_path,
                    temperature=self.temperature,
                    length_penalty=self.length_scale,
                    top_k=50,
                    top_p=0.85
                )
            else:
                # Senza clonazione, genera con parametri base
                self.tts.tts_to_file(
                    text=text,
                    language=self.language,
                    file_path=tmp_path
                )
            
            print("Audio generato, avvio riproduzione...")
            
            # Riproduci audio
            data, samplerate = sf.read(tmp_path)
            
            # Normalizza volume
            data = data * 0.8  # Riduci leggermente per evitare clipping
            
            # Crea stream audio
            event = threading.Event()
            current_frame = 0
            
            def callback(outdata, frames, time, status):
                nonlocal current_frame
                
                if self._stop_event.is_set():
                    event.set()
                    return
                
                if self._is_paused:
                    outdata.fill(0)
                    return
                
                if current_frame + frames > len(data):
                    remaining = len(data) - current_frame
                    if remaining > 0:
                        if len(data.shape) == 1:
                            outdata[:remaining, 0] = data[current_frame:]
                            outdata[:remaining, 1] = data[current_frame:]
                        else:
                            outdata[:remaining] = data[current_frame:]
                    outdata[remaining:].fill(0)
                    event.set()
                else:
                    if len(data.shape) == 1:
                        outdata[:, 0] = data[current_frame:current_frame + frames]
                        outdata[:, 1] = data[current_frame:current_frame + frames]
                    else:
                        outdata[:] = data[current_frame:current_frame + frames]
                    current_frame += frames
            
            # Usa sempre stereo output
            stream = sd.OutputStream(
                samplerate=samplerate,
                channels=2,
                callback=callback,
                blocksize=2048
            )
            
            with stream:
                event.wait()
            
            # Pulisci file temporaneo
            try:
                os.unlink(tmp_path)
            except:
                pass
            
        except Exception as e:
            print(f"Errore TTS: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self._is_playing = False
            print("Riproduzione completata")
    
    def pause(self) -> None:
        """Mette in pausa la riproduzione"""
        self._is_paused = True
        print("Audio in pausa")
    
    def resume(self) -> None:
        """Riprende la riproduzione"""
        self._is_paused = False
        print("Audio ripreso")
    
    def stop(self) -> None:
        """Ferma la riproduzione"""
        print("Arresto audio...")
        self._stop_event.set()
        if self._play_thread and self._play_thread.is_alive():
            self._play_thread.join(timeout=2.0)
        self._is_playing = False
        self._is_paused = False
        print("Audio fermato")
    
    def set_voice_params(self, speaker_wav: Optional[str] = None, 
                        temperature: Optional[float] = None,
                        length_scale: Optional[float] = None) -> None:
        """Aggiorna i parametri vocali"""
        if speaker_wav is not None:
            self.speaker_wav = speaker_wav
        if temperature is not None:
            self.temperature = max(0.1, min(1.0, temperature))
        if length_scale is not None:
            self.length_scale = max(0.5, min(2.0, length_scale))
    
    def is_playing(self) -> bool:
        """Verifica se è in riproduzione"""
        return self._is_playing
    
    def is_paused(self) -> bool:
        """Verifica se è in pausa"""
        return self._is_paused