from omok_utils import *

board = make_board()
first = input('먼저 둘 돌 (흑/백) : ')
if first == WHITE:
    stone = WHITE
else:
    stone = BLACK

while True:
    print(board_text(board))
    try:
        text = input(f'{stone} 차례 (행 열) : ').split()
        r = int(text[0])
        c = int(text[1])
    except (ValueError, IndexError):
        print('숫자 두 개를 띄어 입력하세요. 예) 7 7')
        continue
    if not can_place(board, r, c):
        print('둘 수 없는 칸입니다.')
        continue
    board[r][c] = stone
    if is_win(board, r, c):
        print(board_text(board))
        print(f'{stone}이 이겼습니다!')
        break
    if is_double_three(board, r, c):
        board[r][c] = EMPTY                  # 되돌리기
        print('3-3 금지 자리입니다. 다른 곳에 두세요.')
        continue
    if is_full(board):
        print(board_text(board))
        print('무승부입니다.')
        break
    stone = next_turn(stone)