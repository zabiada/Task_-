
import csv
import os
from datetime import date

STUDENTS_FILE = "students.csv"
TEACHERS_FILE = "teachers.csv"
COURSES_FILE = "courses.csv"
GRADES_FILE = "grades.csv"
ATTENDANCE_FILE = "attendance.csv"

students = {}     # id -> dict
teachers = {}     # id -> dict
courses = {}      # id -> dict
grades = []        # list of dict
attendance = []    # list of dict


# --------------------------------------------------------------------------
# Persistence
# --------------------------------------------------------------------------
def load_csv_dict(filename, key_field):
    data = {}
    if os.path.exists(filename):
        with open(filename, newline="") as f:
            for row in csv.DictReader(f):
                data[int(row[key_field])] = row
    return data


def load_csv_list(filename):
    rows = []
    if os.path.exists(filename):
        with open(filename, newline="") as f:
            rows = list(csv.DictReader(f))
    return rows


def save_csv_dict(filename, data, fieldnames):
    with open(filename, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in data.values():
            writer.writerow(row)


def save_csv_list(filename, data, fieldnames):
    with open(filename, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in data:
            writer.writerow(row)


def load_all():
    global students, teachers, courses, grades, attendance
    students = load_csv_dict(STUDENTS_FILE, "id")
    teachers = load_csv_dict(TEACHERS_FILE, "id")
    courses = load_csv_dict(COURSES_FILE, "id")
    grades = load_csv_list(GRADES_FILE)
    attendance = load_csv_list(ATTENDANCE_FILE)


def save_students():
    save_csv_dict(STUDENTS_FILE, students, ["id", "name", "age", "grade_level", "contact"])


def save_teachers():
    save_csv_dict(TEACHERS_FILE, teachers, ["id", "name", "subject", "contact"])


def save_courses():
    save_csv_dict(COURSES_FILE, courses, ["id", "name", "teacher_id", "student_ids"])


def save_grades():
    save_csv_list(GRADES_FILE, grades, ["student_id", "course_id", "grade"])


def save_attendance():
    save_csv_list(ATTENDANCE_FILE, attendance, ["student_id", "course_id", "date", "status"])


def next_id(data_dict):
    return (max(data_dict.keys(), default=0)) + 1


# --------------------------------------------------------------------------
# Input validation helpers
# --------------------------------------------------------------------------
def get_nonempty_string(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("  This field can't be empty.")


def get_valid_choice(prompt, valid_choices):
    while True:
        value = input(prompt).strip()
        if value in valid_choices:
            return value
        print(f"  Invalid choice. Enter one of: {', '.join(valid_choices)}")


def get_valid_int(prompt, min_val=None, max_val=None):
    while True:
        raw = input(prompt).strip()
        if not raw.isdigit():
            print("  Please enter a valid whole number.")
            continue
        value = int(raw)
        if min_val is not None and value < min_val:
            print(f"  Value must be at least {min_val}.")
            continue
        if max_val is not None and value > max_val:
            print(f"  Value must be at most {max_val}.")
            continue
        return value


def get_valid_grade(prompt):
    valid_grades = ["A", "B", "C", "D", "F"]
    while True:
        value = input(prompt).strip().upper()
        if value in valid_grades:
            return value
        print(f"  Enter one of: {', '.join(valid_grades)}")


# --------------------------------------------------------------------------
# Student management
# --------------------------------------------------------------------------
def add_student():
    sid = next_id(students)
    name = get_nonempty_string("Student name: ")
    age = get_valid_int("Age: ", min_val=3, max_val=25)
    grade_level = get_nonempty_string("Grade/class (e.g. 8, 10, Freshman): ")
    contact = get_nonempty_string("Contact (phone or email): ")
    students[sid] = {"id": sid, "name": name, "age": age, "grade_level": grade_level, "contact": contact}
    save_students()
    print(f"  Student added with ID {sid}.\n")


def view_students():
    if not students:
        print("  No students registered yet.")
        return
    print(f"\n  {'ID':<5}{'NAME':<20}{'AGE':<6}{'GRADE/CLASS':<14}{'CONTACT':<20}")
    print("  " + "-" * 65)
    for s in students.values():
        print(f"  {s['id']:<5}{s['name']:<20}{s['age']:<6}{s['grade_level']:<14}{s['contact']:<20}")
    print()


def search_student():
    query = get_nonempty_string("Search by name (partial match ok): ").lower()
    matches = [s for s in students.values() if query in s["name"].lower()]
    if not matches:
        print("  No matching students found.")
        return
    print(f"\n  {'ID':<5}{'NAME':<20}{'AGE':<6}{'GRADE/CLASS':<14}{'CONTACT':<20}")
    print("  " + "-" * 65)
    for s in matches:
        print(f"  {s['id']:<5}{s['name']:<20}{s['age']:<6}{s['grade_level']:<14}{s['contact']:<20}")
    print()


def update_student():
    sid = get_valid_int("Enter student ID to update: ", min_val=1)
    s = students.get(sid)
    if not s:
        print("  Student not found.")
        return
    print(f"  Current: {s}")
    new_name = input(f"New name [{s['name']}]: ").strip()
    new_age = input(f"New age [{s['age']}]: ").strip()
    new_grade = input(f"New grade/class [{s['grade_level']}]: ").strip()
    new_contact = input(f"New contact [{s['contact']}]: ").strip()
    if new_name:
        s["name"] = new_name
    if new_age.isdigit():
        s["age"] = int(new_age)
    if new_grade:
        s["grade_level"] = new_grade
    if new_contact:
        s["contact"] = new_contact
    save_students()
    print("  Student updated.\n")


def delete_student():
    sid = get_valid_int("Enter student ID to delete: ", min_val=1)
    if sid in students:
        confirm = get_valid_choice(f"Delete {students[sid]['name']}? (y/n): ", ["y", "n"])
        if confirm == "y":
            del students[sid]
            save_students()
            print("  Student deleted.\n")
    else:
        print("  Student not found.")


# --------------------------------------------------------------------------
# Teacher management
# --------------------------------------------------------------------------
def add_teacher():
    tid = next_id(teachers)
    name = get_nonempty_string("Teacher name: ")
    subject = get_nonempty_string("Subject taught: ")
    contact = get_nonempty_string("Contact (phone or email): ")
    teachers[tid] = {"id": tid, "name": name, "subject": subject, "contact": contact}
    save_teachers()
    print(f"  Teacher added with ID {tid}.\n")


def view_teachers():
    if not teachers:
        print("  No teachers registered yet.")
        return
    print(f"\n  {'ID':<5}{'NAME':<20}{'SUBJECT':<16}{'CONTACT':<20}")
    print("  " + "-" * 61)
    for t in teachers.values():
        print(f"  {t['id']:<5}{t['name']:<20}{t['subject']:<16}{t['contact']:<20}")
    print()


def delete_teacher():
    tid = get_valid_int("Enter teacher ID to delete: ", min_val=1)
    if tid in teachers:
        confirm = get_valid_choice(f"Delete {teachers[tid]['name']}? (y/n): ", ["y", "n"])
        if confirm == "y":
            del teachers[tid]
            save_teachers()
            print("  Teacher deleted.\n")
    else:
        print("  Teacher not found.")


# --------------------------------------------------------------------------
# Course management
# --------------------------------------------------------------------------
def add_course():
    cid = next_id(courses)
    name = get_nonempty_string("Course name (e.g. Mathematics 101): ")
    if teachers:
        view_teachers()
        teacher_id = get_valid_int("Assign teacher ID (0 for none): ", min_val=0)
        teacher_id = teacher_id if teacher_id in teachers else 0
    else:
        print("  No teachers registered yet -- course will be unassigned.")
        teacher_id = 0
    courses[cid] = {"id": cid, "name": name, "teacher_id": teacher_id, "student_ids": ""}
    save_courses()
    print(f"  Course added with ID {cid}.\n")


def view_courses():
    if not courses:
        print("  No courses created yet.")
        return
    print(f"\n  {'ID':<5}{'COURSE NAME':<24}{'TEACHER':<20}{'ENROLLED':<10}")
    print("  " + "-" * 59)
    for c in courses.values():
        teacher_name = teachers.get(int(c["teacher_id"]), {}).get("name", "Unassigned") if str(c["teacher_id"]) != "0" else "Unassigned"
        enrolled = len([x for x in c["student_ids"].split(",") if x]) if c["student_ids"] else 0
        print(f"  {c['id']:<5}{c['name']:<24}{teacher_name:<20}{enrolled:<10}")
    print()


def enroll_student_in_course():
    if not students or not courses:
        print("  Need at least one student and one course first.")
        return
    view_courses()
    cid = get_valid_int("Enter course ID: ", min_val=1)
    if cid not in courses:
        print("  Course not found.")
        return
    view_students()
    sid = get_valid_int("Enter student ID to enroll: ", min_val=1)
    if sid not in students:
        print("  Student not found.")
        return
    existing = [x for x in courses[cid]["student_ids"].split(",") if x]
    if str(sid) in existing:
        print("  Student already enrolled in this course.")
        return
    existing.append(str(sid))
    courses[cid]["student_ids"] = ",".join(existing)
    save_courses()
    print(f"  Enrolled {students[sid]['name']} in {courses[cid]['name']}.\n")


# --------------------------------------------------------------------------
# Grades
# --------------------------------------------------------------------------
def record_grade():
    if not students or not courses:
        print("  Need at least one student and one course first.")
        return
    view_students()
    sid = get_valid_int("Student ID: ", min_val=1)
    if sid not in students:
        print("  Student not found.")
        return
    view_courses()
    cid = get_valid_int("Course ID: ", min_val=1)
    if cid not in courses:
        print("  Course not found.")
        return
    grade = get_valid_grade("Grade (A/B/C/D/F): ")
    grades.append({"student_id": sid, "course_id": cid, "grade": grade})
    save_grades()
    print("  Grade recorded.\n")


def view_student_grades():
    sid = get_valid_int("Enter student ID: ", min_val=1)
    if sid not in students:
        print("  Student not found.")
        return
    records = [g for g in grades if int(g["student_id"]) == sid]
    if not records:
        print("  No grades recorded for this student.")
        return
    print(f"\n  Grades for {students[sid]['name']}:")
    print(f"  {'COURSE':<24}{'GRADE':<6}")
    print("  " + "-" * 30)
    gpa_map = {"A": 4, "B": 3, "C": 2, "D": 1, "F": 0}
    total = 0
    for g in records:
        course_name = courses.get(int(g["course_id"]), {}).get("name", "Unknown")
        print(f"  {course_name:<24}{g['grade']:<6}")
        total += gpa_map.get(g["grade"], 0)
    avg = total / len(records)
    print(f"\n  GPA (4.0 scale): {avg:.2f}\n")


# --------------------------------------------------------------------------
# Attendance
# --------------------------------------------------------------------------
def mark_attendance():
    if not students or not courses:
        print("  Need at least one student and one course first.")
        return
    view_courses()
    cid = get_valid_int("Course ID: ", min_val=1)
    if cid not in courses:
        print("  Course not found.")
        return
    enrolled_ids = [int(x) for x in courses[cid]["student_ids"].split(",") if x]
    if not enrolled_ids:
        print("  No students enrolled in this course yet.")
        return
    today = date.today().isoformat()
    print(f"  Marking attendance for {courses[cid]['name']} on {today}")
    for sid in enrolled_ids:
        if sid not in students:
            continue
        status = get_valid_choice(f"  {students[sid]['name']} present? (y/n): ", ["y", "n"])
        attendance.append({
            "student_id": sid, "course_id": cid, "date": today,
            "status": "Present" if status == "y" else "Absent",
        })
    save_attendance()
    print("  Attendance saved.\n")


def view_student_attendance():
    sid = get_valid_int("Enter student ID: ", min_val=1)
    if sid not in students:
        print("  Student not found.")
        return
    records = [a for a in attendance if int(a["student_id"]) == sid]
    if not records:
        print("  No attendance records for this student.")
        return
    print(f"\n  Attendance for {students[sid]['name']}:")
    print(f"  {'DATE':<14}{'COURSE':<24}{'STATUS':<10}")
    print("  " + "-" * 48)
    present_count = 0
    for a in records:
        course_name = courses.get(int(a["course_id"]), {}).get("name", "Unknown")
        print(f"  {a['date']:<14}{course_name:<24}{a['status']:<10}")
        if a["status"] == "Present":
            present_count += 1
    rate = present_count / len(records) * 100
    print(f"\n  Attendance rate: {rate:.1f}%\n")


# --------------------------------------------------------------------------
# Menus
# --------------------------------------------------------------------------
def student_menu():
    while True:
        print("\n--- STUDENT MANAGEMENT ---")
        print("1. Add student")
        print("2. View all students")
        print("3. Search student")
        print("4. Update student")
        print("5. Delete student")
        print("6. Back to main menu")
        choice = get_valid_choice("Select an option: ", [str(i) for i in range(1, 7)])
        if choice == "1":
            add_student()
        elif choice == "2":
            view_students()
        elif choice == "3":
            search_student()
        elif choice == "4":
            update_student()
        elif choice == "5":
            delete_student()
        elif choice == "6":
            break


def teacher_menu():
    while True:
        print("\n--- TEACHER MANAGEMENT ---")
        print("1. Add teacher")
        print("2. View all teachers")
        print("3. Delete teacher")
        print("4. Back to main menu")
        choice = get_valid_choice("Select an option: ", ["1", "2", "3", "4"])
        if choice == "1":
            add_teacher()
        elif choice == "2":
            view_teachers()
        elif choice == "3":
            delete_teacher()
        elif choice == "4":
            break


def course_menu():
    while True:
        print("\n--- COURSE MANAGEMENT ---")
        print("1. Add course")
        print("2. View all courses")
        print("3. Enroll student in course")
        print("4. Back to main menu")
        choice = get_valid_choice("Select an option: ", ["1", "2", "3", "4"])
        if choice == "1":
            add_course()
        elif choice == "2":
            view_courses()
        elif choice == "3":
            enroll_student_in_course()
        elif choice == "4":
            break


def grades_menu():
    while True:
        print("\n--- GRADES ---")
        print("1. Record a grade")
        print("2. View a student's grades / GPA")
        print("3. Back to main menu")
        choice = get_valid_choice("Select an option: ", ["1", "2", "3"])
        if choice == "1":
            record_grade()
        elif choice == "2":
            view_student_grades()
        elif choice == "3":
            break


def attendance_menu():
    while True:
        print("\n--- ATTENDANCE ---")
        print("1. Mark attendance for a course")
        print("2. View a student's attendance")
        print("3. Back to main menu")
        choice = get_valid_choice("Select an option: ", ["1", "2", "3"])
        if choice == "1":
            mark_attendance()
        elif choice == "2":
            view_student_attendance()
        elif choice == "3":
            break


def main_menu():
    load_all()
    print("=========================================")
    print("       SCHOOL MANAGEMENT SYSTEM")
    print("=========================================")
    while True:
        print("\n1. Student Management")
        print("2. Teacher Management")
        print("3. Course Management")
        print("4. Grades")
        print("5. Attendance")
        print("6. Exit")
        choice = get_valid_choice("Select an option: ", [str(i) for i in range(1, 7)])
        if choice == "1":
            student_menu()
        elif choice == "2":
            teacher_menu()
        elif choice == "3":
            course_menu()
        elif choice == "4":
            grades_menu()
        elif choice == "5":
            attendance_menu()
        elif choice == "6":
            print("Goodbye!")
            break


if __name__ == "__main__":
    try:
        main_menu()
    except (EOFError, KeyboardInterrupt):
        print("\nSession ended.")
