import json
from datetime import date

from models import Task, WorkTask, PRIORITIES, STATUSES
from storage import save_tasks, load_tasks


# ---------- დამხმარე ფუნქციები ----------

def save(tasks):
    """ყოველი ცვლილების შემდეგ ავტომატურად ინახავს დავალებებს."""
    try:
        save_tasks(tasks)
    except OSError:
        print("⚠ დავალებების შენახვა ვერ მოხერხდა")


def print_list(tasks):
    """დავალებებს ნომრებით ბეჭდავს."""
    if not tasks:
        print("სია ცარიელია")
        return
    for number, task in enumerate(tasks, start=1):
        print(f"{number}. {task.short()}")


def choose_task(tasks):
    """აჩვენებს სიას და აბრუნებს მომხმარებლის მიერ არჩეულ დავალებას (ან None-ს)."""
    print_list(tasks)
    if not tasks:
        return None
    try:
        number = int(input("შეიყვანე დავალების ნომერი: "))
    except ValueError:
        print("შეიყვანე მთელი რიცხვი")
        return None
    if not 1 <= number <= len(tasks):
        print("ასეთი ნომერი სიაში არ არის")
        return None
    return tasks[number - 1]


def choose_option(title, options):
    """აჩვენებს ვარიანტებს ნომრებით და აბრუნებს არჩეულს (ან None-ს)."""
    for number, option in enumerate(options, start=1):
        print(f"  {number}. {option}")
    answer = input(f"{title}: ").strip()
    if answer.isdigit() and 1 <= int(answer) <= len(options):
        return options[int(answer) - 1]
    print("არასწორი არჩევანი")
    return None


def ask_date(text):
    """ითხოვს თარიღს და ამოწმებს ფორმატს."""
    value = input(text).strip()
    try:
        date.fromisoformat(value)
    except ValueError:
        print("არასწორი თარიღი, ფორმატი: YYYY-MM-DD")
        return None
    return value


# ---------- მენიუს მოქმედებები ----------

def show_all_tasks(tasks):
    print_list(tasks)


def add_task(tasks):
    title = input("სათაური: ").strip()
    if not title:
        print("სათაური ცარიელი ვერ იქნება")
        return
    description = input("აღწერა: ").strip()

    deadline = ask_date("დედლაინი (YYYY-MM-DD): ")
    if deadline is None:
        return

    priority = choose_option("პრიორიტეტი", PRIORITIES)
    if priority is None:
        return

    project = input("პროექტი (ცარიელი — ზოგადი): ").strip() or "ზოგადი"

    task_type = choose_option("ტიპი", ["ჩვეულებრივი", "სამუშაო"])
    if task_type is None:
        return

    try:
        if task_type == "სამუშაო":
            assignee = input("პასუხისმგებელი პირი: ")
            new_task = WorkTask(title, description, deadline, priority, assignee, project)
        else:
            new_task = Task(title, description, deadline, priority, project)
    except ValueError as error:
        print(error)
        return

    tasks.append(new_task)
    save(tasks)
    print("✅ დავალება დაემატა")


def edit_task(tasks):
    task = choose_task(tasks)
    if task is None:
        return
    print("ცარიელი პასუხი ძველ მნიშვნელობას ტოვებს.")

    new_title = input(f"სათაური [{task.title}]: ").strip() or task.title
    new_description = input(f"აღწერა [{task.description}]: ").strip() or task.description
    new_deadline = input(f"დედლაინი [{task.deadline}]: ").strip() or task.deadline
    new_priority = input(f"პრიორიტეტი [{task.priority}]: ").strip() or task.priority
    new_project = input(f"პროექტი [{task.project}]: ").strip() or task.project

    # ჯერ ყველაფერს ვამოწმებთ, რომ შეცდომისას დავალება ნახევრად არ შეიცვალოს
    try:
        Task(new_title, new_description, new_deadline, new_priority, new_project)
    except ValueError as error:
        print(error)
        return

    task.title = new_title
    task.description = new_description
    task.deadline = new_deadline
    task.priority = new_priority
    task.project = new_project
    save(tasks)
    print("✅ დავალება შეიცვალა")


def change_status(tasks):
    task = choose_task(tasks)
    if task is None:
        return
    new_status = choose_option("ახალი სტატუსი", STATUSES)
    if new_status is None:
        return
    task.status = new_status
    save(tasks)
    print(f"✅ სტატუსი შეიცვალა: {task.title} → {new_status}")


def delete_task(tasks):
    task = choose_task(tasks)
    if task is None:
        return
    answer = input(f"ნამდვილად წავშალო „{task.title}“? (კი/არა): ").strip()
    if answer != "კი":
        print("წაშლა გაუქმდა")
        return
    tasks.remove(task)
    save(tasks)
    print("🗑 დავალება წაიშალა")


def search_tasks(tasks):
    text = input("საძიებო სიტყვა: ").strip().casefold()
    if not text:
        print("შეიყვანე საძიებო სიტყვა")
        return
    found = [task for task in tasks
             if text in task.title.casefold() or text in task.description.casefold()]
    if not found:
        print("დავალება ვერ მოიძებნა")
        return
    for task in found:
        print("-" * 30)
        task.show()


def filter_tasks(tasks):
    kind = choose_option("ფილტრი", ["სტატუსით", "პროექტით"])
    if kind == "სტატუსით":
        status = choose_option("სტატუსი", STATUSES)
        if status is not None:
            print_list(list(filter(lambda task: task.status == status, tasks)))
    elif kind == "პროექტით":
        projects = sorted({task.project for task in tasks})
        if not projects:
            print("სია ცარიელია")
            return
        project = choose_option("პროექტი", projects)
        if project is not None:
            print_list(list(filter(lambda task: task.project == project, tasks)))


def sort_tasks(tasks):
    kind = choose_option("დალაგება", ["დედლაინით", "პრიორიტეტით"])
    if kind == "დედლაინით":
        print_list(sorted(tasks, key=lambda task: task.deadline))
    elif kind == "პრიორიტეტით":
        print_list(sorted(tasks, key=lambda task: PRIORITIES.index(task.priority), reverse=True))


def show_overdue(tasks):
    overdue = [task for task in tasks if task.is_overdue()]
    if not overdue:
        print("🎉 ვადაგადაცილებული დავალება არ არის")
        return
    for task in overdue:
        print(f"⚠ {task.title} — {task.deadline_text()}")


def show_statistics(tasks):
    if not tasks:
        print("სია ცარიელია")
        return
    total = len(tasks)
    print(f"სულ დავალება: {total}")

    for status in STATUSES:
        count = sum(1 for task in tasks if task.status == status)
        print(f"  {status}: {count}")

    completed = sum(1 for task in tasks if task.status == "დასრულებული")
    print(f"შესრულებულია: {completed / total * 100:.0f}%")
    print(f"ვადაგადაცილებული: {sum(1 for task in tasks if task.is_overdue())}")

    projects = {}
    for task in tasks:
        projects[task.project] = projects.get(task.project, 0) + 1
    print("პროექტების მიხედვით:")
    for project, count in projects.items():
        print(f"  {project}: {count}")


# ---------- მთავარი მენიუ ----------

MENU = {
    "1": ("ყველა დავალება", show_all_tasks),
    "2": ("დავალების დამატება", add_task),
    "3": ("დავალების რედაქტირება", edit_task),
    "4": ("სტატუსის შეცვლა", change_status),
    "5": ("დავალების წაშლა", delete_task),
    "6": ("ძებნა", search_tasks),
    "7": ("ფილტრი (სტატუსი / პროექტი)", filter_tasks),
    "8": ("დალაგება (დედლაინი / პრიორიტეტი)", sort_tasks),
    "9": ("ვადაგადაცილებული დავალებები", show_overdue),
    "10": ("სტატისტიკა", show_statistics),
}


def main():
    try:
        tasks = load_tasks()
    except json.JSONDecodeError:
        print("tasks.json-ში არასწორი JSON წერია.")
        return
    except (ValueError, OSError) as error:
        print(f"დავალებების ჩატვირთვა ვერ მოხერხდა: {error}")
        return

    overdue_count = sum(1 for task in tasks if task.is_overdue())
    if overdue_count:
        print(f"⚠ გაქვს {overdue_count} ვადაგადაცილებული დავალება (იხ. მენიუს პუნქტი 9)")

    while True:
        print("\n===== Task Manager =====")
        for key, (title, action) in MENU.items():
            print(f"{key}. {title}")
        print("0. გასვლა")

        choice = input("აირჩიე მოქმედება: ").strip()
        print()
        if choice == "0":
            print("ნახვამდის! 👋")
            break
        if choice in MENU:
            title, action = MENU[choice]
            action(tasks)
        else:
            print("არასწორი არჩევანი")


if __name__ == "__main__":
    main()
