def onCook(s):
    import numpy as np
    palette=s.fetch('palette',None)
    if palette is None:
        palette=np.zeros((37,3,4),dtype='f')
    s.copyNumpyArray(palette)
