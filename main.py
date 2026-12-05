import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
import database

# =========================
# APPLICATION SETTINGS
# =========================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("Smart Study Planner")
app.geometry("1150x750")
app.minsize(950, 650)

CARD_COLOR = "#222C40"
DANGER_COLOR = "#B22222"

# =========================
# SIDEBAR
# =========================

sidebar = ctk.CTkFrame(
    app, width=230, corner_radius=0,
    fg_color="#101827"
)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

ctk.CTkLabel(
    sidebar,
    text="SMART\nSTUDY PLANNER",
    font=("Arial", 23, "bold"),
    text_color="#60A5FA"
).pack(pady=35)

main_frame = ctk.CTkFrame(app, fg_color="transparent")
main_frame.pack(
    side="right", fill="both",
    expand=True, padx=25, pady=25
)


def clear_page():
    for widget in main_frame.winfo_children():
        widget.destroy()


def create_title(title, subtitle=None):
    ctk.CTkLabel(
        main_frame, text=title,
        font=("Arial", 30, "bold")
    ).pack(anchor="w", pady=(10, 5))

    if subtitle:
        ctk.CTkLabel(
            main_frame, text=subtitle,
            font=("Arial", 14), text_color="gray"
        ).pack(anchor="w", pady=(0, 15))


# =========================
# DASHBOARD
# =========================

def show_dashboard():
    clear_page()
    create_title(
        "Dashboard",
        "Welcome to your personal academic assistant!"
    )

    subjects_count, sessions_count, study_hours = (
        database.get_statistics()
    )
    total, completed, pending = database.get_task_statistics()

    cards_frame = ctk.CTkFrame(
        main_frame, fg_color="transparent"
    )
    cards_frame.pack(fill="x", pady=20)

    cards = [
        ("My Subjects", subjects_count),
        ("Study Sessions", sessions_count),
        ("Study Hours", study_hours),
        ("Total Tasks", total)
    ]

    for name, value in cards:
        card = ctk.CTkFrame(
            cards_frame, fg_color=CARD_COLOR,
            corner_radius=15
        )
        card.pack(
            side="left", expand=True,
            fill="both", padx=5, pady=8
        )

        ctk.CTkLabel(
            card, text=name,
            font=("Arial", 13, "bold")
        ).pack(pady=(18, 8))

        ctk.CTkLabel(
            card, text=str(value),
            font=("Arial", 25, "bold"),
            text_color="#60A5FA"
        ).pack(pady=(5, 18))

    ctk.CTkLabel(
        main_frame, text="Tasks Overview",
        font=("Arial", 22, "bold")
    ).pack(anchor="w", pady=(25, 10))

    overview = ctk.CTkFrame(
        main_frame, fg_color=CARD_COLOR
    )
    overview.pack(fill="x", pady=5)

    ctk.CTkLabel(
        overview, text=f"Completed Tasks: {completed}",
        font=("Arial", 16, "bold"),
        text_color="#22C55E"
    ).pack(anchor="w", padx=20, pady=(15, 5))

    ctk.CTkLabel(
        overview, text=f"Pending Tasks: {pending}",
        font=("Arial", 16, "bold"),
        text_color="#F59E0B"
    ).pack(anchor="w", padx=20, pady=(5, 15))

    ctk.CTkLabel(
        main_frame,
        text="Your study journey starts here!",
        font=("Arial", 22, "bold")
    ).pack(pady=25)


# =========================
# SUBJECTS
# =========================

def show_subjects():
    clear_page()
    create_title(
        "My Subjects",
        "Add and manage your academic subjects."
    )

    form = ctk.CTkFrame(
        main_frame, fg_color=CARD_COLOR
    )
    form.pack(fill="x", pady=12)

    name_entry = ctk.CTkEntry(
        form, placeholder_text="Enter subject name",
        width=300
    )
    name_entry.pack(anchor="w", padx=15, pady=(15, 8))

    description_entry = ctk.CTkEntry(
        form, placeholder_text="Enter description",
        width=300
    )
    description_entry.pack(anchor="w", padx=15, pady=8)

    subjects_frame = ctk.CTkScrollableFrame(
        main_frame, label_text="Your Subjects"
    )
    subjects_frame.pack(
        fill="both", expand=True, pady=12
    )

    def refresh_subjects():
        for widget in subjects_frame.winfo_children():
            widget.destroy()

        subjects = database.get_subjects()

        if not subjects:
            ctk.CTkLabel(
                subjects_frame,
                text="No subjects added yet."
            ).pack(pady=20)
            return

        for subject in subjects:
            subject_id, name, description = subject

            row = ctk.CTkFrame(subjects_frame)
            row.pack(fill="x", padx=5, pady=6)

            ctk.CTkLabel(
                row,
                text=f"{name} | {description or 'No description'}",
                font=("Arial", 14, "bold")
            ).pack(side="left", padx=12, pady=12)

            ctk.CTkButton(
                row, text="Delete", width=80,
                fg_color=DANGER_COLOR,
                command=lambda sid=subject_id: delete_subject(sid)
            ).pack(side="right", padx=10, pady=8)

    def delete_subject(subject_id):
        if messagebox.askyesno(
            "Confirm Delete", "Delete this subject?"
        ):
            database.delete_subject(subject_id)
            refresh_subjects()

    def add_new_subject():
        name = name_entry.get().strip()
        description = description_entry.get().strip()

        if not name:
            messagebox.showwarning(
                "Warning", "Please enter a subject name."
            )
            return

        existing = [
            s[1].casefold()
            for s in database.get_subjects()
        ]

        if name.casefold() in existing:
            messagebox.showwarning(
                "Warning", "This subject already exists."
            )
            return

        database.add_subject(name, description)

        name_entry.delete(0, "end")
        description_entry.delete(0, "end")

        refresh_subjects()
        messagebox.showinfo(
            "Success", "Subject added successfully!"
        )

    ctk.CTkButton(
        form, text="Add Subject",
        command=add_new_subject, width=150
    ).pack(anchor="w", padx=15, pady=15)

    refresh_subjects()


# =========================
# STUDY SCHEDULE
# =========================

def show_schedule():
    clear_page()
    create_title(
        "Study Schedule",
        "Plan your weekly study sessions."
    )

    form = ctk.CTkFrame(
        main_frame, fg_color=CARD_COLOR
    )
    form.pack(fill="x", pady=10)

    days = [
        "Saturday", "Sunday", "Monday",
        "Tuesday", "Wednesday", "Thursday", "Friday"
    ]

    subjects = database.get_subjects()
    subject_names = [s[1] for s in subjects]

    if not subject_names:
        subject_names = ["Add a subject first"]

    day_menu = ctk.CTkOptionMenu(
        form, values=days, width=280
    )
    day_menu.pack(anchor="w", padx=15, pady=(15, 8))

    subject_menu = ctk.CTkOptionMenu(
        form, values=subject_names, width=280
    )
    subject_menu.pack(anchor="w", padx=15, pady=8)

    topic_entry = ctk.CTkEntry(
        form, placeholder_text="Study topic", width=280
    )
    topic_entry.pack(anchor="w", padx=15, pady=8)

    start_entry = ctk.CTkEntry(
        form, placeholder_text="Start time (HH:MM)",
        width=280
    )
    start_entry.pack(anchor="w", padx=15, pady=5)

    end_entry = ctk.CTkEntry(
        form, placeholder_text="End time (HH:MM)",
        width=280
    )
    end_entry.pack(anchor="w", padx=15, pady=5)

    schedule_frame = ctk.CTkScrollableFrame(
        main_frame, label_text="Weekly Study Sessions"
    )
    schedule_frame.pack(
        fill="both", expand=True, pady=12
    )

    def refresh_schedule():
        for widget in schedule_frame.winfo_children():
            widget.destroy()

        sessions = database.get_schedule()

        if not sessions:
            ctk.CTkLabel(
                schedule_frame,
                text="No study sessions yet."
            ).pack(pady=20)
            return

        for item in sessions:
            sid, day, subject, topic, start, end = item

            row = ctk.CTkFrame(schedule_frame)
            row.pack(fill="x", padx=5, pady=5)

            ctk.CTkLabel(
                row,
                text=f"{day} | {subject} | {topic} | {start}-{end}"
            ).pack(side="left", padx=10, pady=12)

            ctk.CTkButton(
                row, text="Delete", width=80,
                fg_color=DANGER_COLOR,
                command=lambda x=sid: delete_session(x)
            ).pack(side="right", padx=10)

    def delete_session(sid):
        if messagebox.askyesno(
            "Confirm", "Delete this session?"
        ):
            database.delete_schedule(sid)
            refresh_schedule()

    def add_new_schedule():
        subject = subject_menu.get()
        topic = topic_entry.get().strip()
        start = start_entry.get().strip()
        end = end_entry.get().strip()

        if not database.get_subjects():
            messagebox.showwarning(
                "Warning", "Please add a subject first."
            )
            return

        if not topic or not start or not end:
            messagebox.showwarning(
                "Warning", "Please fill in all fields."
            )
            return

        try:
            start_time = datetime.strptime(start, "%H:%M")
            end_time = datetime.strptime(end, "%H:%M")

            if end_time <= start_time:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Error",
                "Enter valid times, and make sure end is after start."
            )
            return

        database.add_schedule(
            day_menu.get(), subject, topic, start, end
        )

        topic_entry.delete(0, "end")
        start_entry.delete(0, "end")
        end_entry.delete(0, "end")

        refresh_schedule()
        messagebox.showinfo(
            "Success", "Study session added!"
        )

    ctk.CTkButton(
        form, text="Add Study Session",
        command=add_new_schedule, width=180
    ).pack(anchor="w", padx=15, pady=15)

    refresh_schedule()


# =========================
# TASKS & ASSIGNMENTS
# =========================

def show_tasks():
    clear_page()
    create_title(
        "Tasks & Assignments",
        "Manage your assignments and never miss a deadline."
    )

    form = ctk.CTkFrame(
        main_frame, fg_color=CARD_COLOR,
        corner_radius=12
    )
    form.pack(fill="x", padx=5, pady=8)

    title_entry = ctk.CTkEntry(
        form, placeholder_text="Task title", width=300
    )
    title_entry.pack(anchor="w", padx=15, pady=(15, 8))

    subjects = database.get_subjects()
    subject_names = [s[1] for s in subjects]

    if not subject_names:
        subject_names = ["Add a subject first"]

    subject_menu = ctk.CTkOptionMenu(
        form, values=subject_names, width=300
    )
    subject_menu.pack(anchor="w", padx=15, pady=8)

    description_entry = ctk.CTkEntry(
        form, placeholder_text="Task description",
        width=300
    )
    description_entry.pack(anchor="w", padx=15, pady=8)

    deadline_entry = ctk.CTkEntry(
        form, placeholder_text="Deadline (YYYY-MM-DD)",
        width=300
    )
    deadline_entry.pack(anchor="w", padx=15, pady=8)

    priority_menu = ctk.CTkOptionMenu(
        form, values=["High", "Medium", "Low"],
        width=300
    )
    priority_menu.pack(anchor="w", padx=15, pady=8)

    editing_task_id = None

    tasks_frame = ctk.CTkScrollableFrame(
        main_frame, label_text="Your Tasks"
    )
    tasks_frame.pack(
        fill="both", expand=True, padx=5, pady=12
    )

    def clear_inputs():
        nonlocal editing_task_id

        title_entry.delete(0, "end")
        description_entry.delete(0, "end")
        deadline_entry.delete(0, "end")

        editing_task_id = None
        save_button.configure(text="Add Task")

    def refresh_tasks():
        for widget in tasks_frame.winfo_children():
            widget.destroy()

        total, completed, pending = (
            database.get_task_statistics()
        )

        ctk.CTkLabel(
            tasks_frame,
            text=f"Total: {total}    Completed: {completed}    Pending: {pending}",
            font=("Arial", 15, "bold"),
            text_color="#60A5FA"
        ).pack(anchor="w", padx=10, pady=10)

        tasks = database.get_tasks()

        if not tasks:
            ctk.CTkLabel(
                tasks_frame, text="No tasks added yet."
            ).pack(pady=20)
            return

        for task in tasks:
            (
                task_id, title, subject,
                description, deadline,
                priority, completed_status
            ) = task

            row = ctk.CTkFrame(
                tasks_frame, fg_color=CARD_COLOR,
                corner_radius=10
            )
            row.pack(fill="x", padx=5, pady=6)

            status_text = (
                "Completed" if completed_status else "Pending"
            )

            task_info = (
                f"{title}\n"
                f"Subject: {subject} | Deadline: {deadline}\n"
                f"Priority: {priority} | Status: {status_text}"
            )

            ctk.CTkLabel(
                row, text=task_info,
                font=("Arial", 13, "bold"),
                justify="left", anchor="w"
            ).pack(
                side="left", padx=12, pady=12,
                expand=True, fill="x"
            )

            actions = ctk.CTkFrame(
                row, fg_color="transparent"
            )
            actions.pack(side="right", padx=5, pady=5)

            ctk.CTkButton(
                actions,
                text="Done" if not completed_status else "Undo",
                width=65, fg_color="#16803C",
                command=lambda tid=task_id, status=completed_status:
                    change_status(tid, status)
            ).pack(pady=3)

            ctk.CTkButton(
                actions, text="Edit", width=65,
                command=lambda data=task: edit_task(data)
            ).pack(pady=3)

            ctk.CTkButton(
                actions, text="Delete", width=65,
                fg_color=DANGER_COLOR,
                command=lambda tid=task_id: remove_task(tid)
            ).pack(pady=3)

    def change_status(task_id, current_status):
        new_status = 0 if current_status else 1
        database.toggle_task(task_id, new_status)
        refresh_tasks()

    def remove_task(task_id):
        if messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this task?"
        ):
            database.delete_task(task_id)
            refresh_tasks()

    def edit_task(task):
        nonlocal editing_task_id

        (
            task_id, title, subject,
            description, deadline, priority, status
        ) = task

        editing_task_id = task_id

        title_entry.delete(0, "end")
        title_entry.insert(0, title)

        description_entry.delete(0, "end")
        description_entry.insert(0, description or "")

        deadline_entry.delete(0, "end")
        deadline_entry.insert(0, deadline)

        subject_menu.set(subject)
        priority_menu.set(priority)

        save_button.configure(text="Update Task")

    def save_task():
        nonlocal editing_task_id

        title = title_entry.get().strip()
        subject = subject_menu.get()
        description = description_entry.get().strip()
        deadline = deadline_entry.get().strip()
        priority = priority_menu.get()

        if not database.get_subjects():
            messagebox.showwarning(
                "Warning", "Please add a subject first."
            )
            return

        if not title or not deadline:
            messagebox.showwarning(
                "Warning", "Please enter task title and deadline."
            )
            return

        if subject == "Add a subject first":
            messagebox.showwarning(
                "Warning", "Please choose a valid subject."
            )
            return

        try:
            datetime.strptime(deadline, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror(
                "Invalid Date",
                "Use YYYY-MM-DD format, e.g. 2026-12-25."
            )
            return

        if editing_task_id is None:
            database.add_task(
                title, subject, description,
                deadline, priority
            )
            message = "Task added successfully!"
        else:
            database.update_task(
                editing_task_id, title, subject,
                description, deadline, priority
            )
            message = "Task updated successfully!"

        clear_inputs()
        refresh_tasks()
        messagebox.showinfo("Success", message)

    save_button = ctk.CTkButton(
        form, text="Add Task", width=180,
        height=38, command=save_task
    )
    save_button.pack(anchor="w", padx=15, pady=15)

    refresh_tasks()


# =========================
# EXAMS
# =========================

def show_exams():
    clear_page()
    create_title(
        "Exams Management",
        "Add, update and track your exam results."
    )

    form = ctk.CTkFrame(
        main_frame, fg_color=CARD_COLOR,
        corner_radius=12
    )
    form.pack(fill="x", pady=10)

    title_entry = ctk.CTkEntry(
        form, placeholder_text="Exam title",
        width=300
    )
    title_entry.pack(anchor="w", padx=15, pady=(15, 8))

    subjects = database.get_subjects()
    subject_names = [s[1] for s in subjects]

    if not subject_names:
        subject_names = ["Add a subject first"]

    subject_menu = ctk.CTkOptionMenu(
        form, values=subject_names, width=300
    )
    subject_menu.pack(anchor="w", padx=15, pady=8)

    date_entry = ctk.CTkEntry(
        form, placeholder_text="Exam date (YYYY-MM-DD)",
        width=300
    )
    date_entry.pack(anchor="w", padx=15, pady=8)

    total_entry = ctk.CTkEntry(
        form, placeholder_text="Total marks",
        width=300
    )
    total_entry.pack(anchor="w", padx=15, pady=8)

    obtained_entry = ctk.CTkEntry(
        form, placeholder_text="Obtained marks",
        width=300
    )
    obtained_entry.pack(anchor="w", padx=15, pady=8)

    editing_exam_id = None

    exams_frame = ctk.CTkScrollableFrame(
        main_frame, label_text="Your Exams"
    )
    exams_frame.pack(
        fill="both", expand=True, pady=12
    )

    def clear_inputs():
        nonlocal editing_exam_id

        title_entry.delete(0, "end")
        date_entry.delete(0, "end")
        total_entry.delete(0, "end")
        obtained_entry.delete(0, "end")

        editing_exam_id = None
        save_button.configure(text="Add Exam")

    def refresh_exams():
        for widget in exams_frame.winfo_children():
            widget.destroy()

        exams = database.get_exams()

        if not exams:
            ctk.CTkLabel(
                exams_frame,
                text="No exams added yet.",
                font=("Arial", 16)
            ).pack(pady=25)
            return

        for exam in exams:
            (
                exam_id, title, subject,
                exam_date, total, obtained
            ) = exam

            percentage = (
                obtained / total * 100 if total > 0 else 0
            )

            row = ctk.CTkFrame(
                exams_frame, fg_color=CARD_COLOR,
                corner_radius=10
            )
            row.pack(fill="x", padx=5, pady=6)

            info = (
                f"{title}\n"
                f"Subject: {subject} | Date: {exam_date}\n"
                f"Result: {obtained:g} / {total:g} | "
                f"Percentage: {percentage:.1f}%"
            )

            ctk.CTkLabel(
                row, text=info,
                font=("Arial", 13, "bold"),
                justify="left", anchor="w"
            ).pack(
                side="left", padx=12, pady=12,
                expand=True, fill="x"
            )

            actions = ctk.CTkFrame(
                row, fg_color="transparent"
            )
            actions.pack(side="right", padx=5, pady=5)

            ctk.CTkButton(
                actions, text="Edit", width=65,
                command=lambda data=exam: edit_exam(data)
            ).pack(pady=3)

            ctk.CTkButton(
                actions, text="Delete", width=65,
                fg_color=DANGER_COLOR,
                command=lambda eid=exam_id: remove_exam(eid)
            ).pack(pady=3)

    def edit_exam(exam):
        nonlocal editing_exam_id

        (
            exam_id, title, subject,
            exam_date, total, obtained
        ) = exam

        editing_exam_id = exam_id

        title_entry.delete(0, "end")
        title_entry.insert(0, title)

        date_entry.delete(0, "end")
        date_entry.insert(0, exam_date)

        total_entry.delete(0, "end")
        total_entry.insert(0, str(total))

        obtained_entry.delete(0, "end")
        obtained_entry.insert(0, str(obtained))

        subject_menu.set(subject)
        save_button.configure(text="Update Exam")

    def remove_exam(exam_id):
        if messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this exam?"
        ):
            database.delete_exam(exam_id)
            refresh_exams()

    def save_exam():
        nonlocal editing_exam_id

        title = title_entry.get().strip()
        subject = subject_menu.get()
        exam_date = date_entry.get().strip()

        if not database.get_subjects():
            messagebox.showwarning(
                "Warning", "Please add a subject first."
            )
            return

        if not title or not exam_date:
            messagebox.showwarning(
                "Warning", "Please fill in all fields."
            )
            return

        if subject == "Add a subject first":
            messagebox.showwarning(
                "Warning", "Please choose a valid subject."
            )
            return

        try:
            datetime.strptime(exam_date, "%Y-%m-%d")
            total = float(total_entry.get())
            obtained = float(obtained_entry.get())

            if total <= 0 or obtained < 0 or obtained > total:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Invalid Data",
                "Enter a valid date and marks. Obtained marks "
                "must be between zero and total marks."
            )
            return

        if editing_exam_id is None:
            database.add_exam(
                title, subject, exam_date,
                total, obtained
            )
            message = "Exam added successfully!"
        else:
            database.update_exam(
                editing_exam_id, title, subject,
                exam_date, total, obtained
            )
            message = "Exam updated successfully!"

        clear_inputs()
        refresh_exams()
        messagebox.showinfo("Success", message)

    save_button = ctk.CTkButton(
        form, text="Add Exam",
        width=180, height=38,
        command=save_exam
    )
    save_button.pack(anchor="w", padx=15, pady=15)

    refresh_exams()


# =========================
# REPORTS
# =========================

def show_reports():
    clear_page()
    create_title(
        "Academic Reports",
        "Your academic performance and study statistics."
    )

    reports_scroll = ctk.CTkScrollableFrame(
        main_frame, fg_color="transparent"
    )
    reports_scroll.pack(fill="both", expand=True)

    subjects_count, sessions_count, study_hours = (
        database.get_statistics()
    )

    total_tasks, completed, pending = (
        database.get_task_statistics()
    )

    exam_count, total_marks, obtained_marks, average = (
        database.get_exam_statistics()
    )

    cards_frame = ctk.CTkFrame(
        reports_scroll, fg_color="transparent"
    )
    cards_frame.pack(fill="x", pady=15)

    cards = [
        ("Total Subjects", subjects_count),
        ("Study Sessions", sessions_count),
        ("Study Hours", study_hours),
        ("Total Exams", exam_count)
    ]

    for name, value in cards:
        card = ctk.CTkFrame(
            cards_frame, fg_color=CARD_COLOR,
            corner_radius=12
        )
        card.pack(
            side="left", expand=True,
            fill="both", padx=5, pady=5
        )

        ctk.CTkLabel(
            card, text=name,
            font=("Arial", 12, "bold")
        ).pack(pady=(15, 5))

        ctk.CTkLabel(
            card, text=str(value),
            font=("Arial", 23, "bold"),
            text_color="#60A5FA"
        ).pack(pady=(5, 15))

    ctk.CTkLabel(
        reports_scroll, text="Exam Performance",
        font=("Arial", 22, "bold")
    ).pack(anchor="w", pady=(20, 10))

    performance = ctk.CTkFrame(
        reports_scroll, fg_color=CARD_COLOR,
        corner_radius=12
    )
    performance.pack(fill="x", pady=5)

    exam_lines = [
        (f"Total Exams: {exam_count}", "#FFFFFF"),
        (f"Total Marks: {total_marks:g}", "#FFFFFF"),
        (f"Obtained Marks: {obtained_marks:g}", "#FFFFFF"),
        (
            f"Overall Average: {average:.2f}%",
            "#22C55E" if average >= 50 else "#F59E0B"
        )
    ]

    for line, color in exam_lines:
        ctk.CTkLabel(
            performance, text=line,
            font=("Arial", 15, "bold"),
            text_color=color
        ).pack(anchor="w", padx=20, pady=7)

    ctk.CTkLabel(
        reports_scroll, text="Tasks Performance",
        font=("Arial", 22, "bold")
    ).pack(anchor="w", pady=(20, 10))

    tasks_report = ctk.CTkFrame(
        reports_scroll, fg_color=CARD_COLOR,
        corner_radius=12
    )
    tasks_report.pack(fill="x", pady=5)

    task_lines = [
        (f"Total Tasks: {total_tasks}", "#FFFFFF"),
        (f"Completed Tasks: {completed}", "#22C55E"),
        (f"Pending Tasks: {pending}", "#F59E0B")
    ]

    for line, color in task_lines:
        ctk.CTkLabel(
            tasks_report, text=line,
            font=("Arial", 15, "bold"),
            text_color=color
        ).pack(anchor="w", padx=20, pady=7)

    ctk.CTkLabel(
        reports_scroll, text="Performance By Subject",
        font=("Arial", 22, "bold")
    ).pack(anchor="w", pady=(20, 10))

    subject_frame = ctk.CTkFrame(
        reports_scroll, fg_color=CARD_COLOR,
        corner_radius=12
    )
    subject_frame.pack(fill="x", pady=(5, 20))

    subject_reports = database.get_exam_subject_report()

    if not subject_reports:
        ctk.CTkLabel(
            subject_frame,
            text="No exam results available yet."
        ).pack(pady=15)

    else:
        for subject, count, total, obtained in subject_reports:
            percentage = (
                obtained / total * 100 if total > 0 else 0
            )

            ctk.CTkLabel(
                subject_frame,
                text=(
                    f"{subject} | Exams: {count} | "
                    f"Marks: {obtained:g}/{total:g} | "
                    f"Average: {percentage:.2f}%"
                ),
                font=("Arial", 14, "bold"),
                anchor="w"
            ).pack(anchor="w", padx=15, pady=10)


# =========================
# SIDEBAR NAVIGATION
# =========================

navigation_items = [
    ("Dashboard", show_dashboard),
    ("My Subjects", show_subjects),
    ("Study Schedule", show_schedule),
    ("Tasks", show_tasks),
    ("Exams", show_exams),
    ("Reports", show_reports)
]

for label, command in navigation_items:
    ctk.CTkButton(
        sidebar,
        text=label,
        height=45,
        command=command
    ).pack(fill="x", padx=15, pady=8)


# =========================
# START APPLICATION
# =========================

show_dashboard()
app.mainloop()