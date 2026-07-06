import tkinter as tk
from time import strftime
def update_time():
    current_time = strftime('%I:%M:%S %p')
    clock_label.config(text=current_time)
    clock_label.after(1000, update_time)
root = tk.Tk()
root.title("Python Digital Clock")
clock_label = tk.Label(
    root, 
    font=('calibri', 50, 'bold'), 
    background='black', 
    foreground='cyan'
)
clock_label.pack(anchor='center', padx=20, pady=20)
update_time()
root.mainloop()
