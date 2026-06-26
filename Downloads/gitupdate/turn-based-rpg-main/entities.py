import pygame as py

class Entity:
    def __init__(self, pos, data, flip=False):
        self.pos = pos
        self.data = data
        self.graphics = data['graphics']
        self.name = data['name']
        self.stats = data['stats'].copy()
        self.actions = data['actions']
        self.flip = flip

        self.hp = self.stats.get('hp', 100)
        self.max_hp = self.hp

        self.frame = 0
        self.image = self.graphics[self.frame]

        self.chosen_action = None
        self.chosen_target = None

    def rect(self):
        return py.Rect(self.pos[0], self.pos[1], self.image.get_width(), self.image.get_height())

    def animate(self, dt, anim_speed=8):
        self.frame += dt * anim_speed
        if self.frame >= len(self.graphics):
            self.frame = 0
        self.image = self.graphics[int(self.frame)]

    def render(self, display):
        display.blit(py.transform.flip(self.image, self.flip, False), self.pos)

    def update(self, dt):
        self.animate(dt)

    def is_alive(self):
        return self.hp > 0

    def take_damage(self, amount, damage_type='phy'):
        defense = self.stats.get(f'{damage_type} defense', 0)
        actual = max(1, int(amount * 100 // (100 + defense)))
        self.hp = max(0, self.hp - actual)
        return actual

    def heal(self, amount):
        healed = min(amount, self.max_hp - self.hp)
        self.hp += healed
        return healed
