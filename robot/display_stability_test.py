import tkinter as tk
from PIL import Image, ImageTk, ImageDraw

root = tk.Tk()
root.title("AI Ultimate 2.0 - Display Test")

label = tk.Label(root)
label.pack()

count = 0
photo = None

def update_image():
    global count, photo

    image = Image.new("RGB", (640, 480), (25, 40, 60))
    draw = ImageDraw.Draw(image)

    draw.rectangle((100, 100, 400, 350), outline="lime", width=5)
    draw.text((120, 120), f"DISPLAY TEST {count}", fill="white")

    photo = ImageTk.PhotoImage(image)
    label.configure(image=photo)

    count += 1

    if count % 50 == 0:
        print(f"[DISPLAY] {count}/300 updates")

    if count < 300:
        root.after(30, update_image)
    else:
        print("[SUCCESS] All 300 display updates completed")
        root.after(1000, root.destroy)

root.after(100, update_image)
root.mainloop()

print("[SUCCESS] Display closed safely")
