import tkinter as tk
from tkinter import ttk, messagebox

# ---------------- PAGE REPLACEMENT ALGORITHMS ----------------

def fifo(pages, frames):
    memory, steps, pointer = [], [], 0
    hits, faults = 0, 0
    for page in pages:
        if page not in memory:
            if len(memory) < frames:
                memory.append(page)
            else:
                memory[pointer] = page
                pointer = (pointer + 1) % frames
            faults += 1
            steps.append((page, memory.copy(), "FAULT"))
        else:
            hits += 1
            steps.append((page, memory.copy(), "HIT"))
    return steps, hits, faults

def lru(pages, frames):
    memory, steps, hits, faults = [], [], 0, 0
    for i, page in enumerate(pages):
        if page not in memory:
            if len(memory) < frames:
                memory.append(page)
            else:
                last_used = {
                    m: next((j for j in range(i - 1, -1, -1) if pages[j] == m), -1)
                    for m in memory
                }
                lru_page = min(last_used, key=last_used.get)
                memory[memory.index(lru_page)] = page
            faults += 1
            steps.append((page, memory.copy(), "FAULT"))
        else:
            hits += 1
            steps.append((page, memory.copy(), "HIT"))
    return steps, hits, faults

def optimal(pages, frames):
    memory, steps, hits, faults = [], [], 0, 0
    for i, page in enumerate(pages):
        if page not in memory:
            if len(memory) < frames:
                memory.append(page)
            else:
                future = pages[i + 1:]
                replace = max(memory, key=lambda m: future.index(m) if m in future else 9999)
                memory[memory.index(replace)] = page
            faults += 1
            steps.append((page, memory.copy(), "FAULT"))
        else:
            hits += 1
            steps.append((page, memory.copy(), "HIT"))
    return steps, hits, faults


# ---------------- GUI SIMULATOR ----------------

class PageVisualizer:
    def __init__(self, root):
        self.root = root
        self.root.title("⚙️ Page Replacement Visualizer")
        self.root.geometry("1100x950")  
        self.root.configure(bg="#f5fff5")

        # Title
        tk.Label(root, text="Page Replacement Algorithm Visualizer",
                 font=("Helvetica", 22, "bold"), fg="#1b5e20", bg="#f5fff5").pack(pady=15)

        # Input Frame
        frm = tk.Frame(root, bg="#f5fff5")
        frm.pack(pady=5)
        tk.Label(frm, text="Frames:", bg="#f5fff5", font=("Arial", 12)).grid(row=0, column=0, padx=5)
        self.frames_entry = ttk.Entry(frm, width=6)
        self.frames_entry.grid(row=0, column=1, padx=5)

        tk.Label(frm, text="Pages (space-separated):", bg="#f5fff5", font=("Arial", 12)).grid(row=0, column=2, padx=5)
        self.pages_entry = ttk.Entry(frm, width=50)
        self.pages_entry.grid(row=0, column=3, padx=5)

        ttk.Button(frm, text="▶ Run Simulation", command=self.run).grid(row=0, column=4, padx=10)

        # Canvas for visualization
        self.canvas = tk.Canvas(root, width=1020, height=750, bg="white", highlightbackground="#aaa")
        self.canvas.pack(pady=20)

        self.status_label = tk.Label(root, text="", font=("Arial", 14, "bold"), fg="#2e7d32", bg="#f5fff5")
        self.status_label.pack()

    # ---------------- MAIN RUN FUNCTION ----------------
    def run(self):
        try:
            frames = int(self.frames_entry.get())
            pages = list(map(int, self.pages_entry.get().split()))
        except:
            messagebox.showerror("Input Error", "Please enter valid frame count and page numbers.")
            return

        self.canvas.delete("all")
        self.status_label.config(text="Running simulation...")

        # Algorithms to simulate
        algos = [("FIFO", fifo), ("LRU", lru), ("Optimal", optimal)]
        y_start, gap_y = 60, 180  # Reduced vertical gap between algorithms
        step_delay = 600          
        gap_delay = 800

        for i, (name, func) in enumerate(algos):
            steps, hits, faults = func(pages, frames)
            start_time = i * (len(steps) * step_delay + gap_delay)
            self.visualize(name, steps, hits, faults, y_start + i * gap_y, frames, step_delay, start_time)

    # ---------------- VISUALIZATION FUNCTION ----------------
    def visualize(self, name, steps, hits, faults, y_start, frames, delay, start_delay):
        self.canvas.create_text(80, y_start - 40, text=f"{name} Algorithm",
                                font=("Arial", 17, "bold"), fill="#1565c0", anchor="w")

        rect_w, rect_h, x_start = 90, 55, 180
        rects, texts = [], []

        # Draw frame boxes
        for i in range(frames):
            r = self.canvas.create_rectangle(
                x_start + i * (rect_w + 12), y_start,
                x_start + i * (rect_w + 12) + rect_w, y_start + rect_h,
                fill="#f1f8e9", outline="#558b2f", width=2)
            rects.append(r)
            t = self.canvas.create_text(
                x_start + i * (rect_w + 12) + rect_w / 2, y_start + rect_h / 2,
                text="", font=("Arial", 14, "bold"))
            texts.append(t)

        # Step text
        step_text = self.canvas.create_text(
            850, y_start + 25, text="", font=("Arial", 13, "bold"), fill="#2e7d32"
        )

        # Running totals
        running_text = self.canvas.create_text(
            200, y_start + 80,
            text=f"Hits: 0   |   Faults: 0",
            font=("Arial", 13, "bold"), fill="#1b5e20", anchor="w"
        )

        def step_anim(i=0, current_hits=0, current_faults=0):
            if i < len(steps):
                page, memory, status = steps[i]

                # Update boxes
                for j in range(frames):
                    val = memory[j] if j < len(memory) else ""
                    self.canvas.itemconfig(texts[j], text=str(val))

                # Reset colors
                for r in rects:
                    self.canvas.itemconfig(r, fill="#f1f8e9")

                # Highlight last change
                if status == "FAULT":
                    for j in range(len(memory)):
                        if memory[j] == page:
                            self.canvas.itemconfig(rects[j], fill="#ffcdd2")
                    current_faults += 1
                else:
                    for j in range(len(memory)):
                        if memory[j] == page:
                            self.canvas.itemconfig(rects[j], fill="#c8e6c9")
                    current_hits += 1

                # Update step and running totals
                self.canvas.itemconfig(step_text, text=f"Page {page} → {status}")
                self.canvas.itemconfig(running_text, text=f"Hits: {current_hits}   |   Faults: {current_faults}")

                self.root.after(delay, step_anim, i + 1, current_hits, current_faults)
            else:
                # Final totals
                self.canvas.itemconfig(running_text, text=f"Total Hits: {hits}   |   Total Faults: {faults}")

        self.root.after(start_delay, step_anim)


# ---------------- MAIN PROGRAM ----------------
if __name__ == "__main__":
    root = tk.Tk()
    app = PageVisualizer(root)
    root.mainloop()
