import pygame
import heapq

pygame.init()

SCREEN_WIDTH = 700
SCREEN_HEIGHT = 700
DISPLAY_SIZE = 300

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("A* Search")
display = pygame.Surface((DISPLAY_SIZE, DISPLAY_SIZE))

# COLORS
GREY = (30, 30, 30)
BLACK = (0, 0, 0)
PLAYER_BORDER = (20, 20, 20)

# Isometric grid constants (matches the original x*10-y*10, x*5+y*5 blit math)
TILE_W = 10
TILE_H = 5
OFFSET_X = 100
OFFSET_Y = 100

MOVE_DELAY = 150  # ms between steps while the player walks the path

running = True

# Image Loaders
grass1 = pygame.image.load("images/grass.png")
grass2 = pygame.image.load("images/grass2.png")
cement = pygame.image.load("images/cement.png")

grass1.set_colorkey(BLACK)
grass2.set_colorkey(BLACK)
cement.set_colorkey(BLACK)


def sample_tile_color(img):
    """Pull a representative non-transparent colour out of a tile image,
    so the player rect visually belongs with the tiles instead of being
    some arbitrary colour."""
    w, h = img.get_size()
    for yy in range(h // 3, h):
        for xx in range(w):
            r, g, b, a = img.get_at((xx, yy))
            if a != 0 and (r, g, b) != BLACK:
                return (r, g, b)
    return (200, 200, 200)


PLAYER_COLOR = sample_tile_color(grass1)

with open('maps/A_star.txt') as f:
    map_data = [[int(c) for c in row] for row in f.read().split('\n') if row]

GRID_H = len(map_data)
GRID_W = len(map_data[0])


def grid_to_screen(x, y):
    sx = x * TILE_W - y * TILE_W + OFFSET_X
    sy = x * TILE_H + y * TILE_H + OFFSET_Y
    return sx, sy


def screen_to_grid(sx, sy):
    sx -= OFFSET_X
    sy -= OFFSET_Y
    gx = (sx / TILE_W + sy / TILE_H) / 2
    gy = (sy / TILE_H - sx / TILE_W) / 2
    return round(gx), round(gy)


def in_bounds(x, y):
    return 0 <= x < GRID_W and 0 <= y < GRID_H


def neighbors(node):
    x, y = node
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nx, ny = x + dx, y + dy
        if in_bounds(nx, ny):
            yield (nx, ny)


def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def a_star(start, goal):
    if start == goal:
        return [start]

    open_set = [(0, start)]
    came_from = {}
    g_score = {start: 0}

    while open_set:
        _, current = heapq.heappop(open_set)

        if current == goal:
            path = [current]
            while current in came_from:
                current = came_from[current]
                path.append(current)
            path.reverse()
            return path

        for nxt in neighbors(current):
            tentative = g_score[current] + 1
            if tentative < g_score.get(nxt, float('inf')):
                came_from[nxt] = current
                g_score[nxt] = tentative
                f_score = tentative + heuristic(nxt, goal)
                heapq.heappush(open_set, (f_score, nxt))

    return None  # no path found


# Game state
player_pos = (0, 0)
path = []          # remaining grid tiles still to walk (excludes current tile)
target = None      # current destination tile, rendered as cement

clock = pygame.time.Clock()
last_move_time = pygame.time.get_ticks()

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            # scale from the real window down to the 300x300 display surface
            mx = mx * DISPLAY_SIZE / SCREEN_WIDTH
            my = my * DISPLAY_SIZE / SCREEN_HEIGHT
            gx, gy = screen_to_grid(mx, my)
            if in_bounds(gx, gy):
                new_path = a_star(player_pos, (gx, gy))
                if new_path:
                    path = new_path[1:]  # drop the tile the player is already on
                    target = (gx, gy)

    now = pygame.time.get_ticks()
    if path and now - last_move_time > MOVE_DELAY:
        player_pos = path.pop(0)
        last_move_time = now

    display.fill(GREY)

    path_set = set(path)

    for y, row in enumerate(map_data):
        for x, tile in enumerate(row):
            sx, sy = grid_to_screen(x, y)
            if (x, y) == target:
                img = cement
            elif (x, y) in path_set:
                img = grass2
            else:
                img = grass1
            display.blit(img, (sx, sy))

    # Draw the player as a simple rect sitting on its current tile
    px, py = grid_to_screen(*player_pos)
    player_rect = pygame.Rect(0, 0, TILE_W, TILE_W)
    player_rect.center = (px + TILE_W, py + TILE_H)
    pygame.draw.rect(display, PLAYER_COLOR, player_rect)
    pygame.draw.rect(display, PLAYER_BORDER, player_rect, 1)

    screen.blit(pygame.transform.scale(display, screen.get_size()), (0, 0))
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
quit()