import tkinter as tk
from tkinter import ttk, messagebox, filedialog

class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"({self.x}, {self.y})"

class Line:
    def __init__(self, p1, p2):
        self.p1 = p1
        self.p2 = p2

    def intersection(self, line2):
        x1, y1 = self.p1.x, self.p1.y
        x2, y2 = self.p2.x, self.p2.y
        x3, y3 = line2.p1.x, line2.p1.y
        x4, y4 = line2.p2.x, line2.p2.y

        denom = (y4 - y3) * (x2 - x1) - (x4 - x3) * (y2 - y1)
        if denom == 0:
            return None

        ua = ((x4 - x3) * (y1 - y3) - (y4 - y3) * (x1 - x3)) / denom
        ub = ((x2 - x1) * (y1 - y3) - (y2 - y1) * (x1 - x3)) / denom

        if 0 <= ua <= 1 and 0 <= ub <= 1:
            x = x1 + ua * (x2 - x1)
            y = y1 + ua * (y2 - y1)
            return Point(x, y)
        return None

class Polygon:
    def __init__(self, points):
        self.points = points

    def get_edges(self):
        edges = []
        n = len(self.points)
        for i in range(n):
            edges.append(Line(self.points[i], self.points[(i + 1) % n]))
        return edges

    def is_convex(self):
        n = len(self.points)
        if n < 3:
            return False

        sign = None
        for i in range(n):
            p1 = self.points[i]
            p2 = self.points[(i + 1) % n]
            p3 = self.points[(i + 2) % n]

            cross = (p2.x - p1.x) * (p3.y - p2.y) - (p2.y - p1.y) * (p3.x - p2.x)

            if cross != 0:
                if sign is None:
                    sign = cross > 0
                elif (cross > 0) != sign:
                    return False
        return True

def inside(p, clip_edge):
    if clip_edge[0] == 'left':
        return p.x >= clip_edge[1]
    elif clip_edge[0] == 'right':
        return p.x <= clip_edge[1]
    elif clip_edge[0] == 'bottom':
        return p.y <= clip_edge[1]
    elif clip_edge[0] == 'top':
        return p.y >= clip_edge[1]
    return False

def compute_intersection(p1, p2, clip_edge):
    if clip_edge[0] == 'left':
        x = clip_edge[1]
        y = p1.y + (p2.y - p1.y) * (x - p1.x) / (p2.x - p1.x)
    elif clip_edge[0] == 'right':
        x = clip_edge[1]
        y = p1.y + (p2.y - p1.y) * (x - p1.x) / (p2.x - p1.x)
    elif clip_edge[0] == 'bottom':
        y = clip_edge[1]
        x = p1.x + (p2.x - p1.x) * (y - p1.y) / (p2.y - p1.y)
    elif clip_edge[0] == 'top':
        y = clip_edge[1]
        x = p1.x + (p2.x - p1.x) * (y - p1.y) / (p2.y - p1.y)
    return Point(x, y)

def sutherland_hodgman(subject_polygon, clip_window):
    output_polygon = subject_polygon.points.copy()

    xmin = min(p.x for p in clip_window.points)
    xmax = max(p.x for p in clip_window.points)
    ymin = min(p.y for p in clip_window.points)
    ymax = max(p.y for p in clip_window.points)

    clip_edges = [
        ('left', xmin),
        ('right', xmax),
        ('bottom', ymax),
        ('top', ymin)
    ]

    for clip_edge in clip_edges:
        input_polygon = output_polygon
        output_polygon = []

        if not input_polygon:
            break

        s = input_polygon[-1]
        for p in input_polygon:
            if inside(p, clip_edge):
                if not inside(s, clip_edge):
                    output_polygon.append(compute_intersection(s, p, clip_edge))
                output_polygon.append(p)
            elif inside(s, clip_edge):
                output_polygon.append(compute_intersection(s, p, clip_edge))
            s = p

    return Polygon(output_polygon)

def scanline_fill(polygon, color=(255, 0, 0), width=500, height=500):
    pixels = [[(255, 255, 255) for _ in range(width)] for _ in range(height)]

    edges = polygon.get_edges()

    ymin = min(p.y for p in polygon.points)
    ymax = max(p.y for p in polygon.points)

    aet = []

    for y in range(int(ymin), int(ymax) + 1):
        aet = [edge for edge in aet if edge['y_max'] > y]

        for edge in edges:
            p1, p2 = edge.p1, edge.p2
            if min(p1.y, p2.y) <= y < max(p1.y, p2.y):
                if p1.y > p2.y:
                    p1, p2 = p2, p1

                if p2.y != p1.y:
                    x = p1.x + (p2.x - p1.x) * (y - p1.y) / (p2.y - p1.y)
                else:
                    x = p1.x

                edge_exists = False
                for e in aet:
                    if e['edge'] == edge:
                        edge_exists = True
                        break

                if not edge_exists:
                    aet.append({
                        'edge': edge,
                        'x': x,
                        'y_max': max(p1.y, p2.y),
                        'dx': (p2.x - p1.x) / (p2.y - p1.y) if p2.y != p1.y else 0
                    })

        aet.sort(key=lambda e: e['x'])

        for i in range(0, len(aet), 2):
            if i + 1 < len(aet):
                x_start = int(aet[i]['x'])
                x_end = int(aet[i + 1]['x'])
                for x in range(x_start, x_end + 1):
                    if 0 <= x < width and 0 <= y < height:
                        pixels[y][x] = color

        for edge in aet:
            edge['x'] += edge['dx']

    return pixels

class PolygonClippingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Отсечение и закрашивание многоугольников")
        self.root.geometry("1200x700")

        self.subject_polygon = Polygon([
            Point(100, 100),
            Point(300, 150),
            Point(250, 300),
            Point(150, 250)
        ])

        self.clip_window = Polygon([
            Point(150, 150),
            Point(350, 150),
            Point(350, 350),
            Point(150, 350)
        ])

        self.result_polygon = None

        self.fill_color = (255, 0, 0)

        self.create_widgets()

        self.draw_all()

    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        control_frame = ttk.LabelFrame(main_frame, text="Управление", padding="10")
        control_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))

        ttk.Button(control_frame, text="Выполнить отсечение",
                   command=self.perform_clipping).grid(row=0, column=0, sticky=tk.W, pady=5)

        ttk.Button(control_frame, text="Залить результат",
                   command=self.fill_polygon).grid(row=1, column=0, sticky=tk.W, pady=5)

        ttk.Button(control_frame, text="Сохранить как PBM",
                   command=self.save_as_pbm).grid(row=2, column=0, sticky=tk.W, pady=5)

        ttk.Button(control_frame, text="Сохранить как PPM",
                   command=self.save_as_ppm).grid(row=3, column=0, sticky=tk.W, pady=5)

        ttk.Button(control_frame, text="Очистить всё",
                   command=self.clear_all).grid(row=4, column=0, sticky=tk.W, pady=5)

        info_frame = ttk.LabelFrame(control_frame, text="Информация", padding="5")
        info_frame.grid(row=5, column=0, sticky=(tk.W, tk.E), pady=10)

        self.info_label = ttk.Label(info_frame,
                                    text="Используйте мышь для изменения формы исходного\nмногоугольника и отсекающего окна",
                                    font=("Arial", 10))
        self.info_label.grid(row=0, column=0, sticky=tk.W)

        self.canvas = tk.Canvas(main_frame, width=800, height=600, bg="white")
        self.canvas.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))

        self.canvas.bind("<Button-1>", self.canvas_click)
        self.canvas.bind("<B1-Motion>", self.canvas_drag)
        self.canvas.bind("<ButtonRelease-1>", self.canvas_release)

        self.dragging = None
        self.dragging_point = None

    def clear_all(self):
        self.subject_polygon = Polygon([
            Point(100, 100),
            Point(300, 150),
            Point(250, 300),
            Point(150, 250)
        ])

        self.clip_window = Polygon([
            Point(150, 150),
            Point(350, 150),
            Point(350, 350),
            Point(150, 350)
        ])

        self.result_polygon = None
        self.draw_all()
        self.update_info("Используйте мышь для изменения формы исходного многоугольника и отсекающего окна")

    def perform_clipping(self):
        if not self.clip_window.is_convex():
            messagebox.showerror("Ошибка", "Отсекающее окно должно быть выпуклым!")
            return

        self.result_polygon = sutherland_hodgman(self.subject_polygon, self.clip_window)
        self.draw_all()

    def fill_polygon(self):
        if self.result_polygon and len(self.result_polygon.points) > 0:
            filled_pixels = scanline_fill(self.result_polygon, self.fill_color, 800, 600)

            for y in range(600):
                for x in range(800):
                    if filled_pixels[y][x] != (255, 255, 255):
                        self.canvas.create_rectangle(x, y, x + 1, y + 1,
                                                     fill=self.rgb_to_hex(filled_pixels[y][x]),
                                                     outline="")
        else:
            messagebox.showwarning("Предупреждение", "Сначала выполните отсечение!")

    def save_as_pbm(self):
        if not self.result_polygon:
            messagebox.showwarning("Предупреждение", "Сначала выполните отсечение!")
            return

        width, height = 800, 600

        file_path = filedialog.asksaveasfilename(
            defaultextension=".pbm",
            filetypes=[("PBM files", "*.pbm"), ("All files", "*.*")]
        )

        if file_path:
            filled_pixels = scanline_fill(self.result_polygon, self.fill_color, width, height)

            with open(file_path, 'w') as f:
                f.write("P1\n")
                f.write(f"{width} {height}\n")

                for y in range(height):
                    row = ""
                    for x in range(width):
                        r, g, b = filled_pixels[y][x]
                        if r == 0 and g == 0 and b == 0:
                            row += "1 "
                        else:
                            row += "0 "
                    f.write(row.strip() + "\n")

            self.update_info(f"Сохранено как PBM: {file_path}")

    def save_as_ppm(self):
        if not self.result_polygon:
            messagebox.showwarning("Предупреждение", "Сначала выполните отсечение!")
            return

        width, height = 800, 600

        file_path = filedialog.asksaveasfilename(
            defaultextension=".ppm",
            filetypes=[("PPM files", "*.ppm"), ("All files", "*.*")]
        )

        if file_path:
            filled_pixels = scanline_fill(self.result_polygon, self.fill_color, width, height)

            with open(file_path, 'w') as f:
                f.write("P3\n")
                f.write(f"{width} {height}\n")
                f.write("255\n")

                for y in range(height):
                    for x in range(width):
                        r, g, b = filled_pixels[y][x]
                        f.write(f"{r} {g} {b} ")
                    f.write("\n")

            self.update_info(f"Сохранено как PPM: {file_path}")

    def canvas_click(self, event):
        x, y = event.x, event.y

        for i, point in enumerate(self.subject_polygon.points):
            if abs(point.x - x) < 10 and abs(point.y - y) < 10:
                self.dragging = "subject"
                self.dragging_point = i
                return

        for i, point in enumerate(self.clip_window.points):
            if abs(point.x - x) < 10 and abs(point.y - y) < 10:
                self.dragging = "clip"
                self.dragging_point = i
                return

        self.subject_polygon.points.append(Point(x, y))
        self.result_polygon = None
        self.draw_all()

    def canvas_drag(self, event):
        if self.dragging and self.dragging_point is not None:
            x, y = event.x, event.y

            if self.dragging == "subject":
                self.subject_polygon.points[self.dragging_point] = Point(x, y)
            elif self.dragging == "clip":
                self.clip_window.points[self.dragging_point] = Point(x, y)

            self.result_polygon = None
            self.draw_all()

    def canvas_release(self, event):
        self.dragging = None
        self.dragging_point = None

    def draw_all(self):
        self.canvas.delete("all")

        self.draw_polygon(self.clip_window, "blue", "Отсекающее окно")

        self.draw_polygon(self.subject_polygon, "green", "Исходный многоугольник")

        if self.result_polygon and len(self.result_polygon.points) > 0:
            self.draw_polygon(self.result_polygon, "red", "Результат отсечения", fill=False)

    def draw_polygon(self, polygon, color, label, fill=True):
        points = polygon.points
        n = len(points)

        if n < 2:
            return

        if fill and n >= 3:
            canvas_points = []
            for p in points:
                canvas_points.extend([p.x, p.y])
            self.canvas.create_polygon(canvas_points, fill="", outline=color, width=2)

        for i in range(n):
            p1 = points[i]
            p2 = points[(i + 1) % n]
            self.canvas.create_line(p1.x, p1.y, p2.x, p2.y, fill=color, width=2)

        for i, p in enumerate(points):
            self.canvas.create_oval(p.x - 5, p.y - 5, p.x + 5, p.y + 5, fill=color)

        if n >= 3:
            centroid_x = sum(p.x for p in points) / n
            centroid_y = sum(p.y for p in points) / n
            self.canvas.create_text(centroid_x, centroid_y, text=label, fill=color,
                                    font=("Arial", 10, "bold"))

    def update_info(self, message):
        self.info_label.config(text=message)

    def rgb_to_hex(self, rgb):
        return f'#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}'

if __name__ == "__main__":
    root = tk.Tk()
    app = PolygonClippingApp(root)
    root.mainloop()