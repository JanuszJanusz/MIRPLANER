"""Testy sterowania muzyką bez fizycznego urządzenia audio."""
import unittest
from unittest.mock import patch, Mock
from types import SimpleNamespace
import test_sprint3  # zapewnia import również w środowisku bez Pygame
import soundtrack

class SoundtrackTests(unittest.TestCase):
    def setUp(self):
        self.pg=SimpleNamespace(KEYDOWN=1,K_F6=6,K_F7=7,K_F8=8,error=RuntimeError,mixer=Mock(),time=Mock())
        self.pg.time.get_ticks.return_value=100
        self.patch=patch.object(soundtrack,'pg',self.pg);self.patch.start();self.addCleanup(self.patch.stop)
    def test_loop_and_controls(self):
        s=soundtrack.Soundtrack();s.start();self.assertTrue(s.available)
        self.pg.mixer.music.play.assert_called_once_with(loops=-1,fade_ms=650)
        self.assertTrue(s.handle(SimpleNamespace(type=1,key=6)));self.pg.mixer.music.set_volume.assert_called_with(0)
        s.handle(SimpleNamespace(type=1,key=8));self.pg.mixer.music.set_volume.assert_called_with(.65)
        for _ in range(10):s.handle(SimpleNamespace(type=1,key=8))
        self.assertEqual(s.volume,1)
        for _ in range(12):s.handle(SimpleNamespace(type=1,key=7))
        self.assertEqual(s.volume,0)
        self.assertFalse(s.handle(SimpleNamespace(type=1,key=99)))
    def test_no_audio_device(self):
        self.pg.mixer.music.load.side_effect=RuntimeError('audio unavailable')
        s=soundtrack.Soundtrack();s.start();self.assertFalse(s.available)
        self.assertTrue(s.handle(SimpleNamespace(type=1,key=6)))
    def test_asset(self):
        with soundtrack.TRACK.open('rb') as f:self.assertEqual(f.read(4),b'OggS')
