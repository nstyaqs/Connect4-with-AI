import numpy as np
import random
import pygame
import sys
import math

BG_COLOR = (245, 245, 245)
CELL_COLOR = (200, 200, 200)
PLAYER_COLOR = (10, 30, 120)
AI_COLOR = (0, 180, 160)
HIGHLIGHT = (255, 255, 255)
WIN_COLOR = (0, 255, 100)
TEXT_COLOR = (0, 0, 0)
BUTTON_COLOR = (100, 100, 100)

ROW_COUNT = 6
COLUMN_COUNT = 7

PLAYER = 0
AI = 1

PLAYER_PIECE = 1
AI_PIECE = 2
WINDOW_LENGTH = 4


# основна логіка гри
def create_board():
    return np.zeros((ROW_COUNT, COLUMN_COUNT))


def drop_piece(board, row, col, piece):
    board[row][col] = piece


def is_valid_location(board, col):
    return board[ROW_COUNT - 1][col] == 0


def get_next_open_row(board, col):
    for r in range(ROW_COUNT):
        if board[r][col] == 0:
            return r


def winning_move(board, piece):
    # горизонталі
    for c in range(COLUMN_COUNT - 3):
        for r in range(ROW_COUNT):
            if all(board[r][c + i] == piece for i in range(4)):
                return [(r, c + i) for i in range(4)]
    # вертикалі
    for c in range(COLUMN_COUNT):
        for r in range(ROW_COUNT - 3):
            if all(board[r + i][c] == piece for i in range(4)):
                return [(r + i, c) for i in range(4)]
    # \
    for c in range(COLUMN_COUNT - 3):
        for r in range(ROW_COUNT - 3):
            if all(board[r + i][c + i] == piece for i in range(4)):
                return [(r + i, c + i) for i in range(4)]
    # /
    for c in range(COLUMN_COUNT - 3):
        for r in range(3, ROW_COUNT):
            if all(board[r - i][c + i] == piece for i in range(4)):
                return [(r - i, c + i) for i in range(4)]
    return None


# ші
def is_board_full(board):
    return all(board[ROW_COUNT - 1][c] != 0 for c in range(COLUMN_COUNT))


def evaluate_window(window, piece):
    score = 0
    opp_piece = PLAYER_PIECE if piece == AI_PIECE else AI_PIECE

    if window.count(piece) == 4:
        score += 100
    elif window.count(piece) == 3 and window.count(0) == 1:
        score += 5
    elif window.count(piece) == 2 and window.count(0) == 2:
        score += 2

    if window.count(opp_piece) == 3 and window.count(0) == 1:
        score -= 4

    return score


def score_position(board, piece):
    score = 0
    # центр
    center_array = [int(i) for i in list(board[:, COLUMN_COUNT // 2])]
    score += center_array.count(piece) * 3
    # горизонталі
    for r in range(ROW_COUNT):
        row_array = [int(i) for i in list(board[r, :])]
        for c in range(COLUMN_COUNT - 3):
            window = row_array[c:c + WINDOW_LENGTH]
            score += evaluate_window(window, piece)
    # вертикалі
    for c in range(COLUMN_COUNT):
        col_array = [int(i) for i in list(board[:, c])]
        for r in range(ROW_COUNT - 3):
            window = col_array[r:r + WINDOW_LENGTH]
            score += evaluate_window(window, piece)
    # діагоналі
    for r in range(ROW_COUNT - 3):
        for c in range(COLUMN_COUNT - 3):
            window = [board[r + i][c + i] for i in range(WINDOW_LENGTH)]
            score += evaluate_window(window, piece)
            window = [board[r + 3 - i][c + i] for i in range(WINDOW_LENGTH)]
            score += evaluate_window(window, piece)
    return score


def get_valid_locations(board):
    return [c for c in range(COLUMN_COUNT) if is_valid_location(board, c)]


def is_terminal_node(board):
    return winning_move(board, PLAYER_PIECE) or winning_move(board, AI_PIECE) or len(get_valid_locations(board)) == 0


def minimax(board, depth, alpha, beta, maximizingPlayer):
    valid_locations = get_valid_locations(board)
    if depth == 0 or is_terminal_node(board):
        if winning_move(board, AI_PIECE):
            return (None, 10 ** 14)
        elif winning_move(board, PLAYER_PIECE):
            return (None, -10 ** 14)
        else:
            return (None, score_position(board, AI_PIECE))
    if maximizingPlayer:
        value = -math.inf
        column = random.choice(valid_locations)
        for col in valid_locations:
            row = get_next_open_row(board, col)
            b_copy = board.copy()
            drop_piece(b_copy, row, col, AI_PIECE)
            new_score = minimax(b_copy, depth - 1, alpha, beta, False)[1]
            if new_score > value:
                value, column = new_score, col
            alpha = max(alpha, value)
            if alpha >= beta:
                break
        return column, value
    else:
        value = math.inf
        column = random.choice(valid_locations)
        for col in valid_locations:
            row = get_next_open_row(board, col)
            b_copy = board.copy()
            drop_piece(b_copy, row, col, PLAYER_PIECE)
            new_score = minimax(b_copy, depth - 1, alpha, beta, True)[1]
            if new_score < value:
                value, column = new_score, col
            beta = min(beta, value)
            if alpha >= beta:
                break
        return column, value


# кнопки
class Button:
    def __init__(self, x, y, w, h, text, color, hover_color, text_color):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.font = pygame.font.SysFont("monospace", 35, bold=True)

    def draw(self, screen, mouse_pos):
        pygame.draw.rect(screen, self.color, self.rect, border_radius=10)
        pygame.draw.rect(screen, TEXT_COLOR, self.rect, 3, border_radius=10)

        text_surface = self.font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)


def draw_board(board, last_move=None, winning_cells=None):
    screen.fill(BG_COLOR)
    # поле
    for c in range(COLUMN_COUNT):
        for r in range(ROW_COUNT):
            rect_x, rect_y = c * SQUARESIZE, r * SQUARESIZE + SQUARESIZE
            pygame.draw.rect(screen, CELL_COLOR, (rect_x, rect_y, SQUARESIZE, SQUARESIZE))
            pygame.draw.circle(screen, BG_COLOR,
                               (rect_x + SQUARESIZE // 2, rect_y + SQUARESIZE // 2), RADIUS)
    # фішки
    for c in range(COLUMN_COUNT):
        for r in range(ROW_COUNT):
            piece = board[r][c]
            if piece == PLAYER_PIECE:
                color = PLAYER_COLOR
            elif piece == AI_PIECE:
                color = AI_COLOR
            else:
                continue

            x = c * SQUARESIZE + SQUARESIZE // 2
            y = height - (r * SQUARESIZE + SQUARESIZE // 2)
            pygame.draw.circle(screen, color, (x, y), RADIUS - 5)

            if last_move and (r, c) == last_move:
                pygame.draw.circle(screen, (255, 215, 0), (x, y), RADIUS, 5)

            if winning_cells and (r, c) in winning_cells:
                pygame.draw.circle(screen, WIN_COLOR, (x, y), RADIUS, 6)

    pygame.display.update()


def draw_menu():
    screen.fill((220, 220, 220))
    font = pygame.font.SysFont("monospace", 60, bold=True)
    title = font.render("Connect 4", True, TEXT_COLOR)
    screen.blit(title, (width // 2 - title.get_width() // 2, 80))

    button_width, button_height = 320, 70
    button_x = width // 2 - button_width // 2

    player_button = Button(button_x, 200, button_width, button_height,
                           "Player First", PLAYER_COLOR, (30, 60, 180), (255, 255, 255))
    ai_button = Button(button_x, 300, button_width, button_height,
                       "AI First", AI_COLOR, (20, 220, 200), (255, 255, 255))

    choosing, turn = True, PLAYER
    while choosing:
        mouse_pos = pygame.mouse.get_pos()

        screen.fill((220, 220, 220))
        screen.blit(title, (width // 2 - title.get_width() // 2, 80))

        player_button.draw(screen, mouse_pos)
        ai_button.draw(screen, mouse_pos)
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if player_button.is_clicked(event.pos):
                    turn, choosing = PLAYER, False
                elif ai_button.is_clicked(event.pos):
                    turn, choosing = AI, False

    return turn


def show_winner(text):
    label = myfont.render(text, True, TEXT_COLOR)
    screen.blit(label, (width // 2 - label.get_width() // 2, 10))
    pygame.display.update()
    pygame.time.wait(2000)


def play_again_menu():
    button_width, button_height = 250, 80
    spacing = 20
    total_width = button_width * 2 + spacing
    start_x = width // 2 - total_width // 2
    button_y = height // 2 - button_height // 2

    play_again_button = Button(start_x, button_y, button_width, button_height,
                               "Play Again", (80, 180, 80), (120, 220, 120), (255, 255, 255))
    exit_button = Button(start_x + button_width + spacing, button_y, button_width, button_height,
                         "Exit", (180, 80, 80), (220, 120, 120), (255, 255, 255))

    waiting = True
    while waiting:
        mouse_pos = pygame.mouse.get_pos()

        play_again_button.draw(screen, mouse_pos)
        exit_button.draw(screen, mouse_pos)
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if play_again_button.is_clicked(event.pos):
                    waiting = False
                elif exit_button.is_clicked(event.pos):
                    sys.exit()


# основна програма
pygame.init()
SQUARESIZE = 100
width = COLUMN_COUNT * SQUARESIZE
height = (ROW_COUNT + 1) * SQUARESIZE
RADIUS = int(SQUARESIZE / 2 - 5)
screen = pygame.display.set_mode((width, height))
myfont = pygame.font.SysFont("monospace", 75)

while True:
    board = create_board()
    game_over = False
    last_move = None
    winning_cells = None
    turn = draw_menu()
    draw_board(board)

    while not game_over:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()

            if event.type == pygame.MOUSEMOTION and turn == PLAYER:
                pygame.draw.rect(screen, BG_COLOR, (0, 0, width, SQUARESIZE))
                posx = event.pos[0]
                pygame.draw.circle(screen, PLAYER_COLOR, (posx, SQUARESIZE // 2), RADIUS)
                pygame.display.update()

            if event.type == pygame.MOUSEBUTTONDOWN and turn == PLAYER:
                pygame.draw.rect(screen, BG_COLOR, (0, 0, width, SQUARESIZE))
                posx = event.pos[0]
                col = int(posx / SQUARESIZE)
                if is_valid_location(board, col):
                    row = get_next_open_row(board, col)
                    drop_piece(board, row, col, PLAYER_PIECE)
                    last_move = (row, col)
                    winning_cells = winning_move(board, PLAYER_PIECE)
                    if winning_cells:
                        draw_board(board, last_move, winning_cells)
                        show_winner("Player wins!")
                        game_over = True
                    turn = AI
                    draw_board(board, last_move, winning_cells)

        if turn == AI and not game_over:
            print("\n" + "-" * 50)
            print("ШІ обирає хід")
            valid_cols = get_valid_locations(board)
            print(f"Доступні колонки: {valid_cols}")

            # найкращий хід
            col, minimax_score = minimax(board, 4, -math.inf, math.inf, True)
            print(f"Обраний хід: колонка {col}")
            print(f"Minimax оцінка: {minimax_score}")
            print("-" * 50)

            if is_valid_location(board, col):
                row = get_next_open_row(board, col)
                drop_piece(board, row, col, AI_PIECE)
                last_move = (row, col)
                winning_cells = winning_move(board, AI_PIECE)
                if winning_cells:
                    draw_board(board, last_move, winning_cells)
                    show_winner("AI wins!")
                    game_over = True
                elif is_board_full(board):
                    draw_board(board, last_move, winning_cells)
                    show_winner("Draw!")
                    game_over = True
                else:
                    turn = PLAYER
                draw_board(board, last_move, winning_cells)

    play_again_menu()