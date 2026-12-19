# One clock, advanced exclusively by DragonCampaign. The CHOP is read-only.
running=False
def restart():
    global _game
    _game=DragonGame()
restart()

def onCook(s):
    s.clear()
    g=_game
    for name,value in dict(x=g.x, y=g.y, phase=g.phase, time=g.clock, camera=g.hand_x>=0,
                           lift=g.lift, sniff=g.sniff, blast=g.blast, door=g.door).items():
        s.appendChan(name)[0]=float(value)
