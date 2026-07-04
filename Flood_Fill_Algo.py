import pygame
from collections import deque

pygame.init()

SCREEN_WIDTH = 700
SCREEN_HEIGHT = 700

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Flood Fill Algorithm (BFS)")

clock = pygame.time.Clock()

# Game Variables
running = True

# Read map
with open("maps/flood.txt") as f:
    map_data = [[int(c) for c in row.strip()] for row in f.readlines()]

ROWS = len(map_data)
COLS = len(map_data[0])

CELL_SIZE = 70

# ---------------- BFS ---------------- #

q = deque()

start_row = 1
start_col = 1

# Start only if the starting cell is empty
if map_data[start_row][start_col] == 0:
    map_data[start_row][start_col] = 2
    q.append((start_row, start_col))

del_row = [-1, 0, 1, 0]
del_col = [0, -1, 0, 1]

# --------------- Game Loop --------------- #

while running:

    # Process one BFS node every frame
    if q:

        row, col = q.popleft()

        for i in range(4):

            nrow = row + del_row[i]
            ncol = col + del_col[i]

            if (
                0 <= nrow < ROWS
                and 0 <= ncol < COLS
                and map_data[nrow][ncol] == 0
            ):

                map_data[nrow][ncol] = 2
                q.append((nrow, ncol))

    # Draw
    screen.fill((30, 30, 30))

    for y, row in enumerate(map_data):
        for x, tile in enumerate(row):

            if tile == 1:
                color = (60, 60, 60)           # Wall

            elif tile == 2:
                color = (30, 144, 255)         # Water

            else:
                color = (255, 255, 255)        # Empty

            pygame.draw.rect(
                screen,
                color,
                (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            )

            

    pygame.display.flip()

    # Limit FPS (controls animation speed)
    clock.tick(10)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

pygame.quit()