import json
import os
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk
from typing import Dict, List, Optional


class Student:
    """Represents a student record."""

    def __init__(self, student_id: str, name: str, email: str, phone: str,
                 gpa: float, enrollment_date: str):
        self.student_id = student_id
        self.name = name
        self.email = email
        self.phone = phone
        self.gpa = gpa
        self.enrollment_date = enrollment_date

    def to_dict(self) -> Dict[str, object]:
        return {
            "student_id": self.student_id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "gpa": self.gpa,
            "enrollment_date": self.enrollment_date,
        }

    @staticmethod
    def from_dict(data: Dict[str, object]) -> "Student":
        return Student(
            student_id=str(data["student_id"]),
            name=str(data["name"]),
            email=str(data["email"]),
            phone=str(data["phone"]),
            gpa=float(data["gpa"]),
            enrollment_date=str(data["enrollment_date"]),
        )


class StudentManagementSystem:
    """Manages student data and persistence."""

    def __init__(self, data_file: str = "students_data.json"):
        self.data_file = data_file
        self.students: Dict[str, Student] = {}
        self.load_data()

    def load_data(self) -> None:
        if not os.path.exists(self.data_file):
            self.students = {}
            return

        try:
            with open(self.data_file, "r", encoding="utf-8") as file:
                raw = json.load(file)
                self.students = {
                    sid: Student.from_dict(student_data)
                    for sid, student_data in raw.items()
                }
        except (json.JSONDecodeError, IOError, KeyError) as error:
            messagebox.showerror("Load Error", f"Failed to load student data: {error}")
            self.students = {}

    def save_data(self) -> None:
        try:
            with open(self.data_file, "w", encoding="utf-8") as file:
                data = {sid: student.to_dict() for sid, student in self.students.items()}
                json.dump(data, file, indent=2)
        except IOError as error:
            messagebox.showerror("Save Error", f"Failed to save student data: {error}")

    def add_student(self, student: Student) -> bool:
        if student.student_id in self.students:
            messagebox.showwarning("Duplicate ID", f"Student ID {student.student_id} already exists.")
            return False

        self.students[student.student_id] = student
        self.save_data()
        return True

    def update_student(self, student_id: str, updated: Dict[str, object]) -> bool:
        student = self.students.get(student_id)
        if not student:
            messagebox.showwarning("Not Found", f"Student ID {student_id} not found.")
            return False

        student.name = str(updated.get("name", student.name))
        student.email = str(updated.get("email", student.email))
        student.phone = str(updated.get("phone", student.phone))
        student.gpa = float(updated.get("gpa", student.gpa))
        self.save_data()
        return True

    def delete_student(self, student_id: str) -> bool:
        if student_id in self.students:
            del self.students[student_id]
            self.save_data()
            return True

        messagebox.showwarning("Not Found", f"Student ID {student_id} not found.")
        return False

    def search_students(self, query: str, field: str) -> List[Student]:
        query_lower = query.strip().lower()
        if not query_lower:
            return list(self.students.values())

        results: List[Student] = []
        for student in self.students.values():
            if field == "name" and query_lower in student.name.lower():
                results.append(student)
            elif field == "email" and query_lower in student.email.lower():
                results.append(student)
            elif field == "id" and query_lower in student.student_id.lower():
                results.append(student)
        return results

    def get_statistics(self) -> Dict[str, object]:
        if not self.students:
            return {"total": 0, "average_gpa": 0.0, "highest_gpa": 0.0, "lowest_gpa": 0.0}

        gpas = [student.gpa for student in self.students.values()]
        return {
            "total": len(gpas),
            "average_gpa": round(sum(gpas) / len(gpas), 2),
            "highest_gpa": max(gpas),
            "lowest_gpa": min(gpas),
        }


class StudentManagementApp:
    """Tkinter-based GUI for student record management."""

    def __init__(self, root: tk.Tk, sms: StudentManagementSystem):
        self.root = root
        self.sms = sms
        self.root.title("Student Management System")
        self.root.geometry("980x520")
        self.root.resizable(False, False)
        self._build_ui()
        self._populate_tree()

    def _build_ui(self) -> None:
        left_panel = ttk.Frame(self.root, padding=12)
        left_panel.pack(side=tk.LEFT, fill=tk.Y)

        label = ttk.Label(left_panel, text="Student Record", font=("Segoe UI", 14, "bold"))
        label.pack(anchor=tk.W, pady=(0, 12))

        self.entries: Dict[str, ttk.Entry] = {}
        fields = [
            ("Student ID", "student_id"),
            ("Name", "name"),
            ("Email", "email"),
            ("Phone", "phone"),
            ("GPA", "gpa"),
        ]

        for title, key in fields:
            ttk.Label(left_panel, text=title).pack(anchor=tk.W, pady=(6, 0))
            entry = ttk.Entry(left_panel, width=28)
            entry.pack(anchor=tk.W)
            self.entries[key] = entry

        button_frame = ttk.Frame(left_panel)
        button_frame.pack(fill=tk.X, pady=(14, 0))

        ttk.Button(button_frame, text="Add", command=self.on_add).pack(fill=tk.X, pady=4)
        ttk.Button(button_frame, text="Update", command=self.on_update).pack(fill=tk.X, pady=4)
        ttk.Button(button_frame, text="Delete", command=self.on_delete).pack(fill=tk.X, pady=4)
        ttk.Button(button_frame, text="Clear", command=self._clear_entries).pack(fill=tk.X, pady=4)

        search_frame = ttk.LabelFrame(left_panel, text="Search", padding=10)
        search_frame.pack(fill=tk.X, pady=(18, 0))

        self.search_var = tk.StringVar()
        self.search_by = tk.StringVar(value="name")

        ttk.Entry(search_frame, textvariable=self.search_var, width=28).pack(anchor=tk.W, pady=(0, 8))
        ttk.Combobox(search_frame, textvariable=self.search_by, values=["name", "email", "id"], state="readonly", width=26).pack(anchor=tk.W)
        ttk.Button(search_frame, text="Search", command=self.on_search).pack(fill=tk.X, pady=(10, 0))

        stats_frame = ttk.LabelFrame(left_panel, text="Statistics", padding=10)
        stats_frame.pack(fill=tk.X, pady=(18, 0))
        self.stats_label = ttk.Label(stats_frame, text="Loading...", justify=tk.LEFT)
        self.stats_label.pack(anchor=tk.W)
        ttk.Button(stats_frame, text="Refresh Stats", command=self._update_statistics).pack(fill=tk.X, pady=(8, 0))

        right_panel = ttk.Frame(self.root, padding=12)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        columns = ("student_id", "name", "email", "phone", "gpa", "enrollment_date")
        self.tree = ttk.Treeview(right_panel, columns=columns, show="headings", height=20)
        for column in columns:
            self.tree.heading(column, text=column.replace("_", " ").title())
            self.tree.column(column, width=150, anchor=tk.CENTER)

        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(right_panel, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _populate_tree(self, students: Optional[List[Student]] = None) -> None:
        for row in self.tree.get_children():
            self.tree.delete(row)

        if students is None:
            students = sorted(self.sms.students.values(), key=lambda s: s.student_id)

        for student in students:
            self.tree.insert(
                "",
                tk.END,
                iid=student.student_id,
                values=(
                    student.student_id,
                    student.name,
                    student.email,
                    student.phone,
                    f"{student.gpa:.2f}",
                    student.enrollment_date,
                ),
            )

        self._update_statistics()

    def _clear_entries(self) -> None:
        for entry in self.entries.values():
            entry.delete(0, tk.END)

    def _get_form_data(self, require_id: bool = True) -> Optional[Dict[str, object]]:
        student_id = self.entries["student_id"].get().strip()
        name = self.entries["name"].get().strip()
        email = self.entries["email"].get().strip()
        phone = self.entries["phone"].get().strip()
        gpa_text = self.entries["gpa"].get().strip()

        if require_id and not student_id:
            messagebox.showerror("Validation Error", "Student ID is required.")
            return None

        if not name or not email or not phone:
            messagebox.showerror("Validation Error", "Name, Email, and Phone are required.")
            return None

        try:
            gpa = float(gpa_text)
        except ValueError:
            messagebox.showerror("Validation Error", "GPA must be a number between 0.0 and 4.0.")
            return None

        if gpa < 0.0 or gpa > 4.0:
            messagebox.showerror("Validation Error", "GPA must be between 0.0 and 4.0.")
            return None

        if "@" not in email or "." not in email:
            messagebox.showerror("Validation Error", "Enter a valid email address.")
            return None

        if len(phone) < 7:
            messagebox.showerror("Validation Error", "Enter a valid phone number.")
            return None

        return {
            "student_id": student_id,
            "name": name,
            "email": email,
            "phone": phone,
            "gpa": gpa,
        }

    def on_add(self) -> None:
        data = self._get_form_data()
        if data is None:
            return

        student = Student(
            student_id=data["student_id"],
            name=data["name"],
            email=data["email"],
            phone=data["phone"],
            gpa=float(data["gpa"]),
            enrollment_date=datetime.now().strftime("%Y-%m-%d"),
        )

        if self.sms.add_student(student):
            self._populate_tree()
            self._clear_entries()
            messagebox.showinfo("Success", "Student added successfully.")

    def on_update(self) -> None:
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selection Required", "Select a student record to update.")
            return

        data = self._get_form_data()
        if data is None:
            return

        student_id = selected[0]
        if self.sms.update_student(student_id, data):
            self._populate_tree()
            self._clear_entries()
            messagebox.showinfo("Success", "Student updated successfully.")

    def on_delete(self) -> None:
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selection Required", "Select a student record to delete.")
            return

        student_id = selected[0]
        student = self.sms.students.get(student_id)
        if not student:
            messagebox.showerror("Error", "Selected student record does not exist.")
            return

        if messagebox.askyesno("Confirm Delete", f"Delete {student.name} ({student.student_id})?"):
            if self.sms.delete_student(student_id):
                self._populate_tree()
                self._clear_entries()
                messagebox.showinfo("Deleted", "Student record deleted.")

    def on_search(self) -> None:
        query = self.search_var.get().strip()
        field = self.search_by.get()
        results = self.sms.search_students(query, field)
        if results:
            self._populate_tree(results)
        else:
            self._populate_tree([])
            messagebox.showinfo("Search", "No matching students found.")

    def on_select(self, event: tk.Event) -> None:
        selected = self.tree.selection()
        if not selected:
            return

        student_id = selected[0]
        student = self.sms.students.get(student_id)
        if not student:
            return

        self.entries["student_id"].delete(0, tk.END)
        self.entries["student_id"].insert(0, student.student_id)
        self.entries["name"].delete(0, tk.END)
        self.entries["name"].insert(0, student.name)
        self.entries["email"].delete(0, tk.END)
        self.entries["email"].insert(0, student.email)
        self.entries["phone"].delete(0, tk.END)
        self.entries["phone"].insert(0, student.phone)
        self.entries["gpa"].delete(0, tk.END)
        self.entries["gpa"].insert(0, f"{student.gpa:.2f}")

    def _update_statistics(self) -> None:
        stats = self.sms.get_statistics()
        self.stats_label.config(
            text=(
                f"Total Students: {stats['total']}\n"
                f"Average GPA: {stats['average_gpa']:.2f}\n"
                f"Highest GPA: {stats['highest_gpa']:.2f}\n"
                f"Lowest GPA: {stats['lowest_gpa']:.2f}"
            )
        )


def main() -> None:
    root = tk.Tk()
    sms = StudentManagementSystem()
    StudentManagementApp(root, sms)
    root.mainloop()


if __name__ == "__main__":
    main()
