import sys
import subprocess

def install(package):
    subprocess.check_call([sys.executable, "-m", "pip", "install", package])

required_packages = [
    "pyautogui",
    "screeninfo"
]

for pkg in required_packages:
    try:
        __import__(pkg)
    except ImportError:
        install(pkg)

# ---- normal imports after install ----
import random
import time
import winsound
import threading
import tkinter as tk
import pyautogui
from screeninfo import get_monitors

WINDOW_WIDTH = 300
WINDOW_HEIGHT = 300
BALL_RADIUS = 15
NUM_BALLS_PER_WINDOW = 10  # more balls per window
ACTION_DELAY = 0.05
BALL_MOVE_DELAY = 15
BG_FLASH_DELAY = 50


def random_color():
    r, g, b = random.randint(0,255), random.randint(0,255), random.randint(0,255)
    return f"#{r:02x}{g:02x}{b:02x}"

def invert_color(color):
    r = 255 - int(color[1:3], 16)
    g = 255 - int(color[3:5], 16)
    b = 255 - int(color[5:7], 16)
    return f"#{r:02x}{g:02x}{b:02x}"

def random_mouse():
    monitors = get_monitors()
    m = random.choice(monitors)
    x = random.randint(m.x, m.x + m.width - 1)
    y = random.randint(m.y, m.y + m.height - 1)
    pyautogui.moveTo(x, y, duration=0.05)

def chaotic_beep():
    def song():
        while True:
            num_notes = random.randint(4, 12)
            for _ in range(num_notes):
                freq = random.randint(200, 6000)
                dur = random.randint(50, 400)
                winsound.Beep(freq, dur)
                time.sleep(random.uniform(0.05, 0.15))
            time.sleep(random.uniform(0.05, 0.2))
    threading.Thread(target=song, daemon=True).start()


class Ball:
    def __init__(self, canvas, x, y, dx, dy, color):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.dx = dx
        self.dy = dy
        self.radius = BALL_RADIUS
        self.color = color
        self.id = canvas.create_oval(x-BALL_RADIUS, y-BALL_RADIUS, x+BALL_RADIUS, y+BALL_RADIUS, fill=color)

    def move(self):
        self.x += self.dx
        self.y += self.dy
        if self.x - self.radius <= 0 or self.x + self.radius >= WINDOW_WIDTH:
            self.dx = -self.dx
        if self.y - self.radius <= 0 or self.y + self.radius >= WINDOW_HEIGHT:
            self.dy = -self.dy
        self.canvas.coords(self.id, self.x-self.radius, self.y-self.radius, self.x+self.radius, self.y+self.radius)


def chaos_window(monitor):
    root = tk.Tk()
    root.overrideredirect(True)
    root.attributes("-topmost", True)  # always on top
    root.protocol("WM_DELETE_WINDOW", lambda: None)  # disable closing

    # Random spawn
    x = random.randint(monitor.x, monitor.x + monitor.width - WINDOW_WIDTH)
    y = random.randint(monitor.y, monitor.y + monitor.height - WINDOW_HEIGHT)
    root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{x}+{y}")
    canvas = tk.Canvas(root, width=WINDOW_WIDTH, height=WINDOW_HEIGHT)
    canvas.pack(fill="both", expand=True)

    chaotic_beep()

    balls = []
    for _ in range(NUM_BALLS_PER_WINDOW):
        bg_color = random_color()
        ball_color = invert_color(bg_color)
        x_pos = random.randint(BALL_RADIUS, WINDOW_WIDTH-BALL_RADIUS)
        y_pos = random.randint(BALL_RADIUS, WINDOW_HEIGHT-BALL_RADIUS)
        dx, dy = random.choice([-5,5]), random.choice([-5,5])
        balls.append(Ball(canvas, x_pos, y_pos, dx, dy, ball_color))

    def update_balls():
        for ball in balls:
            ball.move()
        root.after(BALL_MOVE_DELAY, update_balls)

    def flash_bg():
        canvas.config(bg=random_color())
        root.after(BG_FLASH_DELAY, flash_bg)

    def chaos_actions():
        choice = random.randint(1, 3)
        if choice == 1:
            random_mouse()
        elif choice == 2:
            canvas.config(bg=random_color())
        elif choice == 3:
            # shake window slightly
            new_x = random.randint(monitor.x, monitor.x + monitor.width - WINDOW_WIDTH)
            new_y = random.randint(monitor.y, monitor.y + monitor.height - WINDOW_HEIGHT)
            root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{new_x}+{new_y}")
        root.after(int(ACTION_DELAY*1000), chaos_actions)

    def move_window_randomly():
        while True:
            try:
                new_x = random.randint(monitor.x, monitor.x + monitor.width - WINDOW_WIDTH)
                new_y = random.randint(monitor.y, monitor.y + monitor.height - WINDOW_HEIGHT)
                root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{new_x}+{new_y}")
                time.sleep(0.1)
            except tk.TclError:
                break

    threading.Thread(target=move_window_randomly, daemon=True).start()
    update_balls()
    flash_bg()
    chaos_actions()
    root.mainloop()

def spawn_all_windows():
    monitors = get_monitors()
    while True:
        for monitor in monitors:
            threading.Thread(target=chaos_window, args=(monitor,), daemon=True).start()
        time.sleep(0.05)  # small delay to avoid CPU lock

print("This will attempt to crash your computer, Continue (Y/N)") 
choice = input() 
if choice == "Y": 
    spawn_all_windows() 
else: 
    print("Exiting...")
