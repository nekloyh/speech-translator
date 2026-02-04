from .base import VoiceCloningProvider
import httpx
from core.config import settings
from typing import BinaryIO, Optional
import json

class ElevenLabsProvider(VoiceCloningProvider):
    def __init__(self):
        self.api_key = settings.ELEVENLABS_API_KEY
        self.base_url = "https://api.elevenlabs.io/v1"

    async def clone_and_speak(self, text: str, sample_file: BinaryIO) -> bytes:
        if not self.api_key:
            # Fallback for dev without key
            raise ValueError("ELEVENLABS_API_KEY is missing")

        # 1. Add Voice (Instant Cloning) - MVP: Create a temp voice each time (Not efficient but simple)
        # In prod, we should check if voice exists or store voice_id in session
        
        # We need to read file content
        if hasattr(sample_file, 'seek'):
            sample_file.seek(0)
        file_content = sample_file.read()
        
        async with httpx.AsyncClient() as client:
            # Add Voice
            add_url = f"{self.base_url}/voices/add"
            files = {
                'files': ('sample.mp3', file_content, 'audio/mpeg')
            }
            data = {
                'name': 'Temp Session Voice',
                'description': 'Cloned voice for V2V session'
            }
            headers = {
                "xi-api-key": self.api_key
            }
            
            resp = await client.post(add_url, headers=headers, data=data, files=files)
            if resp.status_code != 200:
                print(f"ElevenLabs Clone Error: {resp.text}")
                raise Exception(f"Failed to clone voice: {resp.text}")
                
            voice_id = resp.json()['voice_id']
            print(f"Created temp voice: {voice_id}")
            
            # 2. TTS with new voice
            tts_url = f"{self.base_url}/text-to-speech/{voice_id}"
            tts_data = {
                "text": text,
                "model_id": "eleven_monolingual_v1",
                "voice_settings": {
                    "stability": 0.5,
                    "similarity_boost": 0.75
                }
            }
            # Creating headers again because 'files' usage in previous request might configure multipart
            json_headers = {
                "xi-api-key": self.api_key,
                "Content-Type": "application/json"
            }
            
            tts_resp = await client.post(tts_url, headers=json_headers, json=tts_data)
            if tts_resp.status_code != 200:
                print(f"ElevenLabs TTS Error: {tts_resp.text}")
                raise Exception(f"Failed to synthesize cloned voice: {tts_resp.text}")
                
            # Cleanup (Optional but good for free tier limits): Delete voice
            # For MVP speed, we might skip delete, but ElevenLabs has limit of 3 voices for free tier.
            # Let's try to delete it background? Or just hope user cleans up. 
            # Better to delete immediately for MVP to avoid "Max voices" error next run.
            await client.delete(f"{self.base_url}/voices/{voice_id}", headers=json_headers)
            
            return tts_resp.content
