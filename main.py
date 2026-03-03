import random
import sys
import pygame

WIDTH = 640
HEIGHT = 480
CELL = 20
FPS = 20

BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)


def rand_pos():
    x = random.randint(0, (WIDTH // CELL) - 1) * CELL
    y = random.randint(0, (HEIGHT // CELL) - 1) * CELL
    return x, y


class GameObject:

    def __init__(self, pos=None, color=BLACK):
        if pos is None:
            # центр (и чтобы было кратно клетке)
            cx = (WIDTH // 2) // CELL * CELL
            cy = (HEIGHT // 2) // CELL * CELL
            pos = (cx, cy)
        self.pos = pos
        self.color = color

    def draw(self, screen):
        pass


class Apple(GameObject):

    def __init__(self):
        GameObject.__init__(self, rand_pos(), RED)

    def respawn(self, busy=None):
        if busy is None:
            busy = set()

        # просто много раз пробуем
        for _ in range(300):
            p = rand_pos()
            if p not in busy:
                self.pos = p
                return

        self.pos = rand_pos()

    def draw(self, screen):
        r = pygame.Rect(self.pos[0], self.pos[1], CELL, CELL)
        pygame.draw.rect(screen, self.color, r)


class Snake(GameObject):

    def __init__(self):
        GameObject.__init__(self, None, GREEN)
        self.length = 1
        self.positions = [self.pos]
        self.dir = (1, 0)       # вправо
        self.want_dir = None    # сюда кладём желаемое направление
        self.last_tail = None

    def head(self):
        return self.positions[0]

    def reset(self):
        cx = (WIDTH // 2) // CELL * CELL
        cy = (HEIGHT // 2) // CELL * CELL
        self.length = 1
        self.positions = [(cx, cy)]
        self.dir = (1, 0)
        self.want_dir = None
        self.last_tail = None

    def move(self):
        if self.want_dir is not None:
            self.dir = self.want_dir
            self.want_dir = None

        hx, hy = self.head()
        dx, dy = self.dir

        nx = hx + dx * CELL
        ny = hy + dy * CELL

        # wrap-around
        if nx < 0:
            nx = WIDTH - CELL
        elif nx >= WIDTH:
            nx = 0

        if ny < 0:
            ny = HEIGHT - CELL
        elif ny >= HEIGHT:
            ny = 0

        self.positions.insert(0, (nx, ny))

        self.last_tail = None
        if len(self.positions) > self.length:
            self.last_tail = self.positions.pop()

    def draw(self, screen):
        # затираем хвост (как в условии)
        if self.last_tail is not None:
            rr = pygame.Rect(self.last_tail[0], self.last_tail[1], CELL, CELL)
            pygame.draw.rect(screen, BLACK, rr)

        # рисуем все сегменты
        for p in self.positions:
            r = pygame.Rect(p[0], p[1], CELL, CELL)
            pygame.draw.rect(screen, self.color, r)


def handle_events(snake):
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit()
            sys.exit(0)

        if e.type == pygame.KEYDOWN:
            d = None
            if e.key == pygame.K_UP:
                d = (0, -1)
            elif e.key == pygame.K_DOWN:
                d = (0, 1)
            elif e.key == pygame.K_LEFT:
                d = (-1, 0)
            elif e.key == pygame.K_RIGHT:
                d = (1, 0)

            if d is not None:
                # запрет поворота назад
                cd = snake.dir
                if d != (-cd[0], -cd[1]):
                    snake.want_dir = d


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Snake (student)")
    clock = pygame.time.Clock()

    snake = Snake()
    apple = Apple()
    apple.respawn(set(snake.positions))

    screen.fill(BLACK)

    while True:
        clock.tick(FPS)

        handle_events(snake)
        snake.move()

        # съели яблоко
        if snake.head() == apple.pos:
            snake.length += 1
            apple.respawn(set(snake.positions))

        # врезались в себя
        if snake.head() in snake.positions[1:]:
            screen.fill(BLACK)
            snake.reset()
            apple.respawn(set(snake.positions))

        apple.draw(screen)
        snake.draw(screen)
        pygame.display.update()


if __name__ == "__main__":
    main()