import asyncio

import numpy as np
import sounddevice as sd

player = sd.OutputStream(samplerate=24000, channels=1, dtype=np.int16)
player.start()


async def record_audio_chunk(duration=5, sample_rate=24000):
    """Record audio for a specified duration asynchronously."""
    # Use asyncio to run the blocking audio recording in a thread pool
    loop = asyncio.get_event_loop()

    def record_audio():
        audio_data = sd.rec(int(duration * sample_rate),
                            samplerate=sample_rate,
                            channels=1,
                            dtype=np.int16)
        sd.wait()
        return audio_data.tobytes()

    return await loop.run_in_executor(None, record_audio)
