"""Robot rules, 24 authored mazes, and their validation solver."""

from collections import deque
from dataclasses import dataclass

DIRECTIONS=((1,0),(0,1),(-1,0),(0,-1))


@dataclass(frozen=True)
class RobotLevel:
    name:str;size:tuple[int,int];start:tuple[int,int,int];goal:tuple[int,int];walls:frozenset[tuple[int,int]]


def level(name,start,goal,walls=(),size=(10,8)):return RobotLevel(name,size,start,goal,frozenset(walls))
def vertical_wall(x,y1,y2):return {(x,y) for y in range(y1,y2)}


LEVELS=(
    level("One Step at a Time",(1,4,0),(3,4)),level("Longer Sequence",(1,4,0),(5,4)),level("Sequence Checkpoint",(1,4,0),(7,4)),
    level("Find the Bonk",(1,4,0),(4,4)),level("Too Far",(1,3,0),(6,3)),level("Debugging Checkpoint",(1,5,0),(7,5)),
    level("Which Way Is Byte Facing?",(1,6,0),(5,2)),level("Two Corners",(1,6,0),(7,1)),
    level("Orientation Checkpoint",(1,6,0),(8,1),vertical_wall(4,3,7)|vertical_wall(7,1,5)),
    level("Compress Three Moves",(1,4,0),(4,4)),level("Choose the Count",(1,4,0),(7,4)),level("Loop Checkpoint",(1,4,0),(9,4),size=(11,8)),
    level("True or False",(1,4,0),(3,4)),level("Safe Collection",(1,4,0),(6,4)),level("Boolean Checkpoint",(1,4,0),(8,4)),
    level("Ask path_clear",(1,6,0),(3,1),vertical_wall(4,2,7)),
    level("Reactive Route",(1,6,0),(4,1),vertical_wall(5,2,7)),
    level("Sensor Checkpoint",(1,6,0),(5,1),vertical_wall(6,2,7)),
    level("Move Until",(1,4,0),(5,4)),level("Unknown Distance",(1,4,0),(8,4)),level("While Checkpoint",(1,4,0),(10,4),size=(12,8)),
    level("Name a Route",(1,6,0),(7,1),vertical_wall(3,4,7)|vertical_wall(6,1,5)),
    level("Reuse a Route",(1,6,0),(8,1),vertical_wall(4,3,7)|vertical_wall(7,1,5)),
    level("Algorithm Capstone",(1,6,0),(9,1),vertical_wall(3,4,7)|vertical_wall(6,2,6)|vertical_wall(8,1,4),size=(11,8)),
)


class RobotEngine:
    def __init__(self,level:int=1)->None:self.set_level(level)
    def set_level(self,level:int)->None:self.level_number=level;self.level=LEVELS[level-1];self.reset()
    def reset(self)->None:self.x,self.y,self.direction=self.level.start;self.collected=False;self.bonked=False
    def path_clear(self)->bool:
        dx,dy=DIRECTIONS[self.direction];target=(self.x+dx,self.y+dy);cols,rows=self.level.size
        return 0<=target[0]<cols and 0<=target[1]<rows and target not in self.level.walls
    def at_crystal(self)->bool:return(self.x,self.y)==self.level.goal
    def execute(self,action:str)->bool:
        self.bonked=False
        if action=="move":
            if not self.path_clear():self.bonked=True;return False
            dx,dy=DIRECTIONS[self.direction];self.x+=dx;self.y+=dy
        elif action=="left":self.direction=(self.direction-1)%4
        elif action=="right":self.direction=(self.direction+1)%4
        elif action=="collect":
            if not self.at_crystal():return False
            self.collected=True
        return True


def shortest_solution(level:RobotLevel,start=None)->list[str]|None:
    start=start or level.start;queue=deque([(start,[])]);seen={start}
    while queue:
        (x,y,direction),path=queue.popleft()
        if(x,y)==level.goal:return path+["collect"]
        for action in("move","left","right"):
            nx,ny,nd=x,y,direction
            if action=="left":nd=(direction-1)%4
            elif action=="right":nd=(direction+1)%4
            else:
                dx,dy=DIRECTIONS[direction];candidate=(x+dx,y+dy)
                if not(0<=candidate[0]<level.size[0] and 0<=candidate[1]<level.size[1])or candidate in level.walls:continue
                nx,ny=candidate
            state=(nx,ny,nd)
            if state not in seen:seen.add(state);queue.append((state,path+[action]))
    return None


def required_technique(level:int,program:list[tuple[str,int]])->bool:
    kinds={kind for kind,arg in program}
    if level<=9:return True
    if level<=12:return"repeat" in kinds
    if level<=15:return"conditional" in kinds
    if level<=18:return"sensor" in kinds
    if level<=21:return"while" in kinds
    return"function" in kinds


def expand_step(engine:RobotEngine,kind:str,arg:int)->list[str]:
    if kind in{"move","left","right","collect"}:return[kind]
    if kind=="repeat":return["move"]*arg
    if kind=="conditional":return["collect"]if engine.at_crystal()else[]
    if kind=="sensor":return["move"]if engine.path_clear()else["left"]
    if kind=="while":
        actions=[];snapshot=(engine.x,engine.y,engine.direction,engine.collected,engine.bonked)
        for _ in range(30):
            if engine.at_crystal()or not engine.path_clear():break
            actions.append("move");engine.execute("move")
        engine.x,engine.y,engine.direction,engine.collected,engine.bonked=snapshot;return actions
    if kind=="function":return shortest_solution(engine.level,(engine.x,engine.y,engine.direction))or[]
    return[]
