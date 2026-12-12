"""Short original bell tones. Windows plays cached WAVs asynchronously."""
class Chimes:
    def __init__(self, folder):
        self.folder = folder
        self.status = 'ready'
        try:
            import ctypes
            import wave
            import numpy as np
            self.output = ctypes.windll.winmm.PlaySoundW
            self.output.argtypes = (ctypes.c_wchar_p, ctypes.c_void_p, ctypes.c_uint)
            for key, notes in {
                    'note0':(392,), 'note1':(523.25,), 'note2':(659.25,), 'tick':(840,),
                    'turn':(493.88, 587.33), 'miss':(329.63,246.94),
                    'win':(392,523.25,659.25,784)}.items():
                path = self.path(key)
                if path.is_file():
                    continue
                size = 22050
                short = key in ('tick','turn')
                length = int(size*(.11 if short else .55))
                interval = int(size*(.052 if short else .095))
                mix = np.zeros(length+interval*(len(notes)-1))
                t = np.arange(length)/size
                env = np.minimum(t*200,1)*np.exp(-t*(45 if short else 10))
                for j, freq in enumerate(notes):
                    w = t*math.tau*freq
                    bell = np.sin(w)+.31*np.sin(2.01*w)+.11*np.sin(4.15*w)
                    mix[interval*j:interval*j+length] += bell*env
                with wave.open(str(path),'wb') as wav:
                    wav.setparams((1,2,size,0,'NONE',''))
                    wav.writeframes((mix*(1800 if short else 4200)).astype('<i2').tobytes())
        except (ImportError, OSError, AttributeError) as e:
            self.status = str(e)

    def path(self, key):
        return self.folder/('paper-1-'+key+'.wav')

    def play(self, key):
        if self.status == 'ready':
            # SND_FILENAME | SND_ASYNC | SND_NODEFAULT
            self.output(str(self.path(key)), None, 0x20003)
