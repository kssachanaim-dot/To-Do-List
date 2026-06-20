import os
import json
from datetime import datetime

# ANSI Escape Sequences for terminal styling
COLOR_HEADER = "\033[95m"
COLOR_BLUE = "\033[94m"
COLOR_CYAN = "\033[96m"
COLOR_GREEN = "\033[92m"
COLOR_YELLOW = "\033[93m"
COLOR_RED = "\033[91m"
COLOR_BOLD = "\033[1m"
COLOR_UNDERLINE = "\033[4m"
COLOR_END = "\033[0m"

# File name for persistent storage
DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.json")


def clear_screen():
    """Clears the terminal screen."""
    os.system("cls" if os.name == "nt" else "clear")


def load_tasks():
    """Loads tasks from tasks.json. Returns a list of dictionaries."""
    if not os.path.exists(DB_FILE):
        return []
    try:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        # In case of corruption, return empty list
        return []


def save_tasks(tasks):
    """Saves the tasks list to tasks.json."""
    try:
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump(tasks, f, indent=4, ensure_ascii=False)
    except IOError as e:
        print(f"{COLOR_RED}Error saving tasks to file: {e}{COLOR_END}")


def print_banner():
    """Prints a beautiful colored ASCII banner."""
    banner = f"""
{COLOR_BOLD}{COLOR_CYAN}====================================================
  ✓  P Y T H O N   T O - D O   L I S T   C L I  ✓
===================================================={COLOR_END}"""
    print(banner)


def get_priority_color(priority):
    """Returns color code for priorities."""
    priority_upper = priority.upper()
    if priority_upper == "HIGH":
        return COLOR_RED
    elif priority_upper == "MEDIUM":
        return COLOR_YELLOW
    elif priority_upper == "LOW":
        return COLOR_BLUE
    return COLOR_END


def display_tasks(tasks, filter_status=None):
    """Displays tasks in a neat table layout."""
    filtered_tasks = tasks
    if filter_status:
        filtered_tasks = [t for t in tasks if t.get("status") == filter_status]

    if not filtered_tasks:
        print(f"\n{COLOR_YELLOW}No tasks found.{COLOR_END}")
        return

    # Table Header
    print(f"\n{COLOR_BOLD}{COLOR_UNDERLINE}{'ID':<4} | {'Status':<8} | {'Priority':<8} | {'Created At':<19} | {'Title & Description'}{COLOR_END}")
    print("-" * 80)

    for task in filtered_tasks:
        task_id = task.get("id")
        title = task.get("title", "")
        desc = task.get("description", "")
        priority = task.get("priority", "Medium")
        status = task.get("status", "Pending")
        created_at = task.get("created_at", "")

        # Format status
        if status == "Completed":
            status_str = f"{COLOR_GREEN}[✓] Done{COLOR_END}"
        else:
            status_str = f"{COLOR_YELLOW}[ ] Pend{COLOR_END}"

        # Format priority
        p_color = get_priority_color(priority)
        priority_str = f"{p_color}{priority:<8}{COLOR_END}"

        # Format Title & Description
        details = f"{COLOR_BOLD}{title}{COLOR_END}"
        if desc:
            details += f" - {COLOR_BLUE}{desc}{COLOR_END}"

        # Format Created At time
        try:
            dt = datetime.fromisoformat(created_at)
            created_str = dt.strftime("%Y-%m-%d %H:%M")
        except ValueError:
            created_str = created_at[:19]

        print(f"{task_id:<4} | {status_str} | {priority_str} | {created_str:<19} | {details}")
    print("-" * 80)


def add_task(tasks):
    """Interactively adds a new task."""
    print(f"\n{COLOR_BOLD}{COLOR_CYAN}--- Add a New Task ---{COLOR_END}")
    
    title = input("Enter task title: ").strip()
    if not title:
        print(f"{COLOR_RED}Task title cannot be empty!{COLOR_END}")
        input("\nPress Enter to return to menu...")
        return

    description = input("Enter task description (optional): ").strip()
    
    print("\nSelect Priority:")
    print("1. High")
    print("2. Medium (Default)")
    print("3. Low")
    choice = input("Enter choice (1-3): ").strip()
    
    priority = "Medium"
    if choice == "1":
        priority = "High"
    elif choice == "3":
        priority = "Low"

    # Find the next available ID
    existing_ids = {t.get("id") for t in tasks}
    next_id = 1
    while next_id in existing_ids:
        next_id += 1

    new_task = {
        "id": next_id,
        "title": title,
        "description": description,
        "priority": priority,
        "status": "Pending",
        "created_at": datetime.now().isoformat()
    }

    tasks.append(new_task)
    save_tasks(tasks)
    print(f"\n{COLOR_GREEN}✓ Task '{title}' added successfully with ID {next_id}!{COLOR_END}")
    input("\nPress Enter to continue...")


def mark_completed(tasks):
    """Marks a task as completed."""
    print(f"\n{COLOR_BOLD}{COLOR_CYAN}--- Complete a Task ---{COLOR_END}")
    display_tasks(tasks, filter_status="Pending")
    
    try:
        task_id_input = input("\nEnter the ID of the task to mark as Completed (or 'c' to cancel): ").strip()
        if task_id_input.lower() == 'c':
            return
            
        task_id = int(task_id_input)
    except ValueError:
        print(f"{COLOR_RED}Invalid ID. Must be an integer.{COLOR_END}")
        input("\nPress Enter to continue...")
        return

    # Find the task
    for task in tasks:
        if task.get("id") == task_id:
            if task.get("status") == "Completed":
                print(f"{COLOR_YELLOW}Task is already completed!{COLOR_END}")
            else:
                task["status"] = "Completed"
                save_tasks(tasks)
                print(f"\n{COLOR_GREEN}✓ Task {task_id} marked as Completed!{COLOR_END}")
            input("\nPress Enter to continue...")
            return
            
    print(f"{COLOR_RED}Task with ID {task_id} not found.{COLOR_END}")
    input("\nPress Enter to continue...")


def delete_task(tasks):
    """Deletes a task from the list."""
    print(f"\n{COLOR_BOLD}{COLOR_RED}--- Delete a Task ---{COLOR_END}")
    display_tasks(tasks)
    
    try:
        task_id_input = input("\nEnter the ID of the task to delete (or 'c' to cancel): ").strip()
        if task_id_input.lower() == 'c':
            return
            
        task_id = int(task_id_input)
    except ValueError:
        print(f"{COLOR_RED}Invalid ID. Must be an integer.{COLOR_END}")
        input("\nPress Enter to continue...")
        return

    # Find and delete
    for i, task in enumerate(tasks):
        if task.get("id") == task_id:
            confirm = input(f"Are you sure you want to delete task '{task.get('title')}'? (y/N): ").strip().lower()
            if confirm == 'y':
                deleted = tasks.pop(i)
                save_tasks(tasks)
                print(f"\n{COLOR_GREEN}✓ Task '{deleted.get('title')}' deleted successfully!{COLOR_END}")
            else:
                print(f"\n{COLOR_YELLOW}Deletion cancelled.{COLOR_END}")
            input("\nPress Enter to continue...")
            return

    print(f"{COLOR_RED}Task with ID {task_id} not found.{COLOR_END}")
    input("\nPress Enter to continue...")


def main():
    while True:
        clear_screen()
        print_banner()
        tasks = load_tasks()
        
        # Display summary counts
        pending_count = sum(1 for t in tasks if t.get("status") == "Pending")
        completed_count = sum(1 for t in tasks if t.get("status") == "Completed")
        print(f" Total Tasks: {len(tasks)}  |  {COLOR_YELLOW}Pending: {pending_count}{COLOR_END}  |  {COLOR_GREEN}Completed: {completed_count}{COLOR_END}\n")

        print("1. View All Tasks")
        print("2. View Pending Tasks")
        print("3. View Completed Tasks")
        print("4. Add a Task")
        print("5. Mark Task as Completed")
        print("6. Delete a Task")
        print("7. Exit")
        
        choice = input("\nEnter your choice (1-7): ").strip()

        if choice == "1":
            clear_screen()
            print_banner()
            print(f"\n{COLOR_BOLD}{COLOR_CYAN}--- All Tasks ---{COLOR_END}")
            display_tasks(tasks)
            input("\nPress Enter to return to main menu...")
        elif choice == "2":
            clear_screen()
            print_banner()
            print(f"\n{COLOR_BOLD}{COLOR_YELLOW}--- Pending Tasks ---{COLOR_END}")
            display_tasks(tasks, filter_status="Pending")
            input("\nPress Enter to return to main menu...")
        elif choice == "3":
            clear_screen()
            print_banner()
            print(f"\n{COLOR_BOLD}{COLOR_GREEN}--- Completed Tasks ---{COLOR_END}")
            display_tasks(tasks, filter_status="Completed")
            input("\nPress Enter to return to main menu...")
        elif choice == "4":
            add_task(tasks)
        elif choice == "5":
            mark_completed(tasks)
        elif choice == "6":
            delete_task(tasks)
        elif choice == "7":
            print(f"\n{COLOR_CYAN}Thank you for using Python To-Do List CLI! Goodbye.{COLOR_END}\n")
            break
        else:
            print(f"\n{COLOR_RED}Invalid choice! Please choose a number from 1 to 7.{COLOR_END}")
            input("\nPress Enter to continue...")


if __name__ == "__main__":
    main()
