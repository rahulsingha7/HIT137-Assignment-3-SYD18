import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import cv2


class FindDifferenceApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Find the Differences Game - HIT137 Assignment 3")
        self.root.geometry("1100x700")
        self.root.resizable(False, False)

        self.original_image = None
        self.modified_image = None

        self.original_photo = None
        self.modified_photo = None

        self.setup_gui()

    def setup_gui(self):
        title_label = tk.Label(
            self.root,
            text="Find the Differences Game",
            font=("Arial", 22, "bold")
        )
        title_label.pack(pady=10)

        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)

        load_button = tk.Button(
            button_frame,
            text="Load Image",
            font=("Arial", 12),
            width=15,
            command=self.load_image
        )
        load_button.grid(row=0, column=0, padx=10)

        reveal_button = tk.Button(
            button_frame,
            text="Reveal",
            font=("Arial", 12),
            width=15,
            state=tk.DISABLED
        )
        reveal_button.grid(row=0, column=1, padx=10)

        self.status_label = tk.Label(
            self.root,
            text="Please load an image to start.",
            font=("Arial", 12)
        )
        self.status_label.pack(pady=5)

        self.counter_label = tk.Label(
            self.root,
            text="Remaining: 0    Mistakes: 0 / 3",
            font=("Arial", 12, "bold")
        )
        self.counter_label.pack(pady=5)

        image_frame = tk.Frame(self.root)
        image_frame.pack(pady=20)

        left_frame = tk.Frame(image_frame)
        left_frame.grid(row=0, column=0, padx=20)

        right_frame = tk.Frame(image_frame)
        right_frame.grid(row=0, column=1, padx=20)

        original_text = tk.Label(
            left_frame,
            text="Original Image",
            font=("Arial", 14, "bold")
        )
        original_text.pack()

        modified_text = tk.Label(
            right_frame,
            text="Modified Image",
            font=("Arial", 14, "bold")
        )
        modified_text.pack()

        self.original_label = tk.Label(
            left_frame,
            width=500,
            height=400,
            bg="lightgray",
            text="Original image will appear here"
        )
        self.original_label.pack(pady=10)

        self.modified_label = tk.Label(
            right_frame,
            width=500,
            height=400,
            bg="lightgray",
            text="Modified image will appear here"
        )
        self.modified_label.pack(pady=10)

    def load_image(self):
        file_path = filedialog.askopenfilename(
            title="Select an image",
            filetypes=[
                ("Image Files", "*.jpg *.jpeg *.png *.bmp"),
                ("JPEG Files", "*.jpg *.jpeg"),
                ("PNG Files", "*.png"),
                ("BMP Files", "*.bmp")
            ]
        )

        if not file_path:
            return

        image = cv2.imread(file_path)

        if image is None:
            messagebox.showerror("Error", "Could not load the selected image.")
            return

        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        image = self.resize_image(image, max_width=500, max_height=400)

        self.original_image = image.copy()
        self.modified_image = image.copy()

        self.display_images()

        self.status_label.config(text="Image loaded successfully.")
        self.counter_label.config(text="Remaining: 5    Mistakes: 0 / 3")

    def resize_image(self, image, max_width, max_height):
        height, width = image.shape[:2]

        scale_width = max_width / width
        scale_height = max_height / height
        scale = min(scale_width, scale_height)

        new_width = int(width * scale)
        new_height = int(height * scale)

        resized_image = cv2.resize(image, (new_width, new_height))

        return resized_image

    def display_images(self):
        original_pil = Image.fromarray(self.original_image)
        modified_pil = Image.fromarray(self.modified_image)

        self.original_photo = ImageTk.PhotoImage(original_pil)
        self.modified_photo = ImageTk.PhotoImage(modified_pil)

        self.original_label.config(image=self.original_photo, text="")
        self.modified_label.config(image=self.modified_photo, text="")

    def run(self):
        self.root.mainloop()