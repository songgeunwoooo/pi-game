# main.py : 시작 화면, 꼬마 이동, 구멍 뚫기(입김), 숨 횟수, 클리어, 제한 시간, 3단계
import time
import board, digitalio
from adafruit_rgb_display import st7789
import maze
import controls
import breath
import graphics

# 초당 프레임, 이동 간격, 녹는 시간 (단계별 제한 시간과 숨 횟수는 maze.py)
FPS = 20
MOVE_DELAY = 0.15   # 한 칸 가는 간격(초)
MELT_TIME = 0.4     # 솜사탕이 녹는 모습을 보여 주는 시간(초)

# 화면 핀 (수업 샘플이랑 game.py 참고)
cs = digitalio.DigitalInOut(board.CE0)
dc = digitalio.DigitalInOut(board.D25)
rst = digitalio.DigitalInOut(board.D24)

# 백라이트 켜기
bl = digitalio.DigitalInOut(board.D26)
bl.switch_to_output()
bl.value = True

# 화면 만들기
disp = st7789.ST7789(
    board.SPI(), width=graphics.W, height=graphics.H, y_offset=80, rotation=180,
    cs=cs, dc=dc, rst=rst, baudrate=24000000,
)


# 처음 상태
stage = 0           # 지금 단계 (0이 1단계)
total = 0           # 클리어한 단계들의 남은 시간 합
face = (1, 0)       # 바라보는 방향
last_move = 0.0     # 마지막으로 움직인 시각
end_time = 0.0      # 끝난 시각
score = 0           # 클리어했을 때 남은 시간
melt_x = melt_y = 0 # 마지막으로 뚫은 칸
melt_time = 0.0     # 뚫은 시각
state = "title"     # title / start / play / clear / over

# 게임 루프. 한 바퀴가 한 프레임
try:
    while True:
        now = time.monotonic()
        blow = breath.blown()   # 입김 읽기. 화면과 상관없이 매번 읽어서 글자가 쌓이지 않게
        if blow:
            print("입김 감지")     # 확인용, 나중에 지움

        # 단계 시작: 지도, 꼬마, 시간, 숨을 새로 준비 (다시 도전할 때도 씀)
        if state == "start":
            stage_map, time_limit, breaths = maze.STAGES[stage]
            grid = maze.make_grid(stage_map)
            kid_x, kid_y = maze.find(grid, "S")
            face = (1, 0)
            melt_time = 0.0
            start_time = now
            state = "play"

        if state == "title":
            # 시작 화면: 아무 버튼이나 누르면 게임으로
            if controls.any_pressed():
                while controls.any_pressed():   # 손 뗄 때까지 대기 (#6으로 시작하면 바로 꺼져서)
                    time.sleep(0.05)
                stage = 0
                total = 0
                state = "start"
            graphics.draw_title(breath.port is None)
        elif state in ("clear", "over"):
            # 1초는 화면을 보여 주고, 그 뒤 아무 버튼이나 누르면 다음 단계, 다시 도전, 처음 중 하나로
            last_stage = stage == len(maze.STAGES) - 1
            if state == "over":
                graphics.draw_end("시간 초과", f"{stage + 1}단계 다시 도전")
            elif last_stage:
                graphics.draw_end("모두 클리어!", f"점수 {total}점")
            else:
                graphics.draw_end(f"{stage + 1}단계 클리어!", f"남은 시간 {score}초")
            if now - end_time >= 1 and controls.any_pressed():
                while controls.any_pressed():   # 손 뗄 때까지 대기
                    time.sleep(0.05)
                if state == "over":
                    state = "start"      # 같은 단계 다시
                elif last_stage:
                    state = "title"      # 다 깨면 처음으로
                else:
                    stage += 1           # 다음 단계
                    state = "start"
        else:
            # 게임 중 #6은 종료
            if controls.button_b():
                break

            # 입김(안 되면 A 버튼): 바라보는 앞 칸 뚫기. 실제로 뚫렸을 때만 숨이 줄어듦
            if (blow or controls.button_a()) and breaths > 0:
                front_x = kid_x + face[0]
                front_y = kid_y + face[1]
                if maze.dig(grid, front_x, front_y):
                    breaths -= 1
                    melt_x, melt_y = front_x, front_y
                    melt_time = now

            # 조이스틱 방향 읽기
            dx, dy = controls.direction()
            if (dx, dy) != (0, 0):
                face = (dx, dy)       # 막혀도 방향은 바뀜
                # 일정 간격마다 한 칸(안 그러면 너무 빠름), 벽이면 안 움직임
                if now - last_move >= MOVE_DELAY:
                    if maze.can_walk(grid, kid_x + dx, kid_y + dy):
                        kid_x += dx
                        kid_y += dy
                    last_move = now

            # 남은 시간
            left = int(time_limit - (now - start_time))

            # 출구에 닿으면 클리어, 시간이 다 되면 시간 초과
            if grid[kid_y][kid_x] == "E":
                score = left
                total += left
                state = "clear"
                end_time = now
            elif left <= 0:
                state = "over"
                end_time = now

            # 지도, 녹는 솜사탕, 꼬마, 맨 위 줄 순서로 그리기
            graphics.draw_map(grid)
            if now - melt_time < MELT_TIME:
                graphics.draw_melt(melt_x, melt_y, (now - melt_time) / MELT_TIME)
            graphics.draw_kid(kid_x, kid_y, face)
            graphics.draw_hud(stage + 1, left, breaths)

        # 화면에 보내고 프레임 시간 맞추기
        disp.image(graphics.img)
        time.sleep(max(0, 1 / FPS - (time.monotonic() - now)))
except KeyboardInterrupt:
    pass
finally:
    # 끝낼 때 화면 끄기
    graphics.draw.rectangle((0, 0, graphics.W, graphics.H), fill=(0, 0, 0))
    disp.image(graphics.img)
    bl.value = False
    print("종료")
