import json
import os
from datetime import datetime
from typing import Optional, List, Dict


class Student:
    """Represents a student record with essential information."""
    
    def __init__(self, student_id: str, name: str, email: str, phone: str, 
                 gpa: float, enrollment_date: str):
        """Initialize a student record."""
        self.student_id = student_id
        self.name = name
        self.email = email
        self.phone = phone
        self.gpa = gpa
        self.enrollment_date = enrollment_date
    
    def to_dict(self) -> Dict:
        """Convert student object to dictionary."""
        return {
            'student_id': self.student_id,
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'gpa': self.gpa,
            'enrollment_date': self.enrollment_date
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'Student':
        """Create student object from dictionary."""
        return Student(
            student_id=data['student_id'],
            name=data['name'],
            email=data['email'],
            phone=data['phone'],
            gpa=data['gpa'],
            enrollment_date=data['enrollment_date']
        )
    
    def __str__(self) -> str:
        """String representation of student."""
        return (f"ID: {self.student_id} | Name: {self.name} | "
                f"Email: {self.email} | Phone: {self.phone} | "
                f"GPA: {self.gpa} | Enrollment: {self.enrollment_date}")


class StudentManagementSystem:
    """Manages student records with CRUD operations and data persistence."""
    
    def __init__(self, data_file: str = 'students_data.json'):
        """Initialize the student management system."""
        self.data_file = data_file
        self.students: Dict[str, Student] = {}
        self.load_data()
    
    def load_data(self) -> None:
        """Load student data from JSON file efficiently."""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as file:
                    data = json.load(file)
                    self.students = {
                        sid: Student.from_dict(sdata) 
                        for sid, sdata in data.items()
                    }
                print(f"✓ Loaded {len(self.students)} student records.")
            except (json.JSONDecodeError, KeyError) as e:
                print(f"✗ Error loading data: {e}")
                self.students = {}
        else:
            print("No existing data file. Starting with empty database.")
    
    def save_data(self) -> None:
        """Save student data to JSON file efficiently."""
        try:
            data = {sid: student.to_dict() for sid, student in self.students.items()}
            with open(self.data_file, 'w') as file:
                json.dump(data, file, indent=2)
            print("✓ Data saved successfully.")
        except IOError as e:
            print(f"✗ Error saving data: {e}")
    
    def add_student(self, student_id: str, name: str, email: str, 
                   phone: str, gpa: float) -> bool:
        """Add a new student record."""
        if not self._validate_input(student_id, name, email, phone, gpa):
            return False
        
        if student_id in self.students:
            print(f"✗ Student ID {student_id} already exists.")
            return False
        
        enrollment_date = datetime.now().strftime("%Y-%m-%d")
        student = Student(student_id, name, email, phone, gpa, enrollment_date)
        self.students[student_id] = student
        self.save_data()
        print(f"✓ Student {name} (ID: {student_id}) added successfully.")
        return True
    
    def update_student(self, student_id: str, **kwargs) -> bool:
        """Update an existing student record."""
        if student_id not in self.students:
            print(f"✗ Student ID {student_id} not found.")
            return False
        
        student = self.students[student_id]
        updated = False
        
        for key, value in kwargs.items():
            if hasattr(student, key):
                if key == 'gpa' and not isinstance(value, (int, float)):
                    print(f"✗ Invalid GPA value: {value}")
                    continue
                setattr(student, key, value)
                updated = True
            else:
                print(f"✗ Unknown attribute: {key}")
        
        if updated:
            self.save_data()
            print(f"✓ Student {student_id} updated successfully.")
        
        return updated
    
    def delete_student(self, student_id: str) -> bool:
        """Delete a student record."""
        if student_id not in self.students:
            print(f"✗ Student ID {student_id} not found.")
            return False
        
        name = self.students[student_id].name
        del self.students[student_id]
        self.save_data()
        print(f"✓ Student {name} (ID: {student_id}) deleted successfully.")
        return True
    
    def get_student(self, student_id: str) -> Optional[Student]:
        """Retrieve a specific student by ID."""
        return self.students.get(student_id)
    
    def search_students(self, query: str, search_by: str = 'name') -> List[Student]:
        """Search students by name, email, or ID."""
        results = []
        query_lower = query.lower()
        
        for student in self.students.values():
            if search_by == 'name' and query_lower in student.name.lower():
                results.append(student)
            elif search_by == 'email' and query_lower in student.email.lower():
                results.append(student)
            elif search_by == 'id' and query_lower in student.student_id.lower():
                results.append(student)
        
        return results
    
    def list_all_students(self) -> None:
        """Display all student records."""
        if not self.students:
            print("No student records found.")
            return
        
        print(f"\n{'=' * 100}")
        print(f"Total Students: {len(self.students)}")
        print(f"{'=' * 100}")
        
        for student in sorted(self.students.values(), 
                            key=lambda s: s.student_id):
            print(student)
        print(f"{'=' * 100}\n")
    
    def get_statistics(self) -> Dict:
        """Calculate statistics for all students."""
        if not self.students:
            return {}
        
        gpas = [s.gpa for s in self.students.values()]
        return {
            'total_students': len(self.students),
            'average_gpa': round(sum(gpas) / len(gpas), 2),
            'highest_gpa': max(gpas),
            'lowest_gpa': min(gpas)
        }
    
    @staticmethod
    def _validate_input(student_id: str, name: str, email: str, 
                       phone: str, gpa: float) -> bool:
        """Validate student input data."""
        if not all([student_id, name, email, phone]):
            print("✗ All fields (ID, Name, Email, Phone) are required.")
            return False
        
        if not isinstance(gpa, (int, float)) or not (0.0 <= gpa <= 4.0):
            print("✗ GPA must be a number between 0.0 and 4.0.")
            return False
        
        if '@' not in email:
            print("✗ Invalid email format.")
            return False
        
        if len(phone) < 10:
            print("✗ Phone number must be at least 10 digits.")
            return False
        
        return True


def main():
    """Main function to demonstrate the student management system."""
    sms = StudentManagementSystem()
    
    while True:
        print("\n--- Student Management System ---")
        print("1. Add Student")
        print("2. View Student")
        print("3. Update Student")
        print("4. Delete Student")
        print("5. Search Students")
        print("6. List All Students")
        print("7. View Statistics")
        print("8. Exit")
        
        choice = input("\nEnter your choice (1-8): ").strip()
        
        if choice == '1':
            sid = input("Student ID: ").strip()
            name = input("Name: ").strip()
            email = input("Email: ").strip()
            phone = input("Phone: ").strip()
            try:
                gpa = float(input("GPA: ").strip())
                sms.add_student(sid, name, email, phone, gpa)
            except ValueError:
                print("✗ Invalid GPA. Please enter a number.")
        
        elif choice == '2':
            sid = input("Enter Student ID: ").strip()
            student = sms.get_student(sid)
            if student:
                print(f"\n{student}\n")
            else:
                print(f"✗ Student ID {sid} not found.")
        
        elif choice == '3':
            sid = input("Enter Student ID: ").strip()
            if sms.get_student(sid):
                print("Leave field blank to skip update")
                name = input("New Name (or press Enter): ").strip()
                email = input("New Email (or press Enter): ").strip()
                phone = input("New Phone (or press Enter): ").strip()
                gpa_str = input("New GPA (or press Enter): ").strip()
                
                updates = {}
                if name:
                    updates['name'] = name
                if email:
                    updates['email'] = email
                if phone:
                    updates['phone'] = phone
                if gpa_str:
                    try:
                        updates['gpa'] = float(gpa_str)
                    except ValueError:
                        print("✗ Invalid GPA.")
                
                if updates:
                    sms.update_student(sid, **updates)
            else:
                print(f"✗ Student ID {sid} not found.")
        
        elif choice == '4':
            sid = input("Enter Student ID to delete: ").strip()
            confirm = input("Are you sure? (yes/no): ").lower()
            if confirm == 'yes':
                sms.delete_student(sid)
        
        elif choice == '5':
            search_type = input("Search by (name/email/id): ").lower()
            query = input("Enter search query: ").strip()
            
            if search_type in ['name', 'email', 'id']:
                results = sms.search_students(query, search_type)
                if results:
                    print(f"\n{'=' * 100}")
                    print(f"Found {len(results)} result(s):")
                    print(f"{'=' * 100}")
                    for student in results:
                        print(student)
                    print(f"{'=' * 100}\n")
                else:
                    print(f"✗ No students found matching '{query}'.")
            else:
                print("✗ Invalid search type. Use 'name', 'email', or 'id'.")
        
        elif choice == '6':
            sms.list_all_students()
        
        elif choice == '7':
            stats = sms.get_statistics()
            if stats:
                print(f"\n{'=' * 50}")
                print("Student Statistics:")
                print(f"{'=' * 50}")
                print(f"Total Students: {stats['total_students']}")
                print(f"Average GPA: {stats['average_gpa']}")
                print(f"Highest GPA: {stats['highest_gpa']}")
                print(f"Lowest GPA: {stats['lowest_gpa']}")
                print(f"{'=' * 50}\n")
            else:
                print("No student data available for statistics.")
        
        elif choice == '8':
            print("Exiting... Goodbye!")
            break
        
        else:
            print("✗ Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
