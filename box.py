import os
import tkinter as tk
from PIL import Image, ImageTk

# -------------------------
# Klasör yolları
# -------------------------
image_dir = "top/images"
label_dir = "top/labels"
images = sorted(os.listdir(image_dir))
img_id = 0

# Global değişkenler
boxes = []
current_box = None
frame_pil = None
frame_img = None

scale = 1.0
zoom_step = 0.1
min_scale = 0.3
max_scale = 3.0

# -------------------------
# Tkinter setup
# -------------------------
root = tk.Tk()
root.title("Top Annotator Pro 😎")

canvas = tk.Canvas(root)
canvas.pack()

info_label = tk.Label(root, text="")
info_label.pack()

# 🔘 Kontrol butonları
control_frame = tk.Frame(root)
control_frame.pack(pady=5)

next_btn = tk.Button(control_frame, text="İleri (Kaydetmeden)", command=lambda: next_image())
next_btn.pack(side=tk.LEFT, padx=5)

save_btn = tk.Button(control_frame, text="Kaydet + İleri (Enter)", command=lambda: save_boxes())
save_btn.pack(side=tk.LEFT, padx=5)

# -------------------------
# Mouse callbacks
# -------------------------
def on_button_press(event):
    global current_box, boxes
    if frame_pil is None:
        return
    current_box = (event.x, event.y, event.x, event.y)
    boxes.append(current_box)

def on_move_press(event):
    global current_box, boxes
    if current_box:
        boxes[-1] = (current_box[0], current_box[1], event.x, event.y)
        redraw()

def redraw():
    canvas.delete("all")
    canvas.create_image(0, 0, anchor=tk.NW, image=frame_img)

    for box in boxes:
        x1, y1, x2, y2 = box
        canvas.create_rectangle(x1, y1, x2, y2, outline="green", width=2)

canvas.bind("<ButtonPress-1>", on_button_press)
canvas.bind("<B1-Motion>", on_move_press)

# -------------------------
# Zoom
# -------------------------
def zoom(event):
    global scale
    if event.delta > 0:
        scale = min(max_scale, scale + zoom_step)
    else:
        scale = max(min_scale, scale - zoom_step)
    update_image()

canvas.bind("<MouseWheel>", zoom)

# -------------------------
# Görsel göster
# -------------------------
def show_image(index):
    global frame_pil, boxes, scale
    img_path = os.path.join(image_dir, images[index])
    frame_pil = Image.open(img_path)
    boxes = []
    scale = 1.0
    update_image()
    update_info()

def update_image():
    global frame_img
    if frame_pil is None:
        return

    w, h = frame_pil.size
    new_w = int(w * scale)
    new_h = int(h * scale)

    resized = frame_pil.resize((new_w, new_h))
    frame_img = ImageTk.PhotoImage(resized)

    canvas.config(width=new_w, height=new_h)
    redraw()

def update_info():
    info_label.config(text=f"Görsel {img_id+1} / {len(images)}")

# -------------------------
# Kaydet
# -------------------------
def save_boxes(event=None):
    global img_id
    if frame_pil is None:
        return

    w, h = frame_pil.size
    base = os.path.splitext(images[img_id])[0]
    label_path = os.path.join(label_dir, f"{base}.txt")

    with open(label_path, "w") as f:
        for box in boxes:
            x1, y1, x2, y2 = box

            # Zoom geri ölçekleme
            x1 /= scale
            x2 /= scale
            y1 /= scale
            y2 /= scale

            x_center = ((x1 + x2)/2)/w
            y_center = ((y1 + y2)/2)/h
            width = abs(x2 - x1)/w
            height = abs(y2 - y1)/h

            f.write(f"0 {x_center} {y_center} {width} {height}\n")

    print(f"[{img_id}] Kaydedildi!")
    next_image()

# -------------------------
# İleri
# -------------------------
def next_image(event=None):
    global img_id
    img_id += 1
    if img_id >= len(images):
        print("Tüm görseller bitti.")
        root.quit()
        return
    show_image(img_id)

# ESC → çıkış
def quit_app(event=None):
    root.quit()

# -------------------------
# Kısayollar
# -------------------------
root.bind("<Return>", save_boxes)
root.bind("<space>", next_image)
root.bind("<Escape>", quit_app)

# -------------------------
# Başlat
# -------------------------
show_image(img_id)
root.mainloop()
