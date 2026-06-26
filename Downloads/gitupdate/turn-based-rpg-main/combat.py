import pygame as py, sys, random
from settings import *
from entities import Entity
from support import mouse_pos
from gui import DialogueBox, Button

SPELL_TO_ICON = {
    'Fire Ball': 'fire_spell',
    'Healing Light': 'healing_spell',
    'Quick Attack': 'poison_dagger',
    'Cleave Slash': 'thorn_vine_spell',
    'Precision Shot': 'blinding_light_spell',
    'Shield Bash': 'fortify_spell',
    'Ice Barrier': 'ice_spell',
    'Thunder Strike': 'lightning_spell',
    'Enrage': 'frenzy_spell_(critical_booster)',
    'Lifedrain': 'water_spell',
}


class Combat:
    def __init__(self, game):
        self.game = game
        self.display = game.display
        self.all_assets = game.all_assets
        self.font = game.font

        self.allies_data = [game.mage_1_data]
        self.enemies_data = [game.knight_1_data]

        self.allies = [Entity((100 - i * 5, 70 + i * 30), ally) for i, ally in enumerate(self.allies_data)]
        self.enemies = [Entity((220 + i * 5, 70 + i * 30), enemy, True) for i, enemy in enumerate(self.enemies_data)]
        self.entities = self.allies + self.enemies

        self.state = 'init'
        self.last_state = ''
        self.next_state = 'choosing'

        self.current_ally = None
        self.entities_order = []
        self.choosing_index = 0
        self.pending_actions = []
        self.selecting_target = False
        self.selected_action = None

        self.padding = 3
        self.current_dialogue = DialogueBox(
            self.game,
            (self.padding, self.display.get_height() - 54 - self.padding),
            ['Battle started!', 'Give your best and good luck!']
        )
        self.buttons = []
        self.space_key_release = True
        self.left_click = False

    # ── helpers ──────────────────────────────────────────────────────────────

    def get_order(self):
        self.entities_order = sorted(
            self.entities.copy(),
            key=lambda e: e.stats.get('speed', 0),
            reverse=True
        )

    def needs_target(self, action_name):
        action = ACTIONS[action_name]
        return 'phy damage' in action or 'spe damage' in action

    def apply_action(self, actor, action_name, target):
        action = ACTIONS[action_name]
        lines = []

        if 'phy damage' in action:
            base = action['phy damage'] + actor.stats.get('phy attack', 0) // 2
            actual = target.take_damage(base, 'phy')
            lines.append(f'{actor.name} hits {target.name} for {actual} dmg!')

        if 'spe damage' in action:
            base = action['spe damage'] + actor.stats.get('spe attack', 0) // 2
            actual = target.take_damage(base, 'spe')
            lines.append(f'{actor.name} blasts {target.name} for {actual} dmg!')

        if 'heal' in action:
            healed = actor.heal(action['heal'])
            lines.append(f'{actor.name} heals for {healed} HP!')

        if 'attack boost' in action:
            boost = action['attack boost']
            actor.stats['phy attack'] = actor.stats.get('phy attack', 0) + boost
            actor.stats['spe attack'] = actor.stats.get('spe attack', 0) + boost
            lines.append(f'{actor.name} powers up! ATK+{boost}')

        if 'defense reduce' in action:
            actor.stats['phy defense'] = max(0, actor.stats.get('phy defense', 0) - action['defense reduce'])

        if 'defense boost' in action:
            boost = action['defense boost']
            actor.stats['phy defense'] = actor.stats.get('phy defense', 0) + boost
            lines.append(f'{actor.name} fortifies! DEF+{boost}')

        return lines if lines else [f'{actor.name} uses {action_name}!']

    def setup_action_buttons(self, entity):
        self.buttons = []
        bar_x = self.padding + 5
        bar_y = self.display.get_height() - 54 - self.padding + 5
        spell_icons = self.all_assets['spell_icons']

        for i, action_name in enumerate(sorted(entity.actions)):
            icon_key = SPELL_TO_ICON.get(action_name)
            icon = spell_icons.get(icon_key) if icon_key else None
            if icon is None:
                icon = py.Surface((16, 16))
                icon.fill((80, 80, 200))
            btn = Button((bar_x + i * 22, bar_y), icon, label=action_name)
            self.buttons.append(btn)

    def _advance_choosing(self):
        ally_order = [e for e in self.entities_order if e in self.allies and e.is_alive()]
        if self.choosing_index < len(ally_order):
            self.current_ally = ally_order[self.choosing_index]
            self.setup_action_buttons(self.current_ally)
        else:
            self.state = 'action'

    # ── state machine ────────────────────────────────────────────────────────

    def state_machine(self, entering):
        if self.state == 'init':
            if self.current_dialogue and self.current_dialogue.done:
                self.current_dialogue = None
                self.state = 'choosing'
            return

        if self.state == 'choosing':
            if entering:
                self.get_order()
                self.choosing_index = 0
                self.pending_actions = []
                self.selecting_target = False
                self._advance_choosing()
                return

            if not self.selecting_target:
                for btn in self.buttons:
                    if btn.hovering and self.left_click:
                        self.selected_action = btn.label
                        if self.needs_target(self.selected_action):
                            self.selecting_target = True
                            self.buttons = []
                        else:
                            self.pending_actions.append((self.current_ally, self.selected_action, self.current_ally))
                            self.choosing_index += 1
                            self._advance_choosing()
                        break
            else:
                for enemy in self.enemies:
                    if enemy.is_alive() and enemy.rect().collidepoint(mouse_pos()) and self.left_click:
                        self.pending_actions.append((self.current_ally, self.selected_action, enemy))
                        self.selecting_target = False
                        self.choosing_index += 1
                        self._advance_choosing()
                        break
            return

        if self.state == 'action':
            if entering:
                # Enemy AI
                for enemy in self.enemies:
                    if enemy.is_alive():
                        action_name = random.choice(sorted(enemy.actions))
                        if self.needs_target(action_name):
                            alive_allies = [a for a in self.allies if a.is_alive()]
                            target = random.choice(alive_allies) if alive_allies else enemy
                        else:
                            target = enemy
                        self.pending_actions.append((enemy, action_name, target))

                self.pending_actions.sort(key=lambda x: x[0].stats.get('speed', 0), reverse=True)

                lines = []
                for actor, action_name, target in self.pending_actions:
                    if actor.is_alive():
                        lines.extend(self.apply_action(actor, action_name, target))
                self.pending_actions = []

                if not any(e.is_alive() for e in self.enemies):
                    lines.append('Victory! All enemies defeated!')
                    self.next_state = 'end'
                elif not any(a.is_alive() for a in self.allies):
                    lines.append('Defeat... Party has fallen.')
                    self.next_state = 'end'
                else:
                    self.next_state = 'choosing'

                self.current_dialogue = DialogueBox(
                    self.game,
                    (self.padding, self.display.get_height() - 54 - self.padding),
                    lines
                )
                self.buttons = []
                return

            if self.current_dialogue and self.current_dialogue.done:
                self.current_dialogue = None
                self.state = self.next_state
            return

    # ── rendering ────────────────────────────────────────────────────────────

    def draw_hp_bar(self, entity):
        r = entity.rect()
        bar_w, bar_h = 20, 2
        bx = r.centerx - bar_w // 2
        by = r.top - 4
        ratio = entity.hp / entity.max_hp
        py.draw.rect(self.display, (100, 0, 0), (bx, by, bar_w, bar_h))
        py.draw.rect(self.display, (0, 200, 50), (bx, by, int(bar_w * ratio), bar_h))

    def render(self, dt):
        self.display.fill(BG_COLOR)
        self.display.blit(self.all_assets['grassland_background'], (0, 0))

        if self.state == 'choosing':
            self.display.blit(self.all_assets['action_bar'], (self.padding, self.display.get_height() - 54 - self.padding))

        for ally in self.allies:
            ally.update(dt)
            self.display.blit(self.all_assets['shadow'], py.Vector2(ally.rect().midbottom) - py.Vector2(8, 9))
            ally.render(self.display)
            self.draw_hp_bar(ally)

        for enemy in self.enemies:
            enemy.update(dt)
            self.display.blit(self.all_assets['shadow'], py.Vector2(enemy.rect().midbottom) - py.Vector2(8, 9))
            enemy.render(self.display)
            self.draw_hp_bar(enemy)
            if self.state == 'choosing' and self.selecting_target and enemy.rect().collidepoint(mouse_pos()):
                self.display.blit(self.all_assets['pointing_finger'], py.Vector2(enemy.rect().topleft) - py.Vector2(12, 0))

        if self.state == 'choosing' and not self.selecting_target:
            for ally in self.allies:
                if ally.rect().collidepoint(mouse_pos()):
                    self.display.blit(self.all_assets['pointing_finger'], py.Vector2(ally.rect().topright) + py.Vector2(2, 0))

        if self.current_dialogue:
            self.current_dialogue.render(self.display)

        for button in self.buttons:
            button.update()
            button.render(self.display)

        # HUD text
        bar_top = self.display.get_height() - 54 - self.padding
        if self.state == 'choosing' and self.current_ally:
            if not self.selecting_target:
                self.font.render(self.display, f'{self.current_ally.name}: choose action', (self.padding + 5, bar_top - 8))
            else:
                self.font.render(self.display, 'Choose target', (self.padding + 5, bar_top - 8))

    # ── event loop ───────────────────────────────────────────────────────────

    def event_loop(self):
        self.left_click = False
        for event in py.event.get():
            if event.type == py.QUIT:
                py.quit()
                sys.exit()
            if event.type == py.KEYDOWN:
                if event.key == py.K_SPACE and self.space_key_release:
                    self.space_key_release = False
                    if self.current_dialogue:
                        self.current_dialogue.skip()
            if event.type == py.KEYUP:
                if event.key == py.K_SPACE:
                    self.space_key_release = True
            if event.type == py.MOUSEBUTTONDOWN and event.button == 1:
                self.left_click = True

    def run(self, dt):
        entering = (self.last_state != self.state)
        self.last_state = self.state

        self.event_loop()
        self.state_machine(entering)
        self.render(dt)
