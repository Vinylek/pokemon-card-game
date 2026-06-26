WIDTH, HEIGHT = 1280,720
TILE_SIZE = 16
# COLOR
WHITE = (255,255,255)
BLACK = (0,0,0)
BG_COLOR = BLACK

FPS = 60

# GAME
ACTIONS = {
    'Fire Ball': {'spe damage': 50, 'effect': {'burn': 0.1}},
    'Healing Light': {'heal': 60},
    'Quick Attack': {'phy damage': 40, 'effect': {'priority': 10}},
    'Cleave Slash': {'phy damage': 40, 'effect': {'zone': 2}},
    'Precision Shot': {'phy damage': 30, 'effect': {'critical': 0.35}},
    'Shield Bash': {'phy damage': 30, 'effect': {'flinch': 0.2}},
    'Ice Barrier': {'defense boost': 20},
    'Thunder Strike': {'spe damage': 40, 'effect': {'paralyze': 0.1}},
    'Enrage': {'attack boost': 30, 'defense reduce': 30},
    'Lifedrain': {'spe damage': 60, 'heal': 30}
}