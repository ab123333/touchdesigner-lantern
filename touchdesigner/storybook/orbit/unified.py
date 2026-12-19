"""Home page and progress for the dragon campaign with the island race."""

def inherit_album(save, island):
    # The first two chapter stamps still have the same meaning. The old
    # third stamp was for Night Watch and must not unlock One Paper Sneeze.
    original = save.path.with_name('album.json')
    if save.path.exists() or not original.is_file():
        return
    TravelSave(original, island)
    island.clears &= 3
    save.sync(island, force=True)


class UnifiedCampaign(DragonCampaign):
    def start_page(self):
        inherit_album(self.save, self.island)
        self.draw_island()

    def update(self, buttons, dt, hand=None):
        super().update(buttons, dt, hand)
        if self.current == 2 and self.models[2]._game.won and not self.island.clears & 4:
            self.island.clears |= 4
            self.save.sync(self.island)
