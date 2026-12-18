"""Offline regression coverage for the resolved runtime, no accounts required."""
import importlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image
import soundfile as sf
import moviepy.editor as mp


class RuntimeTests(unittest.TestCase):
    def test_cli_imports_all_pipeline_dependencies(self):
        result = subprocess.run([sys.executable, 'main.py', '--help'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('Slowed with Reverb Pipeline', result.stdout)
        importlib.import_module('src.uploadvideo')

    def test_downloader_retains_wav_extraction_contract(self):
        from src import ytdl
        with patch.object(ytdl, 'YoutubeDL') as factory:
            downloader = factory.return_value.__enter__.return_value
            downloader.download.return_value = 0
            code, path = ytdl.downloadAudio('Example Song', 'Artist')
            self.assertEqual(code, 0)
            self.assertTrue(path.endswith('Artist_ExampleSong.wav'))
            downloader.download.assert_called_once_with('ytsearch:Example Song Artist lyrics')
            self.assertEqual(factory.call_args.args[0]['postprocessors'][0]['preferredcodec'], 'wav')
        # Construct the real patched downloader too, without accessing the network.
        from yt_dlp import YoutubeDL
        with YoutubeDL({'quiet': True}) as downloader:
            self.assertTrue(callable(downloader.download))

    def test_stereo_audio_processing_and_video_render(self):
        from src import slowedwreverb, videocreation
        Path('.cache').mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir='.cache') as directory:
            root = Path(directory)
            rate = 8000
            tone = np.sin(2 * np.pi * 440 * np.arange(rate // 2) / rate) * 0.1
            source = root / 'source.wav'
            sf.write(source, np.column_stack([tone, tone]), rate)
            slowed = root / 'slowed'
            slowed.mkdir()
            with patch.object(slowedwreverb, 'SLOWED_PATH', str(slowed)):
                audio_path = slowedwreverb.slowedreverb(str(source), slowfactor=0.1)
            audio, output_rate = sf.read(audio_path)
            self.assertEqual(output_rate, 7200)
            self.assertEqual(audio.shape, (4000, 2))
            self.assertTrue(np.isfinite(audio).all())
            self.assertGreater(np.max(np.abs(audio)), 0)
            gif = root / 'input.gif'
            frames = [Image.new('RGB', (32, 24), color) for color in ('red', 'blue')]
            frames[0].save(gif, save_all=True, append_images=frames[1:], duration=100, loop=0)
            # Isolate the existing optional ImageMagick/font dependency. All GIF
            # decoding, modern Pillow resizing, audio and H.264 encoding are real.
            def title_stub(**kwargs):
                return mp.ColorClip((80, 20), color=(255, 255, 255))
            with patch.object(videocreation, 'VIDEO_PATH', str(root)), patch.object(videocreation, 'TextClip', side_effect=title_stub):
                output = videocreation.createVideoFromGIF(audio_path, str(gif), 'smoke')
            self.assertGreater(os.path.getsize(output), 0)
            with mp.VideoFileClip(output) as clip:
                self.assertEqual(clip.size, [1280, 720])
                self.assertGreater(clip.duration, 0)
                self.assertIsNotNone(clip.audio)
                self.assertEqual(clip.get_frame(0).shape, (720, 1280, 3))


if __name__ == '__main__':
    unittest.main()
