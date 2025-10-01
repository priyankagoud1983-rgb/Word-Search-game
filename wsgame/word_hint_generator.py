import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import random
import pygame


class WordSearchApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Multiplayer Word Search Game")
        


        pygame.mixer.init()
        self.sounds = {
            "click": pygame.mixer.Sound(r"C:\Users\pital\Downloads\click.wav"),
            "correct": pygame.mixer.Sound(r"C:\Users\pital\Downloads\correct.wav"),
            "wrong": pygame.mixer.Sound(r"C:\Users\pital\Downloads\wrong.wav")
        }
        pygame.mixer.music.load(r"C:\Users\pital\Downloads\background.mp3")
        pygame.mixer.music.play(-1)
        self.themes = {
            "Countries": [
                ("INDIA", "Known for the Taj Mahal and Bollywood."),
                ("ITALY", "This island nation is shaped like a boot."),
                ("CANADA", "Known for maple syrup and hockey."),
                ("AUSTRALIA", "Home to kangaroos and the Great Barrier Reef."),
                ("JAPAN", "Famous for sushi and Mount Fuji."),
                ("EGYPT", "Known for pyramids and the Nile River.")
            ],
            "Fruits": [
                ("APPLE", "A red colour fruit"),
                ("BANANA", "A yellow fruit"),
                ("MANGO", "King of fruits"),
                ("GRAPE", "Small purple fruit")
            ],
            "Animals": [
                ("DOG", "Man's best friend"),
                ("CAT", "Likes to chase mice"),
                ("ELEPHANT", "Largest land animal"),
                ("TIGER", "Big striped cat")
            ],
            "Colors": [
                ("RED", "Color of fire"),
                ("BLUE", "Color of sky"),
                ("GREEN", "Color of grass"),
                ("YELLOW", "Color of sun")
            ]
        }
        self.theme_images = {
            "Countries": r"C:\Users\pital\Downloads\countries_bg.jpg",
            "Fruits": r"C:\Users\pital\Downloads\fruits_bg.jpg",
            "Animals": r"C:\Users\pital\Downloads\animals_bg.jpg",
            "Colors": r"C:\Users\pital\Downloads\colors_bg.jpg",
            "Start": r"C:\Users\pital\Downloads\start_bg.jpg"
        }
        self._setup_start_screen()
        self.theme_colors = {
            "Countries": {"bg": "#F5F5DC", "btn_bg": "#FFEBCD", "highlight": "#B22222", "select": "#FA8072"},
            "Fruits": {"bg": "#FFFAF0", "btn_bg": "#FFDAB9", "highlight": "#FF6347", "select": "#FFA07A"},
            "Animals": {"bg": "#F0FFFF", "btn_bg": "#E0FFFF", "highlight": "#00CED1", "select": "#20B2AA"},
            "Colors": {"bg": "#FFFACD", "btn_bg": "#FAFAD2", "highlight": "#FFD700", "select": "#FFEC8B"}
        }

        self.grid_size = 10
        self.num_players = 2
        self.current_player = 0
        self.scores = []
        self.current_hint_idx = 0
        self.unlocked_words = set()
        self.found_words = set()
        self.start_cell = None
        self.selected_cells = []
        self.turn_time_limit = 45
        self.time_left = self.turn_time_limit
        self.timer_id = None

        self._setup_start_screen()
    def play_sound(self, name):
            if name in self.sounds:
                self.sounds[name].play()

    def clear_root(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def set_background(self, image_path):
        bg_img = Image.open(image_path)
        bg_img = bg_img.resize((self.root.winfo_screenwidth(), self.root.winfo_screenheight()), Image.LANCZOS)
        self.bg_image = ImageTk.PhotoImage(bg_img)

        bg_label = tk.Label(self.root, image=self.bg_image)
        bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        bg_label.lower()
    def _setup_start_screen(self):
        self.clear_root()
        self.set_background(self.theme_images["Start"])
        title_frame = tk.Frame(self.root, bg="#F8F3DC", width=600, height=50)
        title_frame.place(relx=0.5, rely=0.1, anchor="center")

        title_text = "WORD QUEST"
        title_font = ("Press Start 2P", 36, "bold")  # Retro/game font (you can install this font)
        shadow_color = "#222222"
        main_color = "#FFD700"  # Gold-like, game feel

        # Shadows
        shadow_offsets = [(3, 3), (1, 1)]
        for dx, dy in shadow_offsets:
            tk.Label(
                title_frame,
                text=title_text,
                font=title_font,
                fg=shadow_color,
                bg="#8B0000"  # Dark background behind text for contrast
            ).place(x=dx, y=dy)

        # Main text
        tk.Label(
            title_frame,
            text=title_text,
            font=title_font,
            fg=main_color,
            bg="#8B0000"
        ).place(x=0, y=0)



        #Optional: Underline using Canvas
        #underline = tk.Canvas(title_frame, width=50, height=5, bg="#F8F3DC", highlightthickness=0)
        #

        bg_frame = tk.Frame(self.root, bg="#F8F3DC")

        bg_frame.place(relx=0.5, rely=0.5, anchor="center")

        # 1. Theme dropdown
        tk.Label(bg_frame, text="Choose Theme:", font=("Times New Roman", 20), bg="#F8F3DC").grid(
            row=1, column=0, sticky="w", pady=5, padx=10
        )
        self.theme_var = tk.StringVar(value="Select")
        theme_menu = tk.OptionMenu(
            bg_frame, self.theme_var, *self.themes.keys(), command=lambda _: show_difficulty()
        )
        theme_menu.config(font=("Arial", 12), width=20)
        theme_menu.grid(row=2, column=0, sticky="w", padx=10)

        # 2. Difficulty dropdown (hidden initially)
        self.difficulty_label = tk.Label(bg_frame, text="Select Difficulty:", font=("Arial", 12), bg="#F8F3DC")
        self.difficulty_var = tk.StringVar(value="Select")
        self.difficulty_menu = tk.OptionMenu(
            bg_frame, self.difficulty_var, "Easy", "Medium", "Hard", command=lambda _: show_player_entry()
        )
        self.difficulty_menu.config(font=("Arial", 12), width=20)

        # 3. Number of players (hidden initially)
        self.players_label = tk.Label(bg_frame, text="Number of Players (1-4):", font=("Arial", 12), bg="#F8F3DC")
        self.players_entry = tk.Entry(bg_frame, font=("Arial", 12), width=22)
        self.players_entry.insert(0, "2")
        self.players_entry.bind("<KeyRelease>", lambda e: self.update_player_name_fields())

        # Create the name entries frame just once
        self.name_entries_frame = tk.Frame(bg_frame, bg="#F8F3DC")

        # 4. Start & How to Play (hidden initially)
        self.how_to_btn = tk.Button(bg_frame, text="How to Play", font=("Arial", 12), command=self._show_instructions)
        self.start_btn = tk.Button(bg_frame, text="Start Game", font=("Arial", 14), command=self._start_game)
        self.root.bind("<Return>", lambda e: self._start_game())

        # --- Reveal difficulty menu after theme is selected ---
        def show_difficulty():
            self.difficulty_label.grid(row=3, column=0, sticky="w", pady=5, padx=10)
            self.difficulty_menu.grid(row=4, column=0, sticky="w", padx=10)

        # --- Reveal player input and buttons after difficulty is selected ---
        def show_player_entry():
            self.players_label.grid(row=5, column=0, sticky="w", pady=(10, 2), padx=10)
            self.players_entry.grid(row=6, column=0, sticky="w", padx=10)

            # 👉 This line places the name entry frame below the player entry field
            self.name_entries_frame.grid(row=7, column=0, sticky="w", padx=10, pady=(5, 0))

            # 👉 This will populate player name fields based on number
            self.update_player_name_fields()

            self.how_to_btn.grid(row=8, column=0, sticky="w", padx=10)
            self.start_btn.grid(row=9, column=0, pady=(15, 5), sticky="w", padx=10)
    def update_player_name_fields(self):
        # Clear previous entries
        for widget in self.name_entries_frame.winfo_children():
            widget.destroy()

        try:
            num = int(self.players_entry.get())
            if not (1 <= num <= 4):
                return
        except ValueError:
            return

        self.player_names_vars = []
        self.player_entries = []

        for i in range(num):
            tk.Label(self.name_entries_frame, text=f"Player {i+1} Name:", font=("Arial", 12), bg="#F8F3DC")\
                .grid(row=i, column=0, sticky="w", padx=5, pady=2)

            var = tk.StringVar()
            entry = tk.Entry(self.name_entries_frame, textvariable=var, font=("Arial", 12), width=20)
            entry.grid(row=i, column=1, pady=2)

            self.player_names_vars.append(var)
            self.player_entries.append(entry)

        # Bind Enter key only for navigation or starting game
        for i, entry in enumerate(self.player_entries):
            if i < len(self.player_entries) - 1:
                entry.bind("<Return>", lambda e, idx=i: self._focus_next_name(idx))
            else:
                entry.bind("<Return>", lambda e: self._start_game())







    def _show_instructions(self):
            message = (
                "🎯 Objective:\n"
                "Find the word based on the given hint and select it in the grid.\n\n"
                "📝 Steps:\n"
                "1. Choose a theme, grid size (8–15), and number of players (1–4).\n"
                "2. Click 'Start Game' to begin.\n"
                "3. A hint will appear — guess the correct word.\n"
                "4. If your guess is correct, find and click the word in the grid.\n"
                "5. Score a point and move to the next hint.\n\n"
                "⏲ Each player has 60 seconds per turn.\n"
                "🔄 Turns rotate between players until all words are found."
            )
            messagebox.showinfo("How to Play", message)
    def _start_game(self):
            self.play_sound("click")
            try:
                difficulty=self.difficulty_var.get()
                if difficulty=="Easy":
                    self.grid_size=8
                elif difficulty=="Medium":
                    self.grid_size=10
                elif difficulty=="Hard":
                    self.grid_size=12
                else:
                    raise ValueError
                
                players=int(self.players_entry.get())
                if players<1 or players>4:
                    raise ValueError
            except:
                return

            self.num_players = players
            self.scores = [0]*self.num_players
            # Detect AI player
            self.is_ai_present = False
            self.ai_index = None
            for i, var in enumerate(self.player_names_vars):
                if var.get().strip().upper() == "AI":
                    self.is_ai_present = True
                    self.ai_index = i
                    break
            self.current_player = 0
            self.current_hint_idx = 0
            self.unlocked_words.clear()
            self.found_words.clear()
            self.start_cell = None
            self.selected_cells.clear()

            self.theme = self.theme_var.get()
            self.clear_root()
            self.set_background(self.theme_images[self.theme])
            self.words_with_hints = self.themes[self.theme]

            self.grid = [['' for _ in range(self.grid_size)] for _ in range(self.grid_size)]
            self.buttons = {}

            self.root.config(bg=self.theme_colors[self.theme]["bg"])
            self._generate_grid()
            self._create_widgets()
            self._show_hint()
            self._reset_timer()  # Start timer at game start
    def _generate_grid(self):
            for word, hint in self.words_with_hints:
                placed = False
                while not placed:
                    direction = random.choice([(0,1),(1,0),(1,1),(-1,1)])
                    row = random.randint(0, self.grid_size-1)
                    col = random.randint(0, self.grid_size-1)
                    if self._can_place(word, row, col, direction):
                        self._place_word(word, row, col, direction)
                        placed = True
            for r in range(self.grid_size):
                for c in range(self.grid_size):
                    if self.grid[r][c] == '':
                        self.grid[r][c] = chr(random.randint(65, 90))

    def _can_place(self, word, r, c, direction):
        dr, dc = direction
        for i in range(len(word)):
            rr = r + dr*i
            cc = c + dc*i
            if rr < 0 or rr >= self.grid_size or cc < 0 or cc >= self.grid_size:
                return False
            if self.grid[rr][cc] not in ('', word[i]):
                return False
        return True

    def _place_word(self, word, r, c, direction):
        dr, dc = direction
        for i in range(len(word)):
            self.grid[r + dr*i][c + dc*i] = word[i]

    def _create_widgets(self):
        self.score_label = tk.Label(self.root, text="", font=("Arial", 14), bg=self.theme_colors[self.theme]["bg"])
        self.score_label.pack(pady=10)

        self.hint_label = tk.Label(self.root, text="", font=("Arial", 16), bg=self.theme_colors[self.theme]["bg"])
        self.hint_label.pack(pady=10)

        self.guess_entry = tk.Entry(self.root, font=("Arial", 14))
        self.guess_entry.pack(pady=1)
        self.guess_entry.bind("<Return>", lambda event: self._submit_guess())

        self.submit_btn = tk.Button(self.root, text="Submit Guess", command=self._submit_guess)
        self.submit_btn.pack(pady=1)
        # Container for grid and leaderboard
        self.game_container = tk.Frame(self.root, bg=self.theme_colors[self.theme]["bg"])
        self.game_container.pack(pady=10)

        # Left: Word Grid
        self.grid_frame = tk.Frame(self.game_container, bg=self.theme_colors[self.theme]["bg"])
        self.grid_frame.grid(row=0, column=0, padx=(20, 150))  # 👈 100px space to the right

        # Right: Leaderboard with spacing
        self.leaderboard_frame = tk.Frame(self.game_container, bg=self.theme_colors[self.theme]["bg"])
        self.leaderboard_frame.grid(row=0, column=1, sticky="n")

        self.leaderboard_label = tk.Label(self.leaderboard_frame, text="🏆 Leaderboard", font=("Arial", 16, "bold"),
                                  bg=self.theme_colors[self.theme]["bg"])
        self.leaderboard_label.pack(pady=(0, 10))

        self.leaderboard_text = tk.Text(self.leaderboard_frame, height=15, width=25, font=("Arial", 12),
                                bg=self.theme_colors[self.theme]["bg"], bd=0)
        self.leaderboard_status = tk.Label(self.leaderboard_frame, font=("Arial", 12, "italic"),
                                   bg=self.theme_colors[self.theme]["bg"], fg="darkgreen")
        self.leaderboard_status.pack(pady=(5, 0))
        self.leaderboard_text.pack()



        for r in range(self.grid_size):
            for c in range(self.grid_size):
                btn = tk.Button(self.grid_frame, text=self.grid[r][c], width=2, height=1,
                                bg=self.theme_colors[self.theme]["btn_bg"],
                                font=("Arial", 14), relief=tk.RAISED,
                                command=lambda rr=r, cc=c: self._cell_clicked(rr, cc))
                btn.grid(row=r, column=c, padx=1, pady=1)
                self.buttons[(r,c)] = btn

        self.turn_label = tk.Label(self.root, text="", font=("Arial", 16), bg=self.theme_colors[self.theme]["bg"])
        self.turn_label.pack(pady=10)
        # Timer label
        self.timer_label = tk.Label(self.root, text="", font=("Arial", 16), fg="red", bg=self.theme_colors[self.theme]["bg"])
        self.timer_label.pack(pady=10)

        # Floating button frame at bottom-right
        self.icon_frame = tk.Frame(self.root, bg=self.theme_colors[self.theme]["bg"])
        self.icon_frame.place(relx=1.0, rely=1.0, anchor="se", x=-10, y=-10)  # 10px margin from edges

        self.music_on = True
        self.music_btn = tk.Button(self.icon_frame, text="🔊", font=("Arial", 16), command=self._toggle_music)
        self.music_btn.grid(row=0, column=0, padx=5)

        home_btn = tk.Button(self.icon_frame, text="🏠", font=("Arial", 16), command=self._setup_start_screen)
        home_btn.grid(row=0, column=1, padx=5)

    # Update player labels and leaderboard
        self._update_info_labels()


    def _update_info_labels(self):
        name_display = []
        for i, score in enumerate(self.scores):
            name = self.player_names_vars[i].get() if i < len(self.player_names_vars) else f"P{i+1}"
            name_display.append(f"{name}: {score}")
    
        self.score_label.config(text=" | ".join(name_display))

        current_name = self.player_names_vars[self.current_player].get() if self.current_player < len(self.player_names_vars) else f"Player {self.current_player+1}"
        self.turn_label.config(text=f"{current_name}'s Turn")

        self.timer_label.config(text=f"Time Left: {self.time_left}s")

        # Update leaderboard text
        self.leaderboard_text.config(state="normal")
        self.leaderboard_text.delete("1.0", tk.END)

        leaderboard = sorted([(self.player_names_vars[i].get(), score)
                                for i, score in enumerate(self.scores)],
                                key=lambda x: -x[1])

        for name, score in leaderboard:
            self.leaderboard_text.insert(tk.END, f"{name}: {score}\n")

        self.leaderboard_text.config(state="disabled")

        # Leader status message
        if leaderboard:
            top_score = leaderboard[0][1]
            leaders = [name for name, score in leaderboard if score == top_score]
        if len(leaders) == 1:
            self.leaderboard_status.config(text=f"🥇 {leaders[0]} is in the lead!")
        else:
            self.leaderboard_status.config(text=f"🤝 {' & '.join(leaders)} are tied for first place!")




    def _show_hint(self):
        if self.current_hint_idx >= len(self.words_with_hints):
            self._show_result_screen()
            return
        hint_text = self.words_with_hints[self.current_hint_idx][1]
        self.hint_label.config(text=f"Hint: {hint_text}")
        correct_word = self.words_with_hints[self.current_hint_idx][0].upper()
        self.unlocked_words = {correct_word}
        self.selected_cells.clear()
        self.start_cell = None
    def _submit_guess(self):
        guess = self.guess_entry.get().strip().upper()
        correct_word = self.words_with_hints[self.current_hint_idx][0].upper()
        if not guess:
            self.play_sound("wrong")
            messagebox.showwarning("Empty Guess", "Please enter a guess.")
            return
        correct_word = self.words_with_hints[self.current_hint_idx][0].upper()
        if guess == correct_word:
            if guess in self.found_words:
                messagebox.showinfo("Already Found", f"You already found '{guess}'. Find it in the grid now!")
            else:
                self.play_sound("correct")
                messagebox.showinfo("Correct!", f"Correct! Now find '{guess}' in the grid yourself.")
                self.unlocked_words.add(guess)
            self.guess_entry.delete(0, tk.END)
        else:
            self.play_sound("wrong")
            self.root.after(1000,lambda: messagebox.showerror("Incorrect", "Sorry, wrong guess. Try again!"))
    def _show_result_screen(self):
        self.clear_root()
        self.set_background(self.theme_images[self.theme])

        result_frame = tk.Frame(self.root, bg=self.theme_colors[self.theme]["bg"])
        result_frame.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(result_frame, text="🎉 Game Over! 🎉", font=("Arial", 24, "bold"),
                bg=self.theme_colors[self.theme]["bg"], fg="#4B0082").pack(pady=10)

        tk.Label(result_frame, text="Final Scores", font=("Arial", 18),
                bg=self.theme_colors[self.theme]["bg"]).pack(pady=(10, 5))

        scores = sorted(
            [(self.player_names_vars[i].get(), self.scores[i]) for i in range(self.num_players)],
            key=lambda x: -x[1]
        )

        for name, score in scores:
            tk.Label(result_frame, text=f"{name}: {score}", font=("Arial", 14),
                    bg=self.theme_colors[self.theme]["bg"]).pack()

        # Determine winner or tie
        top_score = scores[0][1]
        top_players = [name for name, score in scores if score == top_score]
        result_msg = (f"🏆 {top_players[0]} wins!" if len(top_players) == 1
                        else f"🤝 It's a tie between: {', '.join(top_players)}")

        tk.Label(result_frame, text=result_msg, font=("Arial", 16, "italic"),
             bg=self.theme_colors[self.theme]["bg"], fg="darkgreen").pack(pady=15)

        # Buttons
        btn_frame = tk.Frame(result_frame, bg=self.theme_colors[self.theme]["bg"])
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="🔁 Play Again", font=("Arial", 12),
              command=self._setup_start_screen).grid(row=0, column=0, padx=10)

        tk.Button(btn_frame, text="🏠 Exit Game", font=("Arial", 12),
              command=self.on_exit).grid(row=0, column=1, padx=10)

    def _cell_clicked(self, r, c):
        self.play_sound("click")
        if not self.unlocked_words:
            messagebox.showinfo("Wait", "First guess the word from the hint to unlock it!")
            return

        if not self.start_cell:
            self.start_cell = (r, c)
            self.selected_cells = [self.start_cell]
            self._highlight_cell(r, c, select=True)
        else:
            end_cell = (r, c)
            selected_word = self._get_word_from_selection(self.start_cell, end_cell)
            if not selected_word:
                messagebox.showerror("Invalid Selection", "Selected cells do not form a straight line.")
                self._clear_selection()
                self._next_player()
                return
            if selected_word in self.unlocked_words and selected_word not in self.found_words:
                self.play_sound("correct")
                self.found_words.add(selected_word)
                self.scores[self.current_player] += 1  # 1 point per correct word
                self._highlight_word(self.start_cell, end_cell, found=True)
                messagebox.showinfo("Well done!", f"You found the word: {selected_word}!")
                self.current_hint_idx += 1
                self.unlocked_words.clear()
                self._next_player()
                self._show_hint()
                self._clear_selection()
                self._update_info_labels()
                self._reset_timer()
            else:
                self.play_sound("wrong")
                messagebox.showerror("Incorrect", "This is not the correct word to select now.")
                self._clear_selection()
                self._next_player()
    def _ai_take_turn(self):
        if self.current_hint_idx >= len(self.words_with_hints):
            return
        ai_word = self.words_with_hints[self.current_hint_idx][0].upper()
    
        # Simulate AI finding the word on grid
        for r in range(self.grid_size):
            for c in range(self.grid_size):
            # Check for word placement horizontally, vertically, or diagonally
                directions = [(0,1),(1,0),(1,1),(-1,1)]
                for dr, dc in directions:
                    positions = []
                    rr, cc = r, c
                    for ch in ai_word:
                        if 0 <= rr < self.grid_size and 0 <= cc < self.grid_size and self.grid[rr][cc] == ch:
                            positions.append((rr, cc))
                            rr += dr
                            cc += dc
                        else:
                            break
                    if len(positions) == len(ai_word):
                    # Highlight word for AI
                        self._highlight_word(positions[0], positions[-1], found=True)
                        self.found_words.add(ai_word)
                        self.scores[self.ai_index] += 1
                        self.current_hint_idx += 1
                        self._update_info_labels()
                        self._show_hint()
                        self._next_player()
                        return


    def _get_word_from_selection(self, start, end):
        r1, c1 = start
        r2, c2 = end
        dr = r2 - r1
        dc = c2 - c1

        length = max(abs(dr), abs(dc))
        if dr != 0 and dc != 0 and abs(dr) != abs(dc):
            return None
        step_r = (dr // length) if length != 0 else 0
        step_c = (dc // length) if length != 0 else 0

        word_chars = []
        rr, cc = r1, c1
        for _ in range(length + 1):
            word_chars.append(self.grid[rr][cc])
            rr += step_r
            cc += step_c

        return ''.join(word_chars)

    def _highlight_cell(self, r, c, select=False):
        btn = self.buttons.get((r, c))
        if btn:
            if select:
                btn.config(bg=self.theme_colors[self.theme]["select"])
            else:
                btn.config(bg=self.theme_colors[self.theme]["btn_bg"])

    def _highlight_word(self, start, end, found=False):
        r1, c1 = start
        r2, c2 = end
        dr = r2 - r1
        dc = c2 - c1
        length = max(abs(dr), abs(dc))
        step_r = (dr // length) if length != 0 else 0
        step_c = (dc // length) if length != 0 else 0

        rr, cc = r1, c1
        self.selected_cells = []
        for _ in range(length + 1):
            btn = self.buttons.get((rr, cc))
            if btn:
                color = self.theme_colors[self.theme]["highlight"] if found else self.theme_colors[self.theme]["btn_bg"]
                btn.config(bg=color)
            rr += step_r
            cc += step_c
    def _toggle_music(self):
        if self.music_on:
            pygame.mixer.music.pause()
            self.music_btn.config(text="🔇 Music OFF")
        else:
            pygame.mixer.music.unpause()
            self.music_btn.config(text="🔊 Music ON")
        self.music_on = not self.music_on


    def _clear_selection(self):
        for (r, c) in self.selected_cells:
            self._highlight_cell(r, c, select=False)
        self.selected_cells.clear()
        self.start_cell = None

    def _next_player(self):
        self._clear_selection()
        self.current_player = (self.current_player + 1) % self.num_players
        self._update_info_labels()
        self._reset_timer()
        if self.is_ai_present and self.current_player == self.ai_index:
            self.root.after(1000, self._ai_take_turn)

    def _reset_timer(self):
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
        self.time_left = self.turn_time_limit
        self._countdown()

    def _countdown(self):
        self.timer_label.config(text=f"Time Left: {self.time_left}s")
        if self.time_left <= 0:
            messagebox.showinfo("Time's up", f"Player {self.current_player+1}'s turn is over!")
            self._next_player()
        else:
            self.time_left -= 1
            self.timer_id = self.root.after(1000, self._countdown)
    def on_exit(self):
        pygame.mixer.music.stop()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = WordSearchApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_exit)
    root.mainloop()
