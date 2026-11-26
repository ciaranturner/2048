import pygame, random, math
from typing import Callable
from abc import ABC, abstractmethod

PALETTES = [
    ["#EEE4DA", "#EDE0C8", "#F2B179", "#F59563", "#F67C5F", "#F65E3B",
    "#EDCF72", "#EDCC61", "#EDC850", "#EDC53F", "#EDC22E", "#F8DBBD"],
    ["#BCC1D9", "#74BD8C", "#4A9FD0", "#F2C27A", "#F4A68A", "#F57067",
    "#AFDCE3", "#9FDAE3", "#8FD8E3", "#7FD6E3", "#6FD4E3", "#6DADDA"]
]

SCREEN_MAG = 1
SCREEN_WIDTH = SCREEN_MAG * 400
SCREEN_HEIGHT = int(1.2 * SCREEN_WIDTH)
FONT = "Impact"
FPS = 60

BLOCK_DIM = SCREEN_WIDTH/5.15
TILE_SPACING = SCREEN_WIDTH/5
TOP_PADDING = SCREEN_HEIGHT/10
LEFT_PADDING = SCREEN_WIDTH/10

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
            self.text_surface = pygame.font.Font.render(self.text_font, self.text, 1, color)
            self.color = color
        screen.blit(self.text_surface, self.rect)

    def set_text(self, new_text: str) -> None:
        self.text = new_text
        self.text_surface = pygame.font.Font.render(self.text_font, self.text, 1, self.color)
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
        pygame.draw.rect(screen, PALETTES[pal_num][11], self.inner_rect)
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
        self.rect = pygame.Rect(0, 0,  BLOCK_DIM, BLOCK_DIM)
        self.rect.topleft = self.grid_to_coord(starting_row, starting_col)
        self.text = Text(f"{self.val}", self.rect.centerx, self.rect.centery, 30)

        self.rect_color = rect_color

    def render(self, screen: pygame.Surface) -> None:
        pygame.draw.rect(screen, self.rect_color, self.rect)
        if self.val == 2:
            text_color = "black"
        else:
            text_color = "white"
        self.text.render(screen, text_color)

    def move(self, new_r: int, new_c: int) -> None:
        new_coords = self.grid_to_coord(new_r, new_c)
        self.text.move_to( (new_coords[0]+ BLOCK_DIM/2, new_coords[1] + BLOCK_DIM/2))
        self.rect.topleft = new_coords 
        
    def grid_to_coord(self, r: int, c: int) -> tuple[float, float]:
        return (TILE_SPACING * c + (LEFT_PADDING), TILE_SPACING * r + (TOP_PADDING))


class Board:
    def __init__(self, pal_num: int) -> None:
        self.won = False
        self.pal_num = pal_num
        self.blocks = [ [None] * 4 for _ in range(4) ]
        self.score = 0

        self.lines = {
            "Left": [ [ (i, j) for j in (0,1,2,3)] for i in range(4) ],
            "Right": [ [ (i, j) for j in (3,2,1,0)] for i in range(4) ],
            "Up": [ [ (j, i) for j in (0,1,2,3)] for i in range(4) ], 
            "Down": [ [ (j, i) for j in (3,2,1,0)] for i in range(4) ]
        }

        self.initial_blocks()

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

    def is_grid_full(self) -> bool:
        for i in range(4):
            for j in range(4):
                if self.blocks[i][j] == None:
                    return False
        return True

    def is_game_over(self) -> bool:
        if not self.is_grid_full(): return False
        lines_to_try = (self.lines["Left"], self.lines["Up"])
        for lines in lines_to_try:
            for line in lines:
                prev = None
                for spot in range(4):
                    coord = line[spot]
                    val = self.blocks[coord[0]][coord[1]].val
                    if prev == val:
                        return False
                    prev = val
        return True
                    
    def move(self, dir: str) -> None:
        moved = self.handle_moving(dir)
        merged = self.merge(dir)
        if moved or merged: 
            self.handle_moving(dir)
            if self.won == False:
                self.add_new_block()
        
    def merge(self, dir: str) -> bool:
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
                    self.blocks[prev_coord[0]][prev_coord[1]] = Block(new_val, prev_coord[0], prev_coord[1], self.calc_color(new_val))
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
                val.move(new_coord[0], new_coord[1])
                movement = True

        return movement

    def render(self, screen: pygame.Surface) -> None:
        for row in self.blocks:
            for block in row:
                if block: block.render(screen)


class SceneManager:
    def __init__(self) -> None:
        self.curr_scene = None
        self.pal_num = 0

    def set_scene(self, new_scene: Scene) -> None:
        self.curr_scene = new_scene

    def incr_pal_num(self) -> None:
        self.pal_num = (self.pal_num + 1) % len(PALETTES)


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
        self.buttons = [Button(lambda : scene_manager.set_scene(GameScene(scene_manager)), "Start", SCREEN_WIDTH/2, SCREEN_HEIGHT * 0.6, 5, 25),
                        Button(lambda: scene_manager.incr_pal_num(), "Change palette", SCREEN_WIDTH/2, ((SCREEN_HEIGHT/2 + (SCREEN_WIDTH * 0.35)) + SCREEN_HEIGHT) /2, 5, 25) ]
        self.title = Text("2048", SCREEN_WIDTH/2, SCREEN_HEIGHT * 0.4,  50)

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
        screen.fill(PALETTES[self.scene_manager.pal_num][1])

        for pair in ( (0,0), (SCREEN_WIDTH,0), (0, SCREEN_HEIGHT), (SCREEN_WIDTH, SCREEN_HEIGHT) ):
            pygame.draw.circle(screen, PALETTES[self.scene_manager.pal_num][2], pair, SCREEN_WIDTH/8)

        pygame.draw.circle(screen, PALETTES[self.scene_manager.pal_num][2], (SCREEN_WIDTH/2, SCREEN_HEIGHT/2), SCREEN_WIDTH * 0.35)
        self.title.render(screen, "white")

        for button in self.buttons:
            button.render(screen, self.scene_manager.pal_num)

    def update(self) -> None:
        pass

class GameScene(Scene):
    def __init__(self, scene_manager: SceneManager) -> None:
        super().__init__(scene_manager)
        self.score_text= Text("Score: 0", SCREEN_WIDTH/5, SCREEN_HEIGHT * 0.075, 25, False)
        self.title = Text("2048", SCREEN_WIDTH/2, SCREEN_HEIGHT * 0.885, 80)
        self.board = Board(self.scene_manager.pal_num)
        self.pending_move = None

    def handle_input(self, filtered_events: list[pygame.Event]) -> None:
        for event in filtered_events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    self.pending_move = "Left"
                if event.key == pygame.K_RIGHT:
                    self.pending_move = "Right"
                if event.key == pygame.K_DOWN:
                    self.pending_move = "Down"
                if event.key == pygame.K_UP:
                    self.pending_move = "Up"

    def update(self) -> None:
        if self.pending_move:
            self.board.move(self.pending_move)
            self.score_text.set_text(f"Score: {self.board.score}")
            self.pending_move = None
        if self.board.won:
            self.scene_manager.set_scene(GameOverScene(self.scene_manager, "won"))
        elif self.board.is_game_over():
            self.scene_manager.set_scene(GameOverScene(self.scene_manager, "lost"))

    def render(self, screen: pygame.Surface) -> None:
        screen.fill(PALETTES[self.scene_manager.pal_num][7])

        for i in range(4):
            for j in range(4):
                pygame.draw.rect(screen, "white", 
                                 (TILE_SPACING * i + (LEFT_PADDING), TILE_SPACING * j + (TOP_PADDING), BLOCK_DIM, BLOCK_DIM))

        self.score_text.render(screen, PALETTES[self.scene_manager.pal_num][4])
        self.title.render(screen, "white")
        self.board.render(screen)


class GameOverScene(Scene):
    def __init__(self, scene_manager, status) -> None:
        super().__init__(scene_manager)
        text = None
        if status == "won":
            text = "You Won!"
        else:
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