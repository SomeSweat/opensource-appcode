import qrcode
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk

def generate_qr():
    text = entry_text.get()
    if not text.strip():
        messagebox.showerror("Error", "Please enter some text or a URL.")
        return
    
    # Ask where to save the file
    file_path = filedialog.asksaveasfilename(
        defaultextension=".png",
        filetypes=[("PNG files", "*.png")],
        title="Save QR Code as..."
    )
    if not file_path:
        return  # User canceled
    
    # Generate QR Code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )
    qr.add_data(text)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(file_path)

    # Show QR Code in the app
    img_display = Image.open(file_path)
    img_display.thumbnail((250, 250))
    qr_img = ImageTk.PhotoImage(img_display)
    label_qr.config(image=qr_img)
    label_qr.image = qr_img

    messagebox.showinfo("Success", f"QR code saved as:\n{file_path}")

# ---- GUI setup ----
root = tk.Tk()
root.title("QR Code Generator")
root.geometry("400x500")
root.resizable(False, False)
root.config(bg="#f2f2f2")

title_label = tk.Label(root, text="QR Code Generator", font=("Arial", 18, "bold"), bg="#f2f2f2")
title_label.pack(pady=20)

entry_text = tk.Entry(root, font=("Arial", 14), width=30, justify="center")
entry_text.pack(pady=10)
entry_text.insert(0, "Enter text or URL...")

generate_btn = tk.Button(root, text="Generate QR Code", font=("Arial", 12, "bold"),
                         bg="#4CAF50", fg="white", command=generate_qr)
generate_btn.pack(pady=20)

label_qr = tk.Label(root, bg="#f2f2f2")
label_qr.pack(pady=20)

root.mainloop()
