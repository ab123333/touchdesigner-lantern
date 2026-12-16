"""Keyboard In DAT callbacks for the chapter and model-view shortcuts."""


def onKey(dat, key, character, alt, lAlt, rAlt, ctrl, lCtrl, rCtrl, shift, lShift, rShift, state, time):
    k = str(key).lower()
    if k not in ('1', '2', '3', 'o'):
        return
    pressed = dat.fetch('pressed')
    if not state:
        pressed.discard(k)
    elif not (alt or ctrl) and k not in pressed:
        pressed.add(k)
        if dat.parent().par.Keyboard and dat.parent().par.Active:
            dat.fetch('pending').add(k)


def onShortcut(dat, shortcutName, time):
    pass
