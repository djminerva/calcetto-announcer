"""TTS module using Coqui XTTS v2"""
import os
import threading
import queue
import tempfile
from typing import Optional, List
import numpy as np
import sounddevice as sd
import soundfile as sf
import torch
import warnings
import re
from TTS.api import TTS
from TTS.tts.configs.xtts_config import XttsConfig


# Fix per PyTorch 2.6+ weights_only issue
torch.serialization.add_safe_globals([XttsConfig])
# Sopprimi warning per weights_only durante il caricamento
warnings.filterwarnings("ignore", category=FutureWarning, module="TTS")


class TTSPlayer:
    """Gestisce la sintesi vocale con Coqui XTTS"""
    
    # Limite di caratteri per XTTS v2 (ridotto per sicurezza)
    MAX_CHARS = 200
    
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
    
    def _split_text_intelligently(self, text: str) -> List[str]:
        """Divide il testo in chunk intelligenti rispettando il limite di caratteri"""
        if len(text) <= self.MAX_CHARS:
            return [text]
        
        chunks = []
        
        # Prima prova a dividere per frasi complete (punto esclamativo o punto)
        sentences = re.split(r'(?<=[.!?])\s*', text)
        
        current_chunk = ""
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
                
            # Se la singola frase è troppo lunga, dividila
            if len(sentence) > self.MAX_CHARS:
                # Dividi per virgole o altri segni
                parts = re.split(r'(?<=[,;:])\s*', sentence)
                for part in parts:
                    part = part.strip()
                    if not part:
                        continue
                        
                    if len(current_chunk) + len(part) + 1 <= self.MAX_CHARS:
                        current_chunk += (" " + part if current_chunk else part)
                    else:
                        if current_chunk:
                            chunks.append(current_chunk.strip())
                        # Se anche la parte è troppo lunga, troncala
                        if len(part) > self.MAX_CHARS:
                            chunks.append(part[:self.MAX_CHARS-3] + "...")
                            current_chunk = ""
                        else:
                            current_chunk = part
            else:
                # Se aggiungere questa frase supera il limite
                if current_chunk and len(current_chunk) + len(sentence) + 1 > self.MAX_CHARS:
                    chunks.append(current_chunk.strip())
                    current_chunk = sentence
                else:
                    current_chunk += (" " + sentence if current_chunk else sentence)
        
        # Non dimenticare l'ultimo chunk
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        # Rimuovi chunk che sono solo punteggiatura
        chunks = [c for c in chunks if c and not all(ch in '.,;:!?' for ch in c)]
        
        # Log per debug
        print(f"Testo diviso in {len(chunks)} parti:")
        for i, chunk in enumerate(chunks):
            print(f"  Parte {i+1}: '{chunk}' ({len(chunk)} caratteri)")
        
        return chunks
    
    def _get_cache_key(self, text: str) -> str:
        """Genera chiave cache per il testo"""
        import hashlib
        params = f"{text}_{self.temperature}_{self.length_scale}_{self.speaker_wav}"
        return hashlib.md5(params.encode()).hexdigest()
    
    def _get_cached_audio(self, text: str) -> Optional[str]:
        """Verifica se l'audio è in cache"""
        cache_key = self._get_cache_key(text)
        cache_path = os.path.join(self._cache_dir, f"{cache_key}.wav")
        
        if os.path.exists(cache_path):
            print(f"Audio trovato in cache")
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
            
        # Non avviare se già in riproduzione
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
            # Dividi il testo se necessario
            text_chunks = self._split_text_intelligently(text)
            
            if not text_chunks:
                print("Nessun testo da sintetizzare")
                return
            
            audio_files = []
            
            for i, chunk in enumerate(text_chunks):
                if self._stop_event.is_set():
                    break
                
                # Controlla cache
                cached_path = self._get_cached_audio(chunk)
                
                if cached_path:
                    audio_files.append((cached_path, True))  # True = dalla cache
                else:
                    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
                        tmp_path = tmp_file.name
                    
                    print(f"Generazione audio parte {i+1}/{len(text_chunks)}: {chunk[:50]}...")
                    
                    # Genera audio con parametri ottimizzati
                    generation_params = {
                        "text": chunk,
                        "language": self.language,
                        "file_path": tmp_path,
                        "temperature": self.temperature,
                        "length_penalty": self.length_scale,
                        "repetition_penalty": 5.0,
                        "top_k": 50,
                        "top_p": 0.85,
                        "speed": 1.0
                    }
                    
                    if self.speaker_wav and os.path.exists(self.speaker_wav):
                        generation_params["speaker_wav"] = self.speaker_wav
                    
                    try:
                        self.tts.tts_to_file(**generation_params)
                        audio_files.append((tmp_path, False))  # False = non dalla cache
                        
                        # Salva in cache se non troppo grande
                        if len(chunk) < 150:
                            self._save_to_cache(chunk, tmp_path)
                    except Exception as e:
                        print(f"Errore generazione chunk {i+1}: {e}")
                        continue
            
            if not audio_files:
                print("Nessun audio generato")
                return
            
            # Riproduci tutti i chunk in sequenza
            print("Avvio riproduzione...")
            
            for i, (audio_path, from_cache) in enumerate(audio_files):
                if self._stop_event.is_set():
                    break
                
                print(f"Riproduzione parte {i+1}/{len(audio_files)}")
                
                try:
                    # Riproduci audio
                    data, samplerate = sf.read(audio_path)
                    
                    # Normalizza volume
                    data = data * 0.8
                    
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
                    
                    stream = sd.OutputStream(
                        samplerate=samplerate,
                        channels=2,
                        callback=callback,
                        blocksize=2048
                    )
                    
                    with stream:
                        event.wait()
                    
                    # Piccola pausa tra chunk per naturalezza
                    if i < len(audio_files) - 1:
                        threading.Event().wait(0.15)
                        
                except Exception as e:
                    print(f"Errore riproduzione chunk {i+1}: {e}")
                    continue
            
            # Pulisci file temporanei (non cache)
            for path, from_cache in audio_files:
                if not from_cache:
                    try:
                        os.unlink(path)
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