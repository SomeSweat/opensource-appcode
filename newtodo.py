import json
import tkinter as tk
from tkinter import filedialog, simpledialog, messagebox
import customtkinter as ctk

# images/videos
try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except Exception:
    PIL_AVAILABLE = False

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Modern To-Do List (Enhanced)")
        self.root.geometry("640x420")
        self.tasks = []
        self.follow_cursor = tk.BooleanVar(value=False)
        self.bg_label = None
        self.bg_img = None

        self.header = ctk.CTkFrame(self.root, height=48)
        self.header.pack(fill="x", side="top")
        self.header.pack_propagate(False)

        # Header inner and controls
        header_inner = ctk.CTkFrame(self.header, corner_radius=0)
        header_inner.pack(fill="both", padx=8, pady=6)

        title = ctk.CTkLabel(header_inner, text="🗒️ Modern To-Do", anchor="w",
                              font=ctk.CTkFont(size=14, weight="bold"))
        title.pack(side="left", padx=(4, 8))

        follow_chk = ctk.CTkCheckBox(header_inner, text="Follow cursor",
                                      variable=self.follow_cursor,
                                      command=self._on_follow_toggle)
        follow_chk.pack(side="right", padx=6)

        import_btn = ctk.CTkButton(header_inner, text="Import Background", width=160,
                                   command=self.import_background)
        import_btn.pack(side="right", padx=6)

        self.main_frame = ctk.CTkFrame(self.root)
        self.main_frame.place(relx=0.5, rely=0.5, anchor="center")

        # Entry and add/edit buttons
        top_row = ctk.CTkFrame(self.main_frame)
        top_row.pack(padx=12, pady=(12, 6), fill="x")

        self.entry = ctk.CTkEntry(top_row, placeholder_text="Enter a task...", width=320)
        self.entry.pack(side="left", padx=(0, 8), expand=True, fill="x")

        add_btn = ctk.CTkButton(top_row, text="Add", command=self.add_task)
        add_btn.pack(side="left", padx=6)
        edit_btn = ctk.CTkButton(top_row, text="Edit", command=self.edit_task)
        edit_btn.pack(side="left", padx=6)

        # Listbox + scrollbar
        lb_frame = ctk.CTkFrame(self.main_frame)
        lb_frame.pack(padx=12, pady=6, fill="both", expand=True)

        self.listbox = tk.Listbox(lb_frame, width=50, height=12, bd=0, highlightthickness=0, activestyle="none")
        self.listbox.pack(side="left", fill="both", expand=True)
        sb = ctk.CTkScrollbar(lb_frame, command=self._on_scroll)
        sb.pack(side="right", fill="y")
        self.listbox.config(yscrollcommand=sb.set)

        # Buttons row
        btn_row = ctk.CTkFrame(self.main_frame)
        btn_row.pack(padx=12, pady=(6, 12), fill="x")

        remove_btn = ctk.CTkButton(btn_row, text="Remove", command=self.remove_task)
        remove_btn.pack(side="left", padx=6)
        toggle_btn = ctk.CTkButton(btn_row, text="Toggle Done", command=self.toggle_done)
        toggle_btn.pack(side="left", padx=6)
        clear_done_btn = ctk.CTkButton(btn_row, text="Clear Done", command=self.clear_done)
        clear_done_btn.pack(side="left", padx=6)

        save_btn = ctk.CTkButton(btn_row, text="Save", command=self.save_tasks)
        save_btn.pack(side="right", padx=6)
        load_btn = ctk.CTkButton(btn_row, text="Load", command=self.load_tasks)
        load_btn.pack(side="right", padx=6)

        # Bindings for dragging and edit with double click
        self.header.bind("<ButtonPress-1>", self.start_move)
        self.header.bind("<B1-Motion>", self.do_move)
        self.listbox.bind("<Double-Button-1>", lambda e: self.edit_task())
        self.root.bind("<Escape>", lambda e: self.root.quit())

        # For follow-cursor parallax
        self.root.bind("<Motion>", self._on_mouse_move)

        # position for the main frame
        self.main_frame.configure(width=580, height=340)
        self.root.after(50, self._center_main_frame)

    # UI helpers
    def _on_scroll(self, *args):
        self.listbox.yview(*args)

    def _center_main_frame(self):
        self.main_frame.place_configure(relx=0.5, rely=0.5, anchor="center")

    # follow-cursor toggle
    def _on_follow_toggle(self):
        if self.follow_cursor.get():
            print("Follow cursor enabled")
        else:
            print("Follow cursor disabled")

    # parallax mouse movement
    def _on_mouse_move(self, event):
        if not self.follow_cursor.get() or not self.bg_label or not self.bg_img:
            return
        w = self.root.winfo_width()
        h = self.root.winfo_height()
        offset_x = (event.x - w / 2) / (w / 2)
        offset_y = (event.y - h / 2) / (h / 2)
        intensity = 20
        shift_x = -offset_x * intensity
        shift_y = -offset_y * intensity
        current_x = self.bg_label.winfo_x()
        current_y = self.bg_label.winfo_y()
        new_x = current_x + (shift_x - current_x) * 0.1
        new_y = current_y + (shift_y - current_y) * 0.1
        self.bg_label.place(x=new_x, y=new_y)

    # task operations
    def view_tasks(self):
        self.listbox.delete(0, tk.END)
        for i, item in enumerate(self.tasks, start=1):
            prefix = "[✓] " if item.get("done") else ""
            self.listbox.insert(tk.END, f"{i}. {prefix}{item.get('text')}")

    def add_task(self):
        text = self.entry.get().strip()
        if not text:
            return
        self.tasks.append({"text": text, "done": False})
        self.entry.delete(0, tk.END)
        self.view_tasks()

    def remove_task(self):
        sel = self.listbox.curselection()
        if not sel:
            messagebox.showinfo("Remove", "Please select a task to remove.")
            return
        idx = sel[0]
        self.tasks.pop(idx)
        self.view_tasks()

    def edit_task(self):
        sel = self.listbox.curselection()
        if not sel:
            messagebox.showinfo("Edit", "Select a task to edit (double-click works too).")
            return
        idx = sel[0]
        current = self.tasks[idx]["text"]
        new = simpledialog.askstring("Edit task", "Edit the task:", initialvalue=current)
        if new is not None:
            self.tasks[idx]["text"] = new.strip()
            self.view_tasks()

    def toggle_done(self):
        sel = self.listbox.curselection()
        if not sel:
            messagebox.showinfo("Toggle Done", "Select a task to toggle.")
            return
        idx = sel[0]
        self.tasks[idx]["done"] = not self.tasks[idx].get("done", False)
        self.view_tasks()

    def clear_done(self):
        self.tasks = [t for t in self.tasks if not t.get("done")]
        self.view_tasks()

    # save/load
    def save_tasks(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON files","*.json")])
        if not file_path:
            return
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(self.tasks, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("Save", "Tasks saved successfully.")
        except Exception as e:
            messagebox.showerror("Save Error", str(e))

    def load_tasks(self):
        file_path = filedialog.askopenfilename(filetypes=[("JSON files","*.json")])
        if not file_path:
            return
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                self.tasks = json.load(f)
            self.view_tasks()
            messagebox.showinfo("Load", "Tasks loaded successfully.")
        except Exception as e:
            messagebox.showerror("Load Error", str(e))

    # background import
    def import_background(self):
        if not PIL_AVAILABLE:
            messagebox.showerror("Pillow missing", "Pillow is required to import background images.\nInstall with: pip install pillow")
            return
        file_path = filedialog.askopenfilename(title="Select Background Image",
                                               filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.gif")])
        if not file_path:
            return
        try:
            img = Image.open(file_path)
            w = self.root.winfo_width() or 640
            h = self.root.winfo_height() or 420
            img = img.resize((int(w * 1.1), int(h * 1.1)), Image.LANCZOS)
            self.bg_img = ImageTk.PhotoImage(img)
            if self.bg_label is None:
                self.bg_label = tk.Label(self.root, image=self.bg_img)
                self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
                self.bg_label.lower()
            else:
                self.bg_label.configure(image=self.bg_img)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load image: {e}")

    # dragging window by header
    def start_move(self, event):
        self._drag_x = event.x
        self._drag_y = event.y

    def do_move(self, event):
        x = self.root.winfo_x() + event.x - self._drag_x
        y = self.root.winfo_y() + event.y - self._drag_y
        try:
            self.root.geometry(f"+{x}+{y}")
        except Exception:
            pass


if __name__ == "__main__":
    root = ctk.CTk()
    app = TodoApp(root)
    root.mainloop()

