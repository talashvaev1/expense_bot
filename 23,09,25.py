import pygame
import sys

pygame.init()
WIDTH, HEIGHT = 1000, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Шахматы")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 28)
big_font = pygame.font.SysFont(None, 48)

# Используем ту же сетку, что и у тебя
rows, cols = 8, 8
cell_spacing = 5
grid_x, grid_y = 105, 55
grid_width, grid_height = 675, 675
cell_size = (grid_width - cell_spacing * (cols + 1)) // cols

# Вспомогательные цвета
BG = (194, 193, 136)
WHITE_COLOR = (245, 245, 245)
BLACK_COLOR = (30, 30, 30)
HIGHLIGHT_COLOR = (180, 230, 180)
MOVE_COLOR = (180, 180, 230)
SELECT_COLOR = (255, 220, 120)
BOARD_LIGHT = (240, 217, 181)
BOARD_DARK = (181, 136, 99)

# Шахматные юникод-символы (ч/б)
UNICODE_PIECES = {
    'K': '♔', 'Q': '♕', 'R': '♖', 'B': '♗', 'N': '♘', 'P': '♙',
    'k': '♚', 'q': '♛', 'r': '♜', 'b': '♝', 'n': '♞', 'p': '♟'
}

# Стартовая позиция в виде 8x8 списка (строка 0 = верхняя = 8-я горизонталь)
# Используем строчные для черных, заглавные для белых
start_board = [
    ['r', 'n', 'b', 'q', 'k', 'b', 'n', 'r'],
    ['p'] * 8,
    ['.'] * 8,
    ['.'] * 8,
    ['.'] * 8,
    ['.'] * 8,
    ['P'] * 8,
    ['R', 'N', 'B', 'Q', 'K', 'B', 'N', 'R']
]


def board_to_rect(row, col):
    """Получить pygame.Rect для клетки (row, col)"""
    x = grid_x + cell_spacing + col * (cell_size + cell_spacing)
    y = grid_y + cell_spacing + row * (cell_size + cell_spacing)
    return pygame.Rect(x, y, cell_size, cell_size)


def pixel_to_cell(mx, my):
    """Преобразовать пиксели в (row,col) или вернуть None"""
    for r in range(rows):
        for c in range(cols):
            rect = board_to_rect(r, c)
            if rect.collidepoint(mx, my):
                return r, c
    return None


# Копия доски (будем менять)
board = [row[:] for row in start_board]

turn_white = True  # ход белых сначала
selected = None  # (row,col) выбранной фигуры
legal_moves = []  # список legal moves для выбранной фигуры [(r,c), ...]


def in_bounds(r, c):
    return 0 <= r < 8 and 0 <= c < 8


def is_white_piece(piece):
    return piece != '.' and piece.isupper()


def is_black_piece(piece):
    return piece != '.' and piece.islower()


def same_color(p1, p2):
    if p1 == '.' or p2 == '.':
        return False
    return (p1.isupper() and p2.isupper()) or (p1.islower() and p2.islower())


def generate_moves_for_piece(r, c, board_state):
    """Генерируем ходы для фигуры в клетке r,c (без учёта шахов). Возвращаем список (r,c)"""
    piece = board_state[r][c]
    moves = []
    if piece == '.' or piece is None:
        return moves
    color_white = piece.isupper()
    p = piece.upper()

    directions = []
    if p == 'P':
        # пешка
        dir = -1 if color_white else 1  # белые идут вверх (в меньший row)
        start_row = 6 if color_white else 1
        # одно вперед
        nr, nc = r + dir, c
        if in_bounds(nr, nc) and board_state[nr][nc] == '.':
            moves.append((nr, nc))
            # два вперед из начала
            nr2 = r + 2 * dir
            if r == start_row and in_bounds(nr2, nc) and board_state[nr2][nc] == '.':
                moves.append((nr2, nc))
        # взятия по диагонали
        for dc in (-1, 1):
            nr, nc = r + dir, c + dc
            if in_bounds(nr, nc):
                target = board_state[nr][nc]
                if target != '.' and same_color(piece, target) is False:
                    moves.append((nr, nc))
        # (en passant не реализован)
    elif p == 'N':
        # конь
        for dr, dc in [(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)]:
            nr, nc = r + dr, c + dc
            if in_bounds(nr, nc):
                target = board_state[nr][nc]
                if target == '.' or not same_color(piece, target):
                    moves.append((nr, nc))
    elif p == 'B' or p == 'R' or p == 'Q':
        # слон/ладья/ферзь - скользящие
        if p == 'B' or p == 'Q':
            directions += [(-1, -1), (-1, 1), (1, -1), (1, 1)]
        if p == 'R' or p == 'Q':
            directions += [(-1, 0), (1, 0), (0, -1), (0, 1)]
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            while in_bounds(nr, nc):
                target = board_state[nr][nc]
                if target == '.':
                    moves.append((nr, nc))
                else:
                    if not same_color(piece, target):
                        moves.append((nr, nc))
                    break
                nr += dr
                nc += dc
    elif p == 'K':
        # король - один шаг
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = r + dr, c + dc
                if in_bounds(nr, nc):
                    target = board_state[nr][nc]
                    if target == '.' or not same_color(piece, target):
                        moves.append((nr, nc))
        # рокировка не реализована
    return moves


def all_moves_for_color(white_side, board_state):
    """все ходы для цвета (не используется сейчас, но может пригодиться)"""
    moves = []
    for r in range(8):
        for c in range(8):
            p = board_state[r][c]
            if p != '.' and (p.isupper() == white_side):
                for mv in generate_moves_for_piece(r, c, board_state):
                    moves.append(((r, c), mv))
    return moves


def move_piece(from_rc, to_rc, board_state):
    """Переместить фигуру и вернуть изменённую доску (мутирует переданный board_state)"""
    fr, fc = from_rc
    tr, tc = to_rc
    piece = board_state[fr][fc]
    board_state[tr][tc] = piece
    board_state[fr][fc] = '.'
    # пешка дошла до последней горизонтали => превращаем в ферзя
    if piece == 'P' and tr == 0:
        board_state[tr][tc] = 'Q'
    if piece == 'p' and tr == 7:
        board_state[tr][tc] = 'q'


def draw_board(surface, board_state, sel, legal):
    # фон
    surface.fill(BG)
    # рамка
    pygame.draw.rect(surface, BLACK_COLOR, (100, 50, 685, 685), 5)

    # рисуем клетки
    for r in range(rows):
        for c in range(cols):
            rect = board_to_rect(r, c)
            color = BOARD_LIGHT if (r + c) % 2 == 0 else BOARD_DARK
            pygame.draw.rect(surface, color, rect)

    # подсветка возможных ходов
    if sel is not None:
        srect = board_to_rect(*sel)
        pygame.draw.rect(surface, SELECT_COLOR, srect, 4)
    for mv in legal:
        mrect = board_to_rect(*mv)
        pygame.draw.rect(surface, MOVE_COLOR, mrect, 4)

    # рисуем фигуры
    for r in range(8):
        for c in range(8):
            piece = board_state[r][c]
            if piece != '.':
                rect = board_to_rect(r, c)
                # рисуем символ по центру клетки
                text = big_font.render(UNICODE_PIECES[piece], True,
                                        WHITE_COLOR if piece.isupper() else BLACK_COLOR)
                text_rect = text.get_rect(center=rect.center)
                surface.blit(text, text_rect)

    # рисуем подписи букв и цифр
    letters = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h']
    numbers = ['8', '7', '6', '5', '4', '3', '2', '1']

    for i, letter in enumerate(letters):
        x = grid_x + cell_spacing + i * (cell_size + cell_spacing) + cell_size // 2
        y = grid_y + grid_height + 20
        text = font.render(letter, True, BLACK_COLOR)
        text_rect = text.get_rect(center=(x, y))
        surface.blit(text, text_rect)

    for i, number in enumerate(numbers):
        x = grid_x - 20
        y = grid_y + cell_spacing + i * (cell_size + cell_spacing) + cell_size // 2
        text = font.render(number, True, BLACK_COLOR)
        text_rect = text.get_rect(center=(x, y))
        surface.blit(text, text_rect)

    # индикатор хода
    turn_text = "Белые" if turn_white else "Чёрные"
    t = font.render(f"Ход: {turn_text}", True, BLACK_COLOR)
    surface.blit(t, (820, 60))


# Главный цикл
running = True
while running:
    clock.tick(60)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = pygame.mouse.get_pos()
            cell = pixel_to_cell(*pos)
            if cell:
                r, c = cell
                clicked_piece = board[r][c]
                # Если ничего не выбрано и нажатие на свою фигуру => выбрать
                if selected is None:
                    if clicked_piece != '.':
                        if (clicked_piece.isupper() and turn_white) or (clicked_piece.islower() and not turn_white):
                            selected = (r, c)
                            legal_moves = generate_moves_for_piece(r, c, board)
                        else:
                            # нажали на чужую фигуру в свой ход — игнорируем
                            pass
                else:
                    # если нажали на ту же фигуру — снять выбор
                    if selected == (r, c):
                        selected = None
                        legal_moves = []
                    else:
                        # если нажали на клетку, которая в legal_moves — сделать ход
                        if (r, c) in legal_moves:
                            move_piece(selected, (r, c), board)
                            selected = None
                            legal_moves = []
                            turn_white = not turn_white
                        else:
                            # если нажали на свою другую фигуру — переключиться
                            if clicked_piece != '.' and ((clicked_piece.isupper() and turn_white) or (clicked_piece.islower() and not turn_white)):
                                selected = (r, c)
                                legal_moves = generate_moves_for_piece(r, c, board)
                            else:
                                # иначе просто снять выбор
                                selected = None
                                legal_moves = []

    # Отрисовка
    draw_board(screen, board, selected, legal_moves)
    pygame.display.flip()

pygame.quit()
sys.exit()
