import streamlit as st
from omok_utils import *

st.set_page_config(page_title='오목', layout='wide')   # 15칸이 들어가게 넓은 화면

# [모바일] 휴대폰(폭 640px 이하)에서도 15칸을 한 줄에 : 열이 세로로 쌓이지 않게
st.markdown('''
<style>
@media (max-width: 640px) {
  div[data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: 2px !important; }
  div[data-testid="stHorizontalBlock"] > div { min-width: 0 !important; flex: 1 1 0 !important; width: auto !important; }
  div[data-testid="stHorizontalBlock"] button { padding: 0 !important; min-height: 1.6rem !important; }
  div[data-testid="stVerticalBlock"] { gap: 3px !important; }
}
</style>
''', unsafe_allow_html=True)

MARK = {BLACK: '⚫', WHITE: '⚪', EMPTY: '　'}     # 판 글자 → 버튼에 보일 모양

def new_game(first):                              # 새 판 : 먼저 둘 돌을 받아 시작
    st.session_state.board = make_board()
    st.session_state.stone = first
    st.session_state.result = ''                  # '' 진행 중 / '흑' / '백' / '무승부'
    st.session_state.msg = ''                     # 3-3 경고 문구
    st.session_state.history = []                 # [기본 ①] 둔 순서 기록 : (r, c) 목록
    st.session_state.page = 'play'

def go_start():                                   # [새 게임] : 순서 선택 화면으로
    st.session_state.page = 'start'

def go_home():                                    # [처음으로 돌아가기] : 전적도 0부터
    st.session_state.wins = {BLACK: 0, WHITE: 0}
    st.session_state.page = 'start'

def undo():                                       # [기본 ②] 무르기 : 마지막 한 수 되돌리기
    history = st.session_state.history
    if history:
        r, c = history.pop()                      # 마지막 수를 꺼내서
        board = st.session_state.board
        st.session_state.stone = board[r][c]      # 차례 = 그 칸에 있던 돌 (둔 사람이 다시)
        board[r][c] = EMPTY                       # 그 칸을 빈 칸으로
        st.session_state.msg = ''

if 'page' not in st.session_state:                # 처음 접속했을 때만
    go_home()

st.title('⚫ 오목 ⚪')

# ① 시작 화면 : 흑 · 백 중 먼저 둘 돌 고르기
if st.session_state.page == 'start':
    first = st.radio('먼저 둘 돌을 고르세요', [BLACK, WHITE], horizontal=True)
    if st.button('게임 시작', type='primary'):
        new_game(first)
        st.rerun()

# ② 게임 화면 : 버튼 판 · 판정
else:
    board = st.session_state.board
    done = st.session_state.result != ''
    if not done:
        st.write(f'**{MARK[st.session_state.stone]} {st.session_state.stone} 차례**입니다.')
    history = st.session_state.history
    last = history[-1] if history else None       # [기본 ①] 마지막 수 (둔 수가 있을 때만)
    if last:
        lr, lc = last
        st.caption(f'마지막 수 : {board[lr][lc]} ({lr}, {lc}) · 총 {len(history)}수')
    if st.session_state.msg:
        st.warning(st.session_state.msg)

    for r in range(SIZE):
        cols = st.columns(SIZE, gap='small')
        for c in range(SIZE):
            # ===== [심화 B] 버튼 수정 시작 =====
            label = MARK[board[r][c]]
            ban = not done and is_forbidden(board, r, c, st.session_state.stone)   # [심화 B] 금지 자리?
            if ban:
                label = '❌'                                 # [심화 B] 금지 칸은 ❌
            kind = 'primary' if (r, c) == last else 'secondary'   # [기본 ①] 마지막 수 → 빨간 버튼
            clicked = cols[c].button(label, key=f'{r}-{c}', disabled=ban,   # [심화 B] ❌ 칸은 못 누름
                                     type=kind, use_container_width=True)
            # ===== [심화 B] 버튼 수정 끝 =====
            if clicked and not done and board[r][c] == EMPTY:
                stone = st.session_state.stone
                board[r][c] = stone
                st.session_state.history.append((r, c))    # [기본 ①] 돌을 놓은 직후 기록
                st.session_state.msg = ''
                if is_win(board, r, c):
                    st.session_state.result = stone
                    st.session_state.wins[stone] += 1
                elif stone == BLACK and is_overline(board, r, c):   # [심화 A] 흑 장목 금지
                    board[r][c] = EMPTY                    # 되돌리기
                    st.session_state.history.pop()
                    st.session_state.msg = '흑은 장목(6목 이상)을 둘 수 없습니다.'
                elif stone == BLACK and is_double_three(board, r, c):   # [심화 A] 흑만 3-3 금지
                    board[r][c] = EMPTY                    # 3-3이면 되돌리기
                    st.session_state.history.pop()         # [기본 ①] 기록에서도 빼기
                    st.session_state.msg = '흑은 3-3 자리에 둘 수 없습니다. 다른 곳에 두세요.'
                elif is_full(board):
                    st.session_state.result = '무승부'
                else:
                    st.session_state.stone = next_turn(stone)
                st.rerun()

    # ③ 결과
    if st.session_state.result == '무승부':
        st.info('무승부입니다.')
    elif done:
        st.success(f'{st.session_state.result}이 이겼습니다!')

    c1, c2, c3 = st.columns(3)
    c1.button('무르기', on_click=undo, disabled=done or not history,   # [기본 ②]
              use_container_width=True)
    c2.button('새 게임', on_click=go_start, use_container_width=True)
    c3.button('처음으로 돌아가기', on_click=go_home, use_container_width=True)

# ④ 전적 · 게임 규칙 (항상 아래에)
wins = st.session_state.wins
st.subheader(f'전적 : 흑 {wins[BLACK]}승, 백 {wins[WHITE]}승')
st.markdown('''
 **게임 규칙**
- 15×15 판에 흑과 백이 번갈아 한 개씩 돌을 놓는다.
- 가로 · 세로 · 대각선으로 5개를 먼저 이으면 승리한다.
- 흑 : 정확히 5개일 때만 승리. **3-3 금지**, **장목(6개 이상) 금지**.
- 백 : 5개 이상이면 승리(6목도 승리). 3-3도 둘 수 있다.
- 흑 차례에 둘 수 없는 자리(3-3 · 장목)는 ❌로 표시되고 누를 수 없다.
- [무르기] : 마지막 한 수를 되돌리고, 그 돌을 둔 사람이 다시 둔다.
- [새 게임] : 전적은 그대로, 먼저 둘 돌을 다시 고른다.
- [처음으로 돌아가기] : 전적을 0승부터 다시 시작한다.
  ''')