import pygame, random, math
from enum import Enum
from typing import Callable
from abc import ABC, abstractmethod

PALETTES = [
    ["#EEE4DA", "#EDE0C8", "#F2B179", "#F59563", "#F67C5F", "#F65E3B",
    "#EDCF72", "#EDCC61", "#EDC850", "#EDC53F", "#EDC22E", "#F8DBBD"],
    ["#BCC1D9", "#74BD8C", "#4A9FD0", "#F2C27A", "#F4A68A", "#F57067",
    "#AFDCE3", "#9FDAE3", "#8FD8E3", "#7FD6E3", "#6FD4E3", "#6DADDA"]
]

SCREEN_MAG = 1
SCREEN_WIDTH = SCREEN_MAG * 600
SCREEN_HEIGHT = int(1.2 * SCREEN_WIDTH)
FONT = "Impact"
FPS = 60
SLIDE_SPEED = 30

BLOCK_DIM = round(SCREEN_WIDTH * 0.193)
print(BLOCK_DIM)
TILE_SPACING = SCREEN_WIDTH/5
TOP_PADDING = SCREEN_HEIGHT/10
LEFT_PADDING = SCREEN_WIDTH/10
ROUNDEDNESS = 13

class GameOverStatus(Enum):
    WON = 1
    LOST = 2

class Direction(Enum):
    LEFT = 1
    RIGHT = 2
    UP = 3
    DOWN = 4

class Text:
    def __init__(self, text: str, center_x: float, center_y: float, size: int, to_center: bool = True) -> None:
        self.to_center = to_center
        self.text = text 
        self.text_font = pygame.font.SysFont(FONT, size)
        self.color = "Black"
        self.text_surface = pygame.font.Font.render(self.text_font, self.text, True, self.color)
        self.rect = self.text_surface.get_rect(center = (center_x, center_y))

    def render(self, screen: pygame.Surface, color: str) -> None: 
        if color != self.color:
            self.text_surface = pygame.font.Font.render(self.text_font, self.text, True, color)
            self.color = color
        screen.blit(self.text_surface, self.rect)

    def set_text(self, new_text: str) -> None:
        self.text = new_text
        self.text_surface = pygame.font.Font.render(self.text_font, self.text, True, self.color)
        if self.to_center:
            self.rect = self.text_surface.get_rect(center = (self.rect.centerx, self.rect.centery))

    def move_to(self, new_pos: tuple[float, float]) -> None:
        self.rect.center = new_pos

class Button:
    def __init__(self, callback: Callable[[], None], text: str, center_x: float, center_y: float, padding: int, size:int) -> None:
        self.callback = callback
        self.padding = padding
        self.text = Text(text, center_x, center_y, size, True)
        self.inner_rect = self.text.rect.inflate(self.padding * 2, self.padding * 2)
        self.outer_rect = self.text.rect.inflate(self.padding * 4, self.padding * 4)

    def render(self, screen: pygame.Surface, pal_num: int) -> None:
        pygame.draw.rect(screen, "white", self.outer_rect)
        pygame.draw.rect(screen, PALETTES[pal_num][5], self.inner_rect)
        self.text.render(screen, "white")

    def when_pressed(self) -> None:
        self.callback()

    def is_clicked(self, pos: tuple[int, int]) -> bool:
        if self.outer_rect.collidepoint(pos):
            return True 
        return False

class Block:
    def __init__(self, val: int, starting_row: int, starting_col: int, rect_color: str) -> None:
        self.val = val
        self.rect = pygame.Rect(0, 0,  BLOCK_DIM, BLOCK_DIM, border_radius = ROUNDEDNESS)
        self.true_coords = self.grid_to_coord(starting_row, starting_col)
        self.rect.center = self.true_coords

        self.text = Text(f"{self.val}", self.rect.centerx, self.rect.centery, 30)
        self.rect_color = rect_color

        self.moving = False

    def update(self) -> bool:
        if self.rect.center != self.true_coords:
            self.slide()
            return True
        else:
            return False
 
    def render(self, screen: pygame.Surface) -> None:
        pygame.draw.rect(screen, self.rect_color, self.rect, border_radius = ROUNDEDNESS)
        if self.val == 2:
            text_color = "black"
        else:
            text_color = "white"
        self.text.render(screen, text_color)

    def slide(self) -> None:
        left_right = self.rect.centerx - self.true_coords[0]
        if left_right > 0:
            self.rect.centerx -= SLIDE_SPEED
        elif left_right < 0:
            self.rect.centerx += SLIDE_SPEED
        up_down = self.rect.centery - self.true_coords[1]
        if up_down > 0:
            self.rect.centery -= SLIDE_SPEED
        elif up_down < 0:
            self.rect.centery += SLIDE_SPEED
        self.text.move_to( (self.rect.centerx, self.rect.centery))

    def update_true(self, new_r, new_c) -> None:
        self.true_coords = self.grid_to_coord(new_r, new_c)

    def snap_to(self) -> None:
        self.text.move_to( (self.true_coords[0], self.true_coords[1]))
        self.rect.center = self.true_coords
        
    def grid_to_coord(self, r: int, c: int) -> tuple[float, float]:
        return (TILE_SPACING * c + (LEFT_PADDING) + BLOCK_DIM/2, TILE_SPACING * r + (TOP_PADDING) + BLOCK_DIM/2)

class Board:
    def __init__(self, pal_num: int) -> None:
        self.won = False
        self.pal_num = pal_num
        self.blocks = [ [None] * 4 for _ in range(4) ]
        self.score = 0

        self.lines = {
            Direction.LEFT: [ [ (i, j) for j in (0,1,2,3)] for i in range(4) ],
            Direction.RIGHT: [ [ (i, j) for j in (3,2,1,0)] for i in range(4) ],
            Direction.UP: [ [ (j, i) for j in (0,1,2,3)] for i in range(4) ], 
            Direction.DOWN: [ [ (j, i) for j in (3,2,1,0)] for i in range(4) ]
        }

        self.initial_blocks()

        self.moving = False

    def calc_color(self, val: int) -> str:
        index = int(math.log(val, 2))
        return PALETTES[self.pal_num][index - 1]

    def add_new_block(self) -> None:
        if self.is_grid_full(): return
        val = 4 if random.randint(1,10) == 1 else 2
        while True:
            r, c = random.randint(0,3), random.randint(0,3)
            if self.blocks[r][c] != None: continue
            self.blocks[r][c] = Block(val, r, c, self.calc_color(val))
            break
 
    def initial_blocks(self) -> None:
        for _ in range(2):
            self.add_new_block()

    def update_moving(self) -> None:
        moving = False
        for row in self.blocks:
            for block in row:
                if block:
                    if block.update():
                        moving = True
        self.moving = True if moving else False

    def is_grid_full(self) -> bool:
        for i in range(4):
            for j in range(4):
                if self.blocks[i][j] == None:
                    return False
        return True

    def is_game_over(self) -> bool:
        if not self.is_grid_full(): return False
        directions_to_try = (self.lines[Direction.LEFT], self.lines[Direction.UP])
        for lines in directions_to_try:
            for line in lines:
                prev = None
                for spot in range(4):
                    coord = line[spot]
                    val = self.blocks[coord[0]][coord[1]].val
                    if prev == val:
                        return False
                    prev = val
        return True
 
    def move(self, dir: Direction) -> None:
        if self.moving:
            for row in self.blocks:
                for block in row:
                    if block:
                        block.snap_to()
            self.add_new_block()
            self.moving = False

        moved = self.handle_moving(dir)
        merged = self.merge(dir)
        if moved or merged: 
            self.handle_moving(dir)
        
    def merge(self, dir: Direction) -> bool:
        merged = False
        lines = self.lines[dir]
        for line in lines:
            prev = None
            prev_coord = None
            for spot in range(4):
                coord = line[spot]
                block = self.blocks[coord[0]][coord[1]]
                if not block: continue
                val = block.val
                if val == prev:
                    new_val = val * 2
                    self.score += new_val
                    new_block =  Block(new_val, coord[0], coord[1], self.calc_color(new_val))
                    self.blocks[prev_coord[0]][prev_coord[1]] = new_block
                    new_block.update_true(prev_coord[0], prev_coord[1])
                    self.blocks[coord[0]][coord[1]] = None
                    if new_val == 2048:
                        self.won = True
                    merged = True
                    prev = None
                    prev_coord = None
                    continue
                prev = val
                prev_coord = coord

        return merged 

    def handle_moving(self, dir: str) -> bool:
        movement = False
        lines = self.lines[dir]
        for line in lines:
            curr = 0
            for spot in range(4):
                old_coord = line[spot]
                val = self.blocks[old_coord[0]][old_coord[1]]
                if not val: continue

                new_coord = line[curr]
                curr += 1
                if old_coord == new_coord: continue

                self.blocks[old_coord[0]][old_coord[1]] = None
                self.blocks[new_coord[0]][new_coord[1]] = val
                val.update_true(new_coord[0], new_coord[1])
                movement = True

        return movement

    def handle_curr_move(self) -> None:
        old_moving = self.moving
        self.update_moving()
        if old_moving and not self.moving:
            self.add_new_block()

    def render(self, screen: pygame.Surface) -> None:
        for row in self.blocks:
            for block in row:
                if block: block.render(screen)
        

class SceneManager:
    def __init__(self) -> None:
        self.curr_scene = None
        self.pal_num = 0
        self.high_score = 0

    def set_scene(self, new_scene: Scene) -> None:
        self.curr_scene = new_scene

    def incr_pal_num(self) -> None:
        self.pal_num = (self.pal_num + 1) % len(PALETTES)

    def update_high_score(self, new_score) -> None:
        if new_score > self.high_score:
            self.high_score = new_score

class Scene(ABC):
    def __init__(self, scene_manager: SceneManager) -> None:
        self.scene_manager = scene_manager

    @abstractmethod
    def handle_input(self, filtered_events: list[pygame.Event]) -> None:
        pass

    @abstractmethod
    def update(self) -> None:
        pass

    @abstractmethod
    def render(self, screen: pygame.Surface) -> None:
        pass

class HomeScene(Scene):
    def __init__(self, scene_manager: SceneManager) -> None:
        super().__init__(scene_manager)
        self.buttons = [Button(lambda : scene_manager.set_scene(GameScene(scene_manager)), "Start", SCREEN_WIDTH/2, SCREEN_HEIGHT * 0.6, 5, 35),
                        Button(lambda: scene_manager.incr_pal_num(), "Change palette", SCREEN_WIDTH/2, ((SCREEN_HEIGHT/2 + (SCREEN_WIDTH * 0.35)) + SCREEN_HEIGHT) /2, 5, 35) ]
        self.title = Text("2048", SCREEN_WIDTH/2, SCREEN_HEIGHT * 0.4,  100)

    def handle_input(self, filtered_events: list[pygame.Event]) -> None:
        click_pos = None
        for event in filtered_events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                click_pos = event.pos
                break

        if click_pos != None:
            for button in self.buttons:
                if button.is_clicked(click_pos):
                    button.when_pressed()

    def render(self, screen: pygame.Surface) -> None:
        screen.fill(PALETTES[self.scene_manager.pal_num][7])

        self.title.render(screen, "white")

        for button in self.buttons:
            button.render(screen, self.scene_manager.pal_num)

    def update(self) -> None:
        pass

class GameScene(Scene):
    def __init__(self, scene_manager: SceneManager) -> None:
        super().__init__(scene_manager)
        self.score_text= Text("Score: 0", SCREEN_WIDTH/2, SCREEN_HEIGHT * 0.075, 30, True)
        self.title = Text("2048", SCREEN_WIDTH/2, SCREEN_HEIGHT * 0.885, 80)
        self.board = Board(self.scene_manager.pal_num)
        self.pending_move = None

    def handle_input(self, filtered_events: list[pygame.Event]) -> None:
        for event in filtered_events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    self.pending_move = Direction.LEFT
                if event.key == pygame.K_RIGHT:
                    self.pending_move = Direction.RIGHT
                if event.key == pygame.K_DOWN:
                    self.pending_move = Direction.DOWN
                if event.key == pygame.K_UP:
                    self.pending_move = Direction.UP

    def update(self) -> None:
        self.board.handle_curr_move()
        if self.pending_move:
            self.board.move(self.pending_move)
            self.score_text.set_text(f"Score: {self.board.score}")
            self.pending_move = None
        if self.board.won:
            self.scene_manager.set_scene(GameOverScene(self.scene_manager, GameOverStatus.WON))
        elif self.board.is_game_over():
            self.scene_manager.update_high_score(self.board.score)
            self.scene_manager.set_scene(GameOverScene(self.scene_manager, GameOverStatus.LOST))

    def render(self, screen: pygame.Surface) -> None:
        screen.fill(PALETTES[self.scene_manager.pal_num][7])

        for i in range(4):
            for j in range(4):
                pygame.draw.rect(screen, "white", 
                                 (TILE_SPACING * i + (LEFT_PADDING), TILE_SPACING * j + (TOP_PADDING), BLOCK_DIM, BLOCK_DIM), border_radius=ROUNDEDNESS)

        self.score_text.render(screen, PALETTES[self.scene_manager.pal_num][4])
        self.title.render(screen, "white")
        self.board.render(screen)


class GameOverScene(Scene):
    def __init__(self, scene_manager, status) -> None:
        super().__init__(scene_manager)
        text = None
        if status == GameOverStatus.WON:
            text = "You Won!"
        elif status == GameOverStatus.LOST:
            text = "You Lost!"
        self.rect = pygame.Rect(LEFT_PADDING * 2, TOP_PADDING * 2, SCREEN_WIDTH - (LEFT_PADDING * 4), SCREEN_HEIGHT/2)
        self.text = Text(text, SCREEN_WIDTH/2, SCREEN_HEIGHT * 0.4,  50)
        self.button = Button(lambda : scene_manager.set_scene(GameScene(scene_manager)), "Play Again", SCREEN_WIDTH/2, SCREEN_HEIGHT * 0.6, 5, 25)

    def handle_input(self, filtered_events: list[pygame.Event]) -> None:
        click_pos = None
        for event in filtered_events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                click_pos = event.pos
                break
        
        if click_pos != None and self.button.is_clicked(click_pos):
            self.button.when_pressed()

    def update(self) -> None:
        pass

    def render(self, screen: pygame.Surface) -> None:
        curr_pal_num = self.scene_manager.pal_num
        pygame.draw.rect(screen, PALETTES[curr_pal_num][2], self.rect)
        self.text.render(screen, "white")
        self.button.render(screen, curr_pal_num)
        print(self.scene_manager.high_score)

class Game:
    def __init__(self, clock: pygame.time.Clock, scene_manager: SceneManager, screen: pygame.Surface) -> None:
        self.clock = clock
        self.scene_manager = scene_manager
        self.screen = screen

    def game_loop(self) -> None:
        running = True
        while running:
            filtered_events = []
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                else:
                    filtered_events.append(event)

            curr_scene = self.scene_manager.curr_scene
            
            curr_scene.handle_input(filtered_events)
            curr_scene.update()
            curr_scene.render(self.screen)

            pygame.display.flip()
            self.clock.tick(FPS)

if __name__ == "__main__":
    pygame.init()

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    scene_manager = SceneManager()
    home_scene = HomeScene(scene_manager)
    scene_manager.curr_scene = home_scene

    clock = pygame.time.Clock()
    Game(clock, scene_manager, screen).game_loop()