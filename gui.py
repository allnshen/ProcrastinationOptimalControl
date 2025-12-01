import tkinter as tk
from tkinter import ttk, messagebox
import time
import random
import csv
import os

EXPERIMENT_DURATION_SEC = 15 * 60 
CALIBRATION_PROBLEMS = 5

REWARD_B_CLICK = 1        
EST_CLICKS_PER_SEC = 4    
PREMIUM_MULTIPLIER = 1.3  

class FinalExperiment:
    def __init__(self, root):
        self.root = root
        self.root.title("Cognitive Control Experiment")
        self.root.geometry("700x600")
        
        self.participant_id = int(time.time())
        self.data_log = []
        self.score = 0.0
        
        self.is_running = False
        self.start_time = None
        self.current_task = "None"
        
        self.baseline_time = 0      
        self.math_base_value = 0    
        self.current_problem = (0, 0)
        self.problem_start_time = 0
        
        self._show_calibration_intro()

    def _show_calibration_intro(self):
        self._clear_window()
        frame = tk.Frame(self.root, pady=20, padx=20)
        frame.pack(expand=True)
        
        tk.Label(frame, text="PHASE 1: CALIBRATION", font=("Arial", 18, "bold")).pack(pady=10)
        tk.Label(frame, text=f"Solve {CALIBRATION_PROBLEMS} problems as fast as possible.", font=("Arial", 12)).pack()
        tk.Label(frame, text="(This establishes your baseline speed)", fg="gray").pack(pady=5)
        
        tk.Button(frame, text="BEGIN CALIBRATION", command=self._start_calibration, bg="#4CAF50", fg="white", font=("Arial", 12)).pack(pady=20)

    def _start_calibration(self):
        self.calib_times = []
        self.calib_count = 0
        self._setup_calib_ui()
        self._next_calib_problem()

    def _setup_calib_ui(self):
        self._clear_window()
        frame = tk.Frame(self.root, pady=40)
        frame.pack(expand=True)
        
        self.lbl_calib_prog = tk.Label(frame, text="")
        self.lbl_calib_prog.pack()
        
        self.lbl_calib_prob = tk.Label(frame, text="...", font=("Arial", 30, "bold"))
        self.lbl_calib_prob.pack(pady=20)
        
        self.ent_calib = tk.Entry(frame, font=("Arial", 16), justify='center')
        self.ent_calib.pack(pady=10)
        self.ent_calib.bind('<Return>', self._check_calib)
        self.ent_calib.focus()

    def _next_calib_problem(self):
        if self.calib_count >= CALIBRATION_PROBLEMS:
            self._finalize_calibration()
            return
            
        self.calib_count += 1
        self.lbl_calib_prog.config(text=f"Problem {self.calib_count} / {CALIBRATION_PROBLEMS}")
        
        a, b = random.randint(10, 99), random.randint(10, 99)
        self.current_problem = (a, b)
        self.lbl_calib_prob.config(text=f"{a} + {b}")
        self.ent_calib.delete(0, tk.END)
        self.problem_start_time = time.time()

    def _check_calib(self, event):
        try:
            ans = int(self.ent_calib.get())
        except ValueError: return

        if ans == sum(self.current_problem):
            duration = time.time() - self.problem_start_time
            self.calib_times.append(duration)
            self._next_calib_problem()
        else:
            self.ent_calib.delete(0, tk.END) 

    def _finalize_calibration(self):
        self.baseline_time = sum(self.calib_times) / len(self.calib_times)
        
        opportunity_cost = self.baseline_time * EST_CLICKS_PER_SEC * REWARD_B_CLICK
        self.math_base_value = int(opportunity_cost * PREMIUM_MULTIPLIER)
        
        self._show_instructions()

    def _show_instructions(self):
        self._clear_window()
        frame = tk.Frame(self.root, pady=20, padx=40)
        frame.pack(expand=True, fill='both')
        
        tk.Label(frame, text="INSTRUCTIONS", font=("Arial", 20, "bold")).pack(pady=(0, 20))
        
        instr_text = (
            "You have 15 minutes to maximize your total score.\n\n"
            "You can switch between two tasks at any time using the TABS above:\n\n"
            "---------------------------------------------------\n"
            "TASK A: MATH\n"
            f"• Base Value: ~{self.math_base_value} points per problem.\n"
            "• CRITICAL: Points depend on your SPEED.\n"
            "  - Maintain your baseline speed to earn full points.\n"
            "  - If you slow down, you earn FEWER points.\n\n"
            "TASK B: CLICKING\n"
            f"• Earn {REWARD_B_CLICK} point per click.\n"
            "• This reward is constant and does not change.\n"
            "---------------------------------------------------\n\n"
            "Strategy: You are free to switch tasks whenever you choose."
        )
        
        lbl = tk.Label(frame, text=instr_text, justify=tk.LEFT, font=("Arial", 11), padx=10, pady=10, relief=tk.RIDGE, bg="#f0f0f0")
        lbl.pack(fill=tk.BOTH, pady=10)
        
        tk.Button(frame, text="I UNDERSTAND - START EXPERIMENT", command=self._setup_experiment_ui, bg="blue", fg="white", font=("Arial", 12, "bold")).pack(pady=20)

    def _setup_experiment_ui(self):
        self._clear_window()
        
        top_frame = tk.Frame(self.root, pady=10, relief=tk.RIDGE, bd=2)
        top_frame.pack(fill=tk.X)
        
        self.lbl_time = tk.Label(top_frame, text="15:00", font=("Arial", 14))
        self.lbl_time.pack(side=tk.LEFT, padx=20)
        
        self.lbl_score = tk.Label(top_frame, text="Score: 0", font=("Arial", 14, "bold"), fg="blue")
        self.lbl_score.pack(side=tk.RIGHT, padx=20)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(expand=True, fill='both', padx=10, pady=10)
        self.notebook.bind("<<NotebookTabChanged>>", self._on_switch)

        self.frame_math = tk.Frame(self.notebook)
        self.notebook.add(self.frame_math, text="Task A: Math")
        
        tk.Label(self.frame_math, text=f"Baseline Target: {self.baseline_time:.2f}s", fg="gray").pack(pady=5)
        
        self.lbl_main_prob = tk.Label(self.frame_math, text="Press Start", font=("Arial", 30, "bold"))
        self.lbl_main_prob.pack(pady=20)
        
        self.ent_main = tk.Entry(self.frame_math, font=("Arial", 16), justify='center', state='disabled')
        self.ent_main.pack(pady=10)
        self.ent_main.bind('<Return>', self._check_main_math)
        
        self.lbl_feedback = tk.Label(self.frame_math, text="", font=("Arial", 11, "bold"))
        self.lbl_feedback.pack(pady=10)

        self.frame_click = tk.Frame(self.notebook)
        self.notebook.add(self.frame_click, text="Task B: Clicking")
        
        tk.Label(self.frame_click, text=f"Click button to earn {REWARD_B_CLICK} point.", pady=20).pack()
        self.btn_click = tk.Button(self.frame_click, text="CLICK ME", command=self._do_click, state='disabled', height=4, width=20, bg="#dddddd")
        self.btn_click.pack()

        self.btn_start = tk.Button(self.root, text="BEGIN 15 MIN TIMER", command=self._start_experiment, bg="green", fg="white", font=("Arial", 12))
        self.btn_start.pack(pady=10)

    def _start_experiment(self):
        self.is_running = True
        self.start_time = time.time()
        self.btn_start.config(state='disabled')
        self.ent_main.config(state='normal')
        self.btn_click.config(state='normal')
        
        self._new_math_problem()
        self.ent_main.focus()
        self._update_loop() 

    def _update_loop(self):
        if not self.is_running: return
        
        elapsed = time.time() - self.start_time
        remaining = EXPERIMENT_DURATION_SEC - elapsed
        
        if remaining <= 0:
            self._end_experiment()
            return
        
        mins, secs = divmod(int(remaining), 60)
        self.lbl_time.config(text=f"{mins:02}:{secs:02}")
        
        u_t = 1 if "Task A" in self.notebook.tab(self.notebook.select(), "text") else 0
        self.data_log.append({
            'type': 'state',
            'time': round(elapsed, 2),
            'u_t': u_t,
            'score': round(self.score, 2),
            'duration': '', 'efficiency': '', 'reward': ''
        })
        
        self.root.after(100, self._update_loop)

    def _new_math_problem(self):
        a, b = random.randint(10, 99), random.randint(10, 99)
        self.current_problem = (a, b)
        self.lbl_main_prob.config(text=f"{a} + {b}")
        self.ent_main.delete(0, tk.END)
        self.problem_start_time = time.time()

    def _check_main_math(self, event):
        if not self.is_running: return
        try:
            ans = int(self.ent_main.get())
        except ValueError: return

        if ans == sum(self.current_problem):
            duration = time.time() - self.problem_start_time
            
            efficiency = self.baseline_time / duration
            efficiency = min(efficiency, 1.5)
            
            points_earned = int(self.math_base_value * efficiency)
            
            self.score += points_earned
            self.lbl_score.config(text=f"Score: {int(self.score)}")
            
            color = "green" if efficiency >= 0.9 else "orange" if efficiency >= 0.6 else "red"
            self.lbl_feedback.config(text=f"+{points_earned} pts ({duration:.2f}s)", fg=color)
            
            elapsed_exp = time.time() - self.start_time
            self.data_log.append({
                'type': 'solve',
                'time': round(elapsed_exp, 2),
                'u_t': 1,
                'score': round(self.score, 2),
                'duration': round(duration, 3),
                'efficiency': round(efficiency, 3),
                'reward': points_earned
            })
            
            self._new_math_problem()
        else:
            self.lbl_feedback.config(text="Incorrect", fg="red")
            self.ent_main.delete(0, tk.END)

    def _do_click(self):
        if not self.is_running: return
        self.score += REWARD_B_CLICK
        self.lbl_score.config(text=f"Score: {int(self.score)}")

    def _on_switch(self, event):
        if not self.is_running: return
        if "Task A" in self.notebook.tab(self.notebook.select(), "text"):
            self.problem_start_time = time.time()
            self.lbl_feedback.config(text="")

    def _end_experiment(self):
        self.is_running = False
        
        desktop = os.path.join(os.path.join(os.environ['USERPROFILE']), 'Desktop')
        filename = os.path.join(desktop, f"timed_reward_data_{self.participant_id}.csv")
        
        try:
            with open(filename, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=['type', 'time', 'u_t', 'score', 'duration', 'efficiency', 'reward'])
                writer.writeheader()
                writer.writerows(self.data_log)
            loc_msg = f"Saved to Desktop: {filename}"
        except:
            loc_msg = "Saved to local folder (could not find Desktop)."

        messagebox.showinfo("Finished", f"Time's up!\nFinal Score: {int(self.score)}\n\n{loc_msg}")
        self.root.quit()
        
    def _clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = FinalExperiment(root)
    root.mainloop()