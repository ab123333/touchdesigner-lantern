from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from runpy import run_path

runtime = run_path(str(Path(__file__).resolve().parents[1]/'touchdesigner/storybook/orbit/departure.py'))
Reentry, Passage = runtime['Reentry'], runtime['Passage']


class QuietWindow(TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder=Path(tmp.name)
        self.now=1700000000.
        self.cache=self.reopen()
    def reopen(self):
        return Reentry(self.folder,lambda:self.now)
    def test_restart_and_boundary(self):
        self.assertFalse(self.cache.recent())
        self.cache.remember()
        self.now+=599.99
        self.assertTrue(self.reopen().recent())
        self.now+=.01
        self.assertFalse(self.reopen().recent())
    def test_last_exit(self):
        self.cache.remember()
        self.now+=597.
        nxt=self.reopen()
        nxt.remember()
        self.now+=400.
        self.assertTrue(self.reopen().recent())
        self.now+=200.
        self.assertFalse(self.reopen().recent())
    def test_clock_reset_and_broken_file(self):
        self.cache.remember()
        self.now-=30.
        self.assertFalse(self.reopen().recent())
        for obj in ('[]','{"cut":1,"last":null}','{','{"cut":0}'):
            self.cache.file.write_text(obj)
            self.assertFalse(self.reopen().recent())
    def test_readonly(self):
        self.cache.file.parent.touch()
        self.cache.remember()
        self.assertTrue(self.cache.recent())
    def test_error_does_not_write(self):
        from types import SimpleNamespace as NS
        p=Passage(NS(game=NS(op=lambda _:None),router=NS(host=NS(fail='no frame'))),self.folder)
        p.begin(self.folder/'Windows'/'City'/'Binaries'/'Win64'/'race.exe')
        self.assertEqual(p.reason,'missing')
        p.exit()
        self.assertFalse(p.cache.recent())
        p.eligible=True
        p.exit()
        self.assertFalse(p.cache.recent())

if __name__=='__main__':main()
