# graphics.py : 화면 그리기
# 그림 파일 없이 동그라미, 네모, 세모로 그림
from PIL import Image, ImageDraw, ImageFont
import maze

# 화면 크기, 한 칸 크기, 시간 경고
W = H = 240
T = maze.TILE
WARN_TIME = 10   # 이 시간부터 남은 시간이 빨개짐(초)

# 색
PINK = (255, 170, 205)         # 솜사탕
LIGHT_PINK = (255, 210, 228)   # 솜사탕 밝은 부분
PURPLE = (70, 50, 90)          # 길, 배경
WHITE = (255, 255, 255)
BLUE = (100, 200, 255)         # 시작 칸
YELLOW = (255, 220, 60)        # 깃발, 안내 글
ORANGE = (255, 140, 40)        # 꼬마 머리카락
SKIN = (255, 220, 180)         # 꼬마 얼굴
BLACK = (40, 30, 50)           # 눈동자
RED = (220, 30, 60)            # 시간 경고

# 한글 글꼴
FONT_PATH = "/usr/share/fonts/truetype/naver-d2coding/D2Coding-Ver1.3.2-20180524-all.ttc"
TITLE_FONT = ImageFont.truetype(FONT_PATH, 32)   # 제목
SMALL_FONT = ImageFont.truetype(FONT_PATH, 16)   # 안내 글

# 여기에 그려서 화면으로 보냄
img = Image.new("RGB", (W, H))
draw = ImageDraw.Draw(img)


# 가운데가 (x, y)이고 반지름이 r인 동그라미
def circle(d, x, y, r, color):
    d.ellipse((x - r, y - r, x + r, y + r), fill=color)


# 칸 그림 만들기. 매번 그리지 않고 처음에 한 번만 그려 둠
def make_tiles():
    tiles = {}
    for ch in "#.SE":
        tiles[ch] = Image.new("RGB", (T, T), PURPLE)

    # 솜사탕: 동그라미를 겹쳐서 몽글몽글하게
    d = ImageDraw.Draw(tiles["#"])
    for x, y in [(4, 4), (11, 4), (4, 11), (11, 11), (8, 8)]:
        circle(d, x, y, 5, PINK)
    circle(d, 5, 5, 2, LIGHT_PINK)
    circle(d, 10, 10, 1, LIGHT_PINK)

    # 시작 칸: 하늘색 고리
    d = ImageDraw.Draw(tiles["S"])
    d.ellipse((2, 2, 13, 13), outline=BLUE, width=2)

    # 출구: 깃대와 세모 깃발
    d = ImageDraw.Draw(tiles["E"])
    d.rectangle((4, 2, 5, 14), fill=WHITE)
    d.polygon([(6, 2), (14, 5), (6, 9)], fill=YELLOW)
    d.rectangle((2, 13, 8, 14), fill=YELLOW)
    return tiles


TILES = make_tiles()


# 지도 그리기. 칸마다 만들어 둔 그림을 붙임
def draw_map(grid):
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            img.paste(TILES[ch], (x * T, y * T))


# 녹는 솜사탕. p가 0(막 뚫림)에서 1(다 녹음)로 갈수록 조각이 작아짐
def draw_melt(x, y, p):
    left, top = x * T, y * T
    r = int(5 * (1 - p))
    for dx, dy in [(3, 3), (12, 3), (3, 12), (12, 12)]:
        circle(draw, left + dx, top + dy, r, PINK)
    if p < 0.5:
        circle(draw, left + 8, top + 8, 2, WHITE)


# 꼬마 그리기. 눈이 바라보는 쪽으로 몰림
def draw_kid(x, y, face):
    cx = x * T + T // 2
    cy = y * T + T // 2
    circle(draw, cx, cy, 7, SKIN)
    draw.chord((cx - 7, cy - 7, cx + 7, cy + 7), 200, 340, fill=ORANGE)   # 머리카락
    for side in (-3, 3):
        ex = cx + side + face[0] * 2
        ey = cy + 1 + face[1] * 2
        circle(draw, ex, ey, 2, WHITE)
        circle(draw, ex + face[0], ey + face[1], 1, BLACK)


# 맨 위 줄: 남은 시간(왼쪽), 단계(가운데), 남은 숨(오른쪽). 글자가 잘 보이게 분홍 띠를 깜
def draw_hud(stage_no, left, breaths):
    draw.rectangle((0, 0, W - 1, T - 1), fill=PINK)

    time_text = f"남은 시간 {left}"
    time_color = PURPLE
    if left <= WARN_TIME:   # 얼마 안 남으면 빨간 바탕
        width = int(draw.textlength(time_text, font=SMALL_FONT))
        draw.rectangle((0, 0, width + 8, T - 1), fill=RED)
        time_color = WHITE
    draw.text((4, 0), time_text, font=SMALL_FONT, fill=time_color)

    draw.text((140, 0), f"{stage_no}단계", font=SMALL_FONT, fill=PURPLE)

    breath_text = f"숨 {breaths}"
    breath_x = W - 4 - int(draw.textlength(breath_text, font=SMALL_FONT))
    draw.text((breath_x, 0), breath_text, font=SMALL_FONT, fill=PURPLE)


# 글자 가로 가운데
def draw_centered(text, y, font, color):
    x = (W - int(draw.textlength(text, font=font))) // 2
    draw.text((x, y), text, font=font, fill=color)


# 로고: 막대에 꽂은 구멍 송송 솜사탕
def draw_logo():
    draw.rectangle((117, 70, 123, 118), fill=WHITE)   # 막대
    for x, y, r in [(95, 55, 24), (145, 55, 24), (108, 35, 24), (134, 36, 24), (120, 62, 26)]:
        circle(draw, x, y, r, PINK)
    for x, y, r in [(100, 48, 6), (133, 31, 4), (139, 63, 7), (116, 66, 3)]:
        circle(draw, x, y, r, PURPLE)   # 구멍


# 시작 화면 그리기. 센서가 없으면 알려 줌
def draw_title(no_sensor):
    draw.rectangle((0, 0, W, H), fill=PURPLE)
    draw_logo()
    draw_centered("구멍송송", 122, TITLE_FONT, PINK)
    draw_centered("솜사탕", 156, TITLE_FONT, PINK)
    draw_centered("아무 버튼이나 누르세요", 196, SMALL_FONT, WHITE)
    if no_sensor:
        draw_centered("센서 없음: #5로 뚫기", 218, SMALL_FONT, YELLOW)


# 끝 화면 그리기 (클리어, 시간 초과 같이 씀)
def draw_end(title, line):
    draw.rectangle((0, 0, W, H), fill=PURPLE)
    draw_centered(title, 75, TITLE_FONT, PINK)
    draw_centered(line, 125, SMALL_FONT, WHITE)
    draw_centered("아무 버튼이나 누르세요", 185, SMALL_FONT, WHITE)
