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
import warnings
from TTS.api import TTS
from TTS.tts.configs.xtts_config import XttsConfig


# Fix per PyTorch 2.6+ weights_only issue
torch.serialization.add_safe_globals([XttsConfig])
# Sopprimi warning per weights_only durante il caricamento
warnings.filterwarnings("ignore", category=FutureWarning, module="TTS")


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
        
        # Cache per frasi comuni
        self._cache = {}
        self._cache_dir = "cache/tts"
        os.makedirs(self._cache_dir, exist_ok=True)
        
        self._init_model()
    
    def _init_model(self) -> None:
        """Inizializza il modello TTS"""
        try:
            # Rileva se CUDA è disponibile
            cuda_available = torch.cuda.is_available()
            
            if cuda_available:
                print(f"GPU CUDA rilevata: {torch.cuda.get_device_name(0)}")
                print(f"Memoria GPU: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
                # Usa GPU!
                self.tts = TTS(self.model_name, gpu=True, progress_bar=True)
            else:
                print("CUDA non disponibile, uso CPU (sarà più lento)")
                self.tts = TTS(self.model_name, gpu=False, progress_bar=True)
            
            # Crea directory voices se non esiste
            os.makedirs("voices", exist_ok=True)
            
            # Se non esiste voce telecronista, useremo quella di default
            if not os.path.exists(self.speaker_wav):
                print(f"Voce personalizzata non trovata in {self.speaker_wav}")
                print("Usando voce di default. Per migliorare, registra una voce da telecronista.")
                self.speaker_wav = None
                
            # Pre-carica il modello per ridurre latenza prima chiamata
            if self.tts:
                print("Pre-caricamento modello TTS...")
                self._warmup()
                
        except Exception as e:
            print(f"Errore inizializzazione TTS: {e}")
            print("Verifica di avere almeno 2GB di spazio libero per i modelli TTS")
            self.tts = None
    
    def _warmup(self) -> None:
        """Pre-riscalda il modello con una generazione dummy"""
        try:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=True) as tmp:
                if self.speaker_wav and os.path.exists(self.speaker_wav):
                    self.tts.tts_to_file(
                        text="Test",
                        speaker_wav=self.speaker_wav,
                        language=self.language,
                        file_path=tmp.name
                    )
                else:
                    self.tts.tts_to_file(
                        text="Test",
                        language=self.language,
                        file_path=tmp.name
                    )
            print("Modello TTS pronto!")
        except:
            pass
    
    def _get_cache_key(self, text: str) -> str:
        """Genera chiave cache per il testo"""
        import hashlib
        # Include parametri nel hash per cache più precisa
        params = f"{text}_{self.temperature}_{self.length_scale}_{self.speaker_wav}"
        return hashlib.md5(params.encode()).hexdigest()
    
    def _get_cached_audio(self, text: str) -> Optional[str]:
        """Verifica se l'audio è in cache"""
        cache_key = self._get_cache_key(text)
        cache_path = os.path.join(self._cache_dir, f"{cache_key}.wav")
        
        if os.path.exists(cache_path):
            print(f"Audio trovato in cache per: {text[:30]}...")
            return cache_path
        return None
    
    def _save_to_cache(self, text: str, audio_path: str) -> None:
        """Salva audio in cache"""
        cache_key = self._get_cache_key(text)
        cache_path = os.path.join(self._cache_dir, f"{cache_key}.wav")
        
        try:
            import shutil
            shutil.copy2(audio_path, cache_path)
        except:
            pass
    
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
            # Controlla cache
            cached_path = self._get_cached_audio(text)
            
            if cached_path:
                tmp_path = cached_path
                from_cache = True
            else:
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
                    tmp_path = tmp_file.name
                from_cache = False
                
                print(f"Generazione audio per: {text[:50]}...")
                
                # Ottimizzazioni per testi lunghi
                if len(text) > 200:
                    # Per testi lunghi, dividi in frasi più corte
                    # ma per ora generiamo tutto insieme
                    pass
                
                # Genera audio con parametri ottimizzati
                generation_params = {
                    "text": text,
                    "language": self.language,
                    "file_path": tmp_path,
                    "temperature": self.temperature,
                    "length_penalty": self.length_scale,
                    "repetition_penalty": 5.0,  # Riduce ripetizioni
                    "top_k": 50,
                    "top_p": 0.85,
                    "speed": 1.0  # Velocità normale
                }
                
                if self.speaker_wav and os.path.exists(self.speaker_wav):
                    generation_params["speaker_wav"] = self.speaker_wav
                
                # Genera con gestione warning lunghezza
                import time
                start_time = time.time()
                
                self.tts.tts_to_file(**generation_params)
                
                generation_time = time.time() - start_time
                print(f"Audio generato in {generation_time:.1f} secondi")
                
                # Salva in cache se non troppo grande
                if not from_cache and len(text) < 500:
                    self._save_to_cache(text, tmp_path)
            
            print("Avvio riproduzione...")
            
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
            
            # Pulisci file temporaneo solo se non è dalla cache
            if not from_cache:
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
    
    def clear_cache(self) -> None:
        """Pulisce la cache TTS"""
        try:
            import shutil
            shutil.rmtree(self._cache_dir)
            os.makedirs(self._cache_dir, exist_ok=True)
            print("Cache TTS pulita")
        except:
            pass