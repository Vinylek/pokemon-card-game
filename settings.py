

WIDTH, HEIGHT = 960 , 600 # width and height of the window
D_WIDTH, D_HEIGHT = WIDTH*0.5, HEIGHT*0.5 # width and height of the display

# POSITION
DECK_POS = (439, 246)
HAND_CENTER_POS = (D_WIDTH//2, 288)
STEP_VALID_BUTTON_POS = (410, 160)
OPP_HAND_CENTER_POS = (D_WIDTH//2, 0)
INFO_POS = (42, 151)
GRAVEYARD_POS = (D_WIDTH-DECK_POS[0], DECK_POS[1])
OPP_GRAVEYARD_POS = (D_WIDTH-DECK_POS[0], D_HEIGHT-DECK_POS[1])
QUIT_POS = (D_WIDTH-50, 50)

# COLOR
WHITE = (255,255,255)
BLACK = (0,0,0)
RED = (255,0,0)
GREEN = (0,255,0)
BLUE = (0,0,255)    
BG_COLOR = (30,30,30)

CARD_SIZE = (57, 80)
CARD_TEXT_ALPHA = 200


FPS = 60

TYPE = {1:"Grass", 2:"Fire", 3:"Water", 4:"Electric", 5:"Psychic", 6:"Fighting", 7:"Normal", 8:"Rock", 9:"Ground", 10:"Flying", 11:"Bug", 12:"Poison", 13:"Ice", 14:"Dragon", 15:"Ghost", 16:"Steel", 17:"Dark", 18:"Fairy"}
TYPE_CHART = {
1 : {1: 1, 2: 1, 3: 2, 4: 1, 5: 1, 6: 1, 7: 1, 8: 2, 9: 2, 10: 0.5, 11: 0.5, 12: 0.5, 13: 0.5, 14: 0.5, 15: 1, 16: 0.5, 17: 1, 18: 1},
2 : {1: 1, 2: 0.5, 3: 0.5, 4: 1, 5: 2, 6: 2, 7: 1, 8: 1, 9: 1, 10: 1, 11: 1, 12: 2, 13: 0.5, 14: 0.5, 15: 1, 16: 2, 17: 1, 18: 1},
3 : {1: 1, 2: 2, 3: 0.5, 4: 1, 5: 1, 6: 1, 7: 1, 8: 1, 9: 2, 10: 1, 11: 1, 12: 1, 13: 1, 14: 0.5, 15: 1, 16: 1, 17: 1, 18: 1},
4 : {1: 1, 2: 1, 3: 2, 4: 0.5, 5: 0.5, 6: 1, 7: 1, 8: 1, 9: 0, 10: 2, 11: 1, 12: 1, 13: 1, 14: 1, 15: 1, 16: 1, 17: 1, 18: 1},
5 : {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 1, 9: 1, 10: 1, 11: 2, 12: 1, 13: 1, 14: 1, 15: 2, 16: 1, 17: 0.5, 18: 1},
6 : {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 1, 7: 2, 8: 0.5, 9: 2, 10: 0.5, 11: 0.5, 12: 0.5, 13: 2, 14: 1, 15: 1, 16: 1, 17: 2, 18: 2},
7 : {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 1, 9: 1, 10: 1, 11: 1, 12: 1, 13: 0, 14: 1, 15: 1, 16: 1, 17: 1, 18: 1},
8 : {1: 1, 2: 2, 3: 1, 4: 1, 5: 1, 6: 2, 7: 1, 8: 0.5, 9: 0.5, 10: 2, 11: 1, 12: 1, 13: 1, 14: 1, 15: 1, 16: 2, 17: 1, 18: 1},
9 : {1: 1, 2: 0.5, 3: 1, 4: 2, 5: 0.5, 6: 1, 7: 1, 8: 2, 9: 1, 10: 0, 11: 2, 12: 0.5, 13: 2, 14: 1, 15: 1, 16: 1, 17: 1, 18: 1},
10 : {1: 1, 2: 1, 3: 1, 4: 0.5, 5: 2, 6: 1, 7: 1, 8: 0.5, 9: 1, 10: 1, 11: 0.5, 12: 1, 13: 1, 14: 1, 15: 1, 16: 1, 17: 1, 18: 1},
11 : {1: 1, 2: 0.5, 3: 1, 4: 1, 5: 1, 6: 2, 7: 1, 8: 2, 9: 1, 10: 2, 11: 1, 12: 1, 13: 1, 14: 1, 15: 1, 16: 1, 17: 1, 18: 0.5},
12 : {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 1, 9: 2, 10: 1, 11: 1, 12: 0.5, 13: 1, 14: 1, 15: 1, 16: 1, 17: 1, 18: 2},
13 : {1: 2, 2: 2, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 2, 9: 2, 10: 2, 11: 2, 12: 1, 13: 0.5, 14: 1, 15: 1, 16: 1, 17: 1, 18: 1},
14 : {1: 1, 2: 0.5, 3: 0.5, 4: 0.5, 5: 1, 6: 1, 7: 1, 8: 1, 9: 1, 10: 1, 11: 1, 12: 1, 13: 2, 14: 2, 15: 1, 16: 1, 17: 1, 18: 2},
15 : {1: 0, 2: 1, 3: 1, 4: 1, 5: 1, 6: 0, 7: 1, 8: 1, 9: 1, 10: 1, 11: 1, 12: 1, 13: 1, 14: 1, 15: 2, 16: 1, 17: 2, 18: 1},
16 : {1: 1, 2: 0.5, 3: 0.5, 4: 0.5, 5: 1, 6: 2, 7: 1, 8: 2, 9: 1, 10: 1, 11: 1, 12: 1, 13: 0.5, 14: 0.5, 15: 1, 16: 0.5, 17: 1, 18: 0.5},
17 : {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 1, 9: 1, 10: 1, 11: 2, 12: 1, 13: 1, 14: 1, 15: 0.5, 16: 1, 17: 0.5, 18: 0.5},
18 : {1: 1, 2: 0.5, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 1, 9: 1, 10: 1, 11: 1, 12: 2, 13: 1, 14: 1, 15: 1, 16: 2, 17: 2, 18: 1}
}




# CARD_DATA = {
        # 1 :{
        #     "card_name":"Bulbasaur",
        #     "card_stage":1,
        #     "card_evo":2,
        #     'card_type_a':1,
        #     "card_type_b":12,
        #     "card_base_hp":45,
        #     "card_base_atk":49,
        #     "card_base_def":49},
        # 2 :{
        #     "card_name":"Ivysaur",
        #     "card_stage":2,
        #     "card_evo":3,
        #     'card_type_a':1,
        #     "card_type_b":12,
        #     "card_base_hp":60,
        #     "card_base_atk":62,
        #     "card_base_def":63},
        # 3 :{
        #     "card_name":"Venusaur",
        #     "card_stage":3,
        #     "card_evo":4, 
        #     'card_type_a':1, # plant
        #     "card_type_b":12, # poison
        #     "card_base_hp":80,
        #     "card_base_atk":82,
        #     "card_base_def":83},
        # 4 :{
        #     "card_name": "Venusaur",
        #     "card_stage":4,
        #     "card_evo":-1, # no evolution
        #     'card_type_a':1, # plant
        #     "card_type_b":12, # poison
        #     "card_base_hp":80,
        #     "card_base_atk":100,
        #     "card_base_def":123},
        # 5 :{
        #     "card_name":"Charmander",
        #     "card_stage":1,
        #     "card_evo":6,
        #     'card_type_a':2, # fire
        #     "card_type_b":-1, # no type
        #     "card_base_hp":39,
        #     "card_base_atk":52,
        #     "card_base_def":43
        #     },
        # 6 :{
        #     "card_name":"Charmeleon",
        #     "card_stage":2,
        #     "card_evo":7,
        #     'card_type_a':2, # fire
        #     "card_type_b":-1, # no type
        #     "card_base_hp":58,
        #     "card_base_atk":64,
        #     "card_base_def":58},
        # 7 :{
        #     "card_name":"Charizard",
        #     "card_stage":3,
        #     "card_evo":8,
        #     'card_type_a':2, # fire
        #     "card_type_b":10, # flying
        #     "card_base_hp":78,
        #     "card_base_atk":84,
        #     "card_base_def":78},
        # 8 :{
        #     "card_name": "Charizard X",
        #     "card_stage":4,
        #     "card_evo":-1, # no evolution
        #     'card_type_a':2, # fire
        #     "card_type_b":6, # fighting
        #     "card_base_hp":78,
        #     "card_base_atk":130,
        #     "card_base_def":111},
        # 9 :{
        #     "card_name": "Charizard Y",
        #     "card_stage":4,
        #     "card_evo":-1, # no evolution
        #     'card_type_a':2, # fire
        #     "card_type_b":10, # flying
        #     "card_base_hp":78,
        #     "card_base_atk":104,
        #     "card_base_def":78},
        # 10 :{
        #     "card_name":"Squirtle",
        #     "card_stage":1,
        #     "card_evo":11,
        #     'card_type_a':3, # water
        #     "card_type_b":-1, # no type
        #     "card_base_hp":44,
        #     "card_base_atk":48,
        #     "card_base_def":65
        #     },
        # 11 :{
        #     "card_name":"Wartortle",
        #     "card_stage":2,
        #     "card_evo":12,
        #     'card_type_a':3, # water
        #     "card_type_b":-1, # no type
        #     "card_base_hp":59,
        #     "card_base_atk":63,
        #     "card_base_def":80
        #     },
        # 12 :{
        #     "card_name":"Blastoise",
        #     "card_stage":3,
        #     "card_evo":13,
        #     'card_type_a':3, # water
        #     "card_type_b":-1, # no type
        #     "card_base_hp":79,
        #     "card_base_atk":83,
        #     "card_base_def":100
        #     },
        # 13 :{
        #     "card_name":"Blastoise",
        #     "card_stage":4,
        #     "card_evo":-1, # no evolution
        #     'card_type_a':3, # water
        #     "card_type_b":-1, # no type
        #     "card_base_hp":79,
        #     "card_base_atk":103,
        #     "card_base_def":120},
        # 14 :{
        #     "card_name": "Cartepie",
        #     "card_stage":1,
        #     "card_evo":15,
        #     'card_type_a':11, # bug
        #     "card_type_b":-1, # no type
        #     "card_base_hp":45,
        #     "card_base_atk":30,
        #     "card_base_def":35
        #     },
        # 15 :{
        #     "card_name":"Metapod",
        #     "card_stage":2,
        #     "card_evo":16,
        #     'card_type_a':11, # bug
        #     "card_type_b":-1, # no type
        #     "card_base_hp":50,
        #     "card_base_atk":20,
        #     "card_base_def":55},
        # 16 :{
        #     "card_name":"Butterfree",
        #     "card_stage":3,
        #     "card_evo":-1, # no evolution
        #     'card_type_a':11, # bug
        #     "card_type_b":5, # psychic
        #     "card_base_hp":60,
        #     "card_base_atk":45,
        #     "card_base_def":50},
        
#}
