"""Relative look for the separate PLAY viewer on Windows."""
import ctypes as _ct
from ctypes import wintypes as _wt
import os as _os
import time as _time


class PlayWindow:
    def __init__(self, title):
        self.title=title
        self.pid=_os.getpid()
        self.api=_ct.WinDLL('user32')
        self.api.GetForegroundWindow.restype=_wt.HWND
        self.api.GetAsyncKeyState.restype=_wt.SHORT

    def foreground(self):
        window=self.api.GetForegroundWindow()
        if not window:return None
        hwnd=_wt.HWND(window)
        pid=_wt.DWORD()
        self.api.GetWindowThreadProcessId(hwnd,_ct.byref(pid))
        if pid.value!=self.pid or self.api.IsIconic(hwnd):return None
        title=_ct.create_unicode_buffer(512)
        self.api.GetWindowTextW(hwnd,title,len(title))
        if title.value!=self.title:return None
        if self.api.GetAsyncKeyState(0x12)&0x8000:return None  # Alt
        rect=_wt.RECT()
        if not self.api.GetClientRect(hwnd,_ct.byref(rect)):return None
        if rect.right<32 or rect.bottom<32:return None
        center=_wt.POINT(rect.right//2,rect.bottom//2)
        if not self.api.ClientToScreen(hwnd,_ct.byref(center)):return None
        return window,center.x,center.y

    def position(self):
        p=_wt.POINT()
        if self.api.GetCursorPos(_ct.byref(p)):return p.x,p.y

    def center(self,view):
        window,x,y=view
        return self.api.GetForegroundWindow()==window and self.api.SetCursorPos(x,y)


class SumpMouse:
    def __init__(self,game):
        import td
        self.panel=game.op('PLAY')
        self.window=PlayWindow(self.panel.path) if _os.name=='nt' else None
        self.view=None
        # Save a click even when it starts and ends between rendered frames.
        self.presses={}
        for i,(name,button) in enumerate((('click','lselect'),('lock','mselect'))):
            node=game.op('sump_'+name)
            if node is None:
                node=game.create(td.panelexecuteDAT,'sump_'+name)
                node.nodeX,node.nodeY=3370+150*i,1670
            node.par.panels=self.panel
            node.par.panelvalue=button
            node.text="""import time
def onOffToOn(panelValue):
    me.store('clicked',time.monotonic())
"""
            node.store('clicked',0.)
            self.presses[name]=node
        self.click=self.presses['click']

    def modifier(self,vk):
        return bool(self.window and self.window.api.GetAsyncKeyState(vk)&0x8000)

    def actions(self,buttons):
        # Consume the capture click without swinging. Discard any stale presses
        # from the island, the map or the viewer that lost focus.
        now=_time.monotonic()
        for name,key in (('click','attack'),('lock','lock')):
            node=self.presses[name]
            stamp=node.fetch('clicked',0.)
            if self.view and stamp and now-stamp<.3:buttons[key]=True
            if name!='click' and stamp:node.store('clicked',0.)

    def release(self):
        if self.view is not None:
            self.view=None
            self.panel.par.cursor=self.saved_cursor
        if self.click.fetch('clicked',0.):self.click.store('clicked',0.)

    def sample(self,enabled):
        clicked=self.click.fetch('clicked',0.)
        if clicked:self.click.store('clicked',0.)
        if not enabled or self.window is None:
            self.release()
            return 0,0
        if self.view is None and not (clicked and _time.monotonic()-clicked<.35):
            return 0,0
        view=self.window.foreground()
        if view is None or (self.view and view[0]!=self.view[0]):
            self.release()
            return 0,0
        # The first sample and a resized viewer establish a new origin.
        if self.view!=view:
            if not self.window.center(view):
                self.release()
                return 0,0
            if self.view is None:
                self.saved_cursor=self.panel.par.cursor.eval()
                self.panel.par.cursor='invisible'
            self.view=view
            return 0,0
        point=self.window.position()
        if point==view[1:]:return 0,0
        if point is None or not self.window.center(view):
            self.release()
            return 0,0
        return point[0]-view[1],point[1]-view[2]
