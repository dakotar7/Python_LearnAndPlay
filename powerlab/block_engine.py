"""Testable goals and generated code for all 24 Block Builder missions."""

BLOCK_KEYS=("air","grass","dirt","stone","water","lava","wood","leaves","diamond")


def row(y,start,stop,block):return {(x,y):block for x in range(start,stop)}
def column(x,start,stop,block):return {(x,y):block for y in range(start,stop)}
def rectangle(x1,x2,y1,y2,block):return {(x,y):block for y in range(y1,y2) for x in range(x1,x2)}


def level_target(level:int)->dict[tuple[int,int],str]:
    targets={
        1:{(3,4):"grass"},
        2:{(2,3):"stone",(7,5):"diamond",(11,2):"water"},
        3:{(3,2):"diamond",(5,4):"diamond",(8,2):"diamond",(10,6):"diamond",(13,3):"diamond"},
        4:{(6,5):"stone"},
        5:{(5,5):"wood",(6,5):"diamond",(7,5):"leaves"},
        6:{(4,6):"stone",(5,5):"stone",(6,4):"diamond",(7,5):"stone",(8,6):"stone"},
        7:{(5,4):"diamond"},
        8:{(9,6):"diamond"},
        9:{(4,3):"wood",(11,7):"wood"},
        10:row(6,4,8,"wood"),
        11:column(8,3,9,"stone"),
        12:row(7,2,14,"wood"),
        13:row(5,0,5,"grass"),
        14:row(6,4,11,"water"),
        15:row(4,7,15,"stone"),
        16:rectangle(6,10,5,7,"stone"),
        17:rectangle(7,10,2,9,"wood"),
        18:rectangle(3,13,4,9,"stone"),
        19:{(x,5):("grass" if x%2==0 else "water") for x in range(3,13)},
        20:{(x,y):("wood" if y%2==0 else "leaves") for y in range(3,9) for x in range(6,10)},
        21:{(x,y):("grass" if (x+y)%2==0 else "water") for y in range(3,9) for x in range(4,12)},
    }
    if level==22:targets[level]={**row(8,4,12,"stone"),**column(4,5,8,"stone")}
    if level==23:targets[level]={**rectangle(3,6,4,9,"wood"),**rectangle(10,13,4,9,"wood")}
    if level==24:
        target={**row(9,4,13,"stone"),**column(8,4,9,"wood")};target[(8,3)]="diamond";target.update({(7,4):"leaves",(9,4):"leaves"});targets[level]=target
    return targets.get(level,{})


def lesson_code(level:int)->str:
    code={
        1:'place_block("grass", x=3, y=4)',
        2:'# Read each glowing (x, y)\nplace_block("stone", 2, 3)\nplace_block("diamond", 7, 5)\nplace_block("water", 11, 2)',
        3:'# Coordinate constellation\nplace_block("diamond", 3, 2)\n# ...continue for each target',
        4:'place_block("stone", 6, 5)',
        5:'place_block(block="wood", x=5, y=5)\nplace_block(block="diamond", x=6, y=5)\nplace_block(block="leaves", x=7, y=5)',
        6:'# Function calls run top to bottom\nplace_block("stone", 4, 6)\nplace_block("stone", 5, 5)\nplace_block("diamond", 6, 4)',
        7:'x = 5\nplace_block("diamond", x, 4)',
        8:'x = 9\ny = 6\nplace_block("diamond", x, y)',
        9:'x = 4\ny = 3\nplace_block("wood", x, y)\nx = 11\ny = 7\nplace_block("wood", x, y)',
        10:'for x in [4, 5, 6, 7]:\n    place_block("wood", x, 6)',
        11:'for y in [3, 4, 5, 6, 7, 8]:\n    place_block("stone", 8, y)',
        12:'for x in [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]:\n    place_block("wood", x, 7)',
        13:'for x in range(5):\n    place_block("grass", x, 5)',
        14:'for x in range(4, 11):\n    place_block("water", x, 6)',
        15:'for x in range(7, 15):\n    place_block("stone", x, 4)\n# final x is 14, not 15',
        16:'for y in range(5, 7):\n    for x in range(6, 10):\n        place_block("stone", x, y)',
        17:'for y in range(2, 9):\n    for x in range(7, 10):\n        place_block("wood", x, y)',
        18:'for y in range(4, 9):\n    for x in range(3, 13):\n        place_block("stone", x, y)',
        19:'for x in range(3, 13):\n    if x % 2 == 0:\n        place_block("grass", x, 5)\n    else:\n        place_block("water", x, 5)',
        20:'for y in range(3, 9):\n    block = "wood" if y % 2 == 0 else "leaves"\n    for x in range(6, 10):\n        place_block(block, x, y)',
        21:'for y in range(3, 9):\n    for x in range(4, 12):\n        if (x + y) % 2 == 0:\n            place_block("grass", x, y)\n        else:\n            place_block("water", x, y)',
        22:'def build_wall():\n    for x in range(4, 12):\n        place_block("stone", x, 8)\n\nbuild_wall()',
        23:'def build_tower(x):\n    for y in range(4, 9):\n        for column_x in range(x, x + 3):\n            place_block("wood", column_x, y)\n\nbuild_tower(3)\nbuild_tower(10)',
        24:'def build_beacon():\n    build_base()\n    build_column()\n    place_block("diamond", 8, 3)\n\nbuild_beacon()',
    }
    return code[level]


class BlockEngine:
    cols,rows=16,12
    def __init__(self)->None:self.grid=[];self.level=None;self.technique_used=False;self.clear()
    def clear(self)->None:self.grid=[["air" for _ in range(self.cols)] for _ in range(self.rows)];self.technique_used=False
    def set_level(self,level:int|None)->None:self.level=level;self.clear()
    def place(self,block:str,x:int,y:int)->None:
        if block not in BLOCK_KEYS:raise ValueError(f"Unknown block: {block}")
        if not(0<=x<self.cols and 0<=y<self.rows):raise ValueError("Coordinates are outside the world")
        self.grid[y][x]=block
    def run_lesson_pattern(self)->str:
        if self.level is None:raise ValueError("Patterns belong to academy missions")
        for (x,y),block in level_target(self.level).items():self.place(block,x,y)
        self.technique_used=True;return lesson_code(self.level)
    def goal_complete(self)->bool:
        if self.level is None:return False
        matches=all(self.grid[y][x]==block for (x,y),block in level_target(self.level).items())
        return matches and (self.level<=6 or self.technique_used)
