import math
import time
import tkinter as tk


class AnalogClock:
    def __init__(self, root):
        self.root = root
        self.root.title("Analog Clock")
        self.canvas = tk.Canvas(root, width=400, height=400, bg="white")
        self.canvas.pack()
        self.update_clock()

    def draw_clock(self, hour, minute, second):
        self.canvas.delete("all")
        center_x = 200
        center_y = 200
        radius = 150

        self.canvas.create_oval(
            center_x - radius,
            center_y - radius,
            center_x + radius,
            center_y + radius,
            width=3,
        )

        for tick in range(60):
            angle = math.radians(90 - tick * 6)
            x1 = center_x + (radius - 20) * math.cos(angle)
            y1 = center_y - (radius - 20) * math.sin(angle)
            x2 = center_x + radius * math.cos(angle)
            y2 = center_y - radius * math.sin(angle)
            if tick % 5 == 0:
                self.canvas.create_line(x1, y1, x2, y2, width=3)
            else:
                self.canvas.create_line(x1, y1, x2, y2, width=1)

        for hour_mark in range(12):
            angle = math.radians(90 - hour_mark * 30)
            number_radius = radius - 40
            x = center_x + number_radius * math.cos(angle)
            y = center_y - number_radius * math.sin(angle)
            number = 12 if hour_mark == 0 else hour_mark
            self.canvas.create_text(x, y, text=str(number), font=("Arial", 14, "bold"))

        self.canvas.create_oval(center_x - 8, center_y - 8, center_x + 8, center_y + 8, fill="black")
        self.draw_hand(center_x, center_y, 110, hour, "black", 8)
        self.draw_hand(center_x, center_y, 140, minute, "black", 5)
        self.draw_hand(center_x, center_y, 160, second, "red", 2)

    def draw_hand(self, center_x, center_y, length, angle, color, width):
        angle_in_radians = math.radians(90 - angle)
        x = center_x + length * math.cos(angle_in_radians)
        y = center_y - length * math.sin(angle_in_radians)
        self.canvas.create_line(center_x, center_y, x, y, fill=color, width=width)

    def update_clock(self):
        now = time.localtime()
        hour_angle = (now.tm_hour % 12) * 30 + now.tm_min / 2
        minute_angle = now.tm_min * 6
        second_angle = now.tm_sec * 6
        self.draw_clock(hour_angle, minute_angle, second_angle)
        self.root.after(1000, self.update_clock)


if __name__ == "__main__":
    root = tk.Tk()
    AnalogClock(root)
    root.mainloop()


