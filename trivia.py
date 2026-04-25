import flet as ft
import requests
import random
import html

def main(page: ft.Page):
    # --- Window Configuration ---
    page.title = "Real-Time Trivia"
    page.theme_mode = ft.ThemeMode.DARK
    page.window.width = 500
    page.window.height = 700
    page.padding = 30
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.bgcolor = "#0F172A" # Dark slate blue background

    # --- Application State ---
    # Global state to track game progress and score
    state = {
        "questions": [],
        "current_index": 0,
        "score": 0
    }

    # --- UI Containers (Screens) ---
    setup_screen = ft.Column(horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=20)
    quiz_screen = ft.Column(horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=20, visible=False)
    results_screen = ft.Column(horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=20, visible=False)

    # --- SETUP SCREEN UI ---
    title = ft.Text("TRIVIA MASTER", size=32, weight=ft.FontWeight.W_900, color="#38BDF8")
    
    category_dropdown = ft.Dropdown(
        label="Select Category",
        options=[
            ft.dropdown.Option("9", "General Knowledge"),
            ft.dropdown.Option("18", "Science: Computers"),
            ft.dropdown.Option("15", "Video Games"),
            ft.dropdown.Option("11", "Film & Movies"),
            ft.dropdown.Option("21", "Sports")
        ],
        value="9", 
        width=300
    )

    difficulty_dropdown = ft.Dropdown(
        label="Select Difficulty",
        options=[
            ft.dropdown.Option("easy", "Easy"),
            ft.dropdown.Option("medium", "Medium"),
            ft.dropdown.Option("hard", "Hard")
        ],
        value="easy",
        width=300
    )

    # --- API Logic: Fetching Questions ---
    def start_quiz(e):
        start_btn.content = ft.Text("Loading...", size=16, weight=ft.FontWeight.BOLD)
        page.update()

        cat = category_dropdown.value
        diff = difficulty_dropdown.value
        # OpenTDB URL for 10 multiple-choice questions
        url = f"https://opentdb.com/api.php?amount=10&category={cat}&difficulty={diff}&type=multiple"

        try:
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()

            if data["response_code"] == 0:
                # Initialize state for the new game session
                state["questions"] = data["results"]
                state["current_index"] = 0
                state["score"] = 0
                
                # Switch visibility from Setup to Quiz screen
                setup_screen.visible = False
                quiz_screen.visible = True
                load_question()
            else:
                start_btn.content = ft.Text("Error: Not enough questions.", color="red")
        except Exception:
            start_btn.content = ft.Text("Network Error. Try Again.", color="red")
        
        page.update()

    start_btn = ft.Container(
        content=ft.Text("START GAME", size=16, weight=ft.FontWeight.BOLD, color="white"),
        bgcolor="#0284C7",
        padding=15,
        border_radius=10,
        ink=True,
        on_click=start_quiz,
        alignment=ft.Alignment(0, 0),
        width=200
    )

    setup_screen.controls.extend([title, ft.Divider(color="white24"), category_dropdown, difficulty_dropdown, start_btn])

    # --- QUIZ SCREEN UI ---
    question_counter = ft.Text("", size=14, color="#94A3B8", weight=ft.FontWeight.BOLD)
    question_text = ft.Text("", size=22, weight=ft.FontWeight.W_600, text_align=ft.TextAlign.CENTER)
    answers_column = ft.Column(spacing=10, width=400)
    
    def next_question(e):
        state["current_index"] += 1
        if state["current_index"] < len(state["questions"]):
            load_question()
        else:
            show_results()

    next_btn = ft.Container(
        content=ft.Text("Next Question ➔", size=16, weight=ft.FontWeight.BOLD),
        bgcolor="#475569",
        padding=15,
        border_radius=10,
        ink=True,
        on_click=next_question,
        alignment=ft.Alignment(0, 0),
        width=200,
        visible=False # Only shown after an answer is selected
    )

    def load_question():
        q_data = state["questions"][state["current_index"]]
        
        # Unescape HTML entities (like &quot;) for clean display
        clean_question = html.unescape(q_data["question"])
        correct_answer = html.unescape(q_data["correct_answer"])
        incorrect_answers = [html.unescape(ans) for ans in q_data["incorrect_answers"]]

        question_counter.value = f"Question {state['current_index'] + 1} of 10"
        question_text.value = clean_question
        
        # Combine and shuffle answers so the correct one isn't predictable
        all_answers = incorrect_answers + [correct_answer]
        random.shuffle(all_answers)

        answers_column.controls.clear()
        next_btn.visible = False

        for ans in all_answers:
            def handle_click(e, selected_answer=ans):
                if next_btn.visible: 
                    return # Prevent clicks after answer is revealed

                # Iterate through controls to show visual feedback (Correct/Incorrect)
                for control in answers_column.controls:
                    btn_text = control.content.value # type: ignore
                    if btn_text == correct_answer:
                        control.bgcolor = "#22C55E" # type: ignore
                        control.border = ft.Border.all(2, "#16A34A") # type: ignore
                    elif btn_text == selected_answer:
                        control.bgcolor = "#EF4444" # type: ignore
                        control.border = ft.Border.all(2, "#DC2626") # type: ignore
                    
                    if btn_text != correct_answer and btn_text != selected_answer:
                        control.opacity = 0.5 # type: ignore
                
                if selected_answer == correct_answer:
                    state["score"] += 1

                next_btn.visible = True
                page.update()

            answer_btn = ft.Container(
                content=ft.Text(ans, size=16, color="white", text_align=ft.TextAlign.CENTER),
                bgcolor="#1E293B",
                border=ft.Border.all(2, "#334155"),
                padding=15,
                border_radius=10,
                ink=True,
                on_click=handle_click,
                alignment=ft.Alignment(0, 0),
                width=400
            )
            answers_column.controls.append(answer_btn)
        
        page.update()

    quiz_screen.controls.extend([question_counter, question_text, ft.Divider(color="white24"), answers_column, next_btn])

    # --- RESULTS SCREEN UI ---
    final_score_text = ft.Text("", size=40, weight=ft.FontWeight.W_900, color="#38BDF8")
    feedback_text = ft.Text("", size=20, text_align=ft.TextAlign.CENTER)

    def restart_game(e):
        results_screen.visible = False
        setup_screen.visible = True
        start_btn.content = ft.Text("START GAME", size=16, weight=ft.FontWeight.BOLD, color="white")
        page.update()

    restart_btn = ft.Container(
        content=ft.Text("Play Again", size=16, weight=ft.FontWeight.BOLD),
        bgcolor="#0284C7",
        padding=15,
        border_radius=10,
        ink=True,
        on_click=restart_game,
        alignment=ft.Alignment(0, 0),
        width=200
    )

    def show_results():
        quiz_screen.visible = False
        results_screen.visible = True
        
        score = state["score"]
        final_score_text.value = f"{score} / 10"
        
        # Dynamic feedback based on performance
        if score == 10:
            feedback_text.value = "Perfect! You are a Trivia Master!"
        elif score >= 7:
            feedback_text.value = "Great job! You really know your stuff!"
        elif score >= 4:
            feedback_text.value = "Not bad, but there's room for improvement!"
        else:
            feedback_text.value = "Better luck next time! Keep learning!"
            
        page.update()

    results_screen.controls.extend([
        ft.Text("GAME OVER", size=24, weight=ft.FontWeight.BOLD, color="white54"),
        final_score_text,
        feedback_text,
        ft.Container(height=30),
        restart_btn
    ])

    # --- Initialization ---
    page.add(setup_screen, quiz_screen, results_screen)

if hasattr(ft, 'run'):
    ft.run(main)
else:
    ft.app(target=main)