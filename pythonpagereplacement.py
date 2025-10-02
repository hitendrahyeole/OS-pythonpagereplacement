import tkinter as tk

def fifo(pages, frames):
    mem, steps, pos = [], [], 0
    for p in pages:
        if p not in mem:
            if len(mem) < frames: mem.append(p)
            else: mem[pos], pos = p, (pos+1)%frames
            steps.append((p, mem.copy(), "❌ FAULT"))
        else: steps.append((p, mem.copy(), "✅ HIT"))
    return steps

def lru(pages, frames):
    mem, steps = [], []
    for i, p in enumerate(pages):
        if p not in mem:
            if len(mem) < frames: mem.append(p)
            else:
                last_used = {m: next((j for j in range(i-1,-1,-1) if pages[j]==m), -1) for m in mem}
                mem[mem.index(min(last_used, key=last_used.get))] = p
            steps.append((p, mem.copy(), "❌ FAULT"))
        else: steps.append((p, mem.copy(), "✅ HIT"))
    return steps

def optimal(pages, frames):
    mem, steps = [], []
    for i, p in enumerate(pages):
        if p not in mem:
            if len(mem) < frames: mem.append(p)
            else:
                future = pages[i+1:]
                replace = max(mem, key=lambda m: future.index(m) if m in future else 9999)
                mem[mem.index(replace)] = p
            steps.append((p, mem.copy(), "❌ FAULT"))
        else: steps.append((p, mem.copy(), "✅ HIT"))
    return steps

def simulate():
    try:
        frames = int(entry_frames.get())
        pages = list(map(int, entry_pages.get().split()))
    except:
        output.delete("1.0", tk.END); output.insert(tk.END,"Enter valid inputs!\n"); return
    output.delete("1.0", tk.END)

    step_delay, gap = 600, 1200
    algos = [("FIFO", fifo), ("LRU", lru), ("Optimal", optimal)]

    def show(name, steps, start):
        output.insert(tk.END,f"{name}:\n")
        def step(i=0):
            if i<len(steps):
                p, mem, st = steps[i]
                output.insert(tk.END,f"{p:<10} | {'|'.join(map(str,mem)):<20} | {st}\n")
                root.after(step_delay, step, i+1)
            else: output.insert(tk.END,"\n")
        root.after(start, step)

    for i,(n,a) in enumerate(algos):
        show(n, a(pages,frames), i*(len(pages)*step_delay+gap))

root=tk.Tk(); root.title("Page Replacement Visualizer")
tk.Label(root,text="Frames:").pack(); entry_frames=tk.Entry(root); entry_frames.pack()
tk.Label(root,text="Pages:").pack(); entry_pages=tk.Entry(root); entry_pages.pack()
tk.Button(root,text="Run",command=simulate).pack()
output=tk.Text(root,height=25,width=60); output.pack()
root.mainloop()
