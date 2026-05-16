import json
import sys
from pathlib import Path


def get_tasks_file():
    """Return the tasks.json path next to the script or packaged exe."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).with_name("tasks.json")

    return Path(__file__).with_name("tasks.json")


TASKS_FILE = get_tasks_file()


def load_tasks():
    """Read tasks from tasks.json. Return an empty list if the file is missing or invalid."""
    if not TASKS_FILE.exists():
        return []

    try:
        with TASKS_FILE.open("r", encoding="utf-8") as file:
            tasks = json.load(file)
    except json.JSONDecodeError:
        print("警告：tasks.json 内容格式错误，已使用空任务列表继续运行。")
        return []
    except OSError as error:
        print(f"读取任务文件失败：{error}")
        return []

    if not isinstance(tasks, list):
        print("警告：tasks.json 数据格式不是列表，已使用空任务列表继续运行。")
        return []

    return tasks


def save_tasks(tasks):
    """Save all tasks to tasks.json."""
    try:
        with TASKS_FILE.open("w", encoding="utf-8") as file:
            json.dump(tasks, file, ensure_ascii=False, indent=4)
    except OSError as error:
        print(f"保存任务失败：{error}")


def split_by_separators(text):
    """Split text by English comma, Chinese comma, or Chinese enumeration comma."""
    normalized_text = text.replace("，", ",").replace("、", ",")
    return normalized_text.split(",")


def display_tasks(task_items, empty_message):
    """Display task items with their original indexes."""
    if not task_items:
        print(empty_message)
        return

    for index, task in task_items:
        status = "完成" if task.get("done") else "未完成"
        title = task.get("title", "未命名任务")
        print(f"{index}. [{status}] {title}")


def pause_before_return():
    """Wait for the user before returning to the main menu."""
    input("按 Enter 返回主菜单...")


def show_tasks(tasks):
    """Display all tasks with their index and completion status."""
    print("\n任务列表：")
    task_items = list(enumerate(tasks, start=1))
    display_tasks(task_items, "当前没有任务。")


def show_tasks_and_pause(tasks):
    """Display all tasks and wait before returning to the main menu."""
    show_tasks(tasks)
    pause_before_return()


def search_tasks(tasks):
    """Search tasks by keyword in the task title."""
    if not tasks:
        print("当前没有任务。")
        return

    keyword = input("请输入搜索关键词：").strip()
    if not keyword:
        print("关键词不能为空。")
        return

    keyword_lower = keyword.lower()
    found_tasks = []

    for index, task in enumerate(tasks, start=1):
        title = task.get("title", "未命名任务")
        if keyword_lower in title.lower():
            found_tasks.append((index, task))

    print("\n搜索结果：")
    display_tasks(found_tasks, "没有找到相关任务")
    pause_before_return()


def display_filtered_tasks(tasks, status):
    """Display tasks filtered by completion status while keeping original indexes."""
    found_tasks = []

    for index, task in enumerate(tasks, start=1):
        if task.get("done") == status:
            found_tasks.append((index, task))

    print("\n筛选结果：")
    display_tasks(found_tasks, "没有符合条件的任务。")


def view_tasks(tasks):
    """Show a secondary menu for viewing tasks."""
    if not tasks:
        print("当前没有任务。")
        pause_before_return()
        return

    print("\n查看任务")
    print("1. 查看全部任务")
    print("2. 只看未完成任务")
    print("3. 只看已完成任务")
    print("4. 返回主菜单")

    choice = input("请选择查看方式：").strip()

    if choice == "1":
        show_tasks(tasks)
        pause_before_return()
    elif choice == "2":
        display_filtered_tasks(tasks, False)
        pause_before_return()
    elif choice == "3":
        display_filtered_tasks(tasks, True)
        pause_before_return()
    elif choice == "4":
        return
    else:
        print("输入非法，请输入 1-4 之间的数字。")
        pause_before_return()


def add_task(tasks):
    """Ask the user for one or more task titles and add them to the task list."""
    print("请输入任务内容，每行一个任务，直接按 Enter 结束：")
    titles = []

    while True:
        title = input("> ").strip()
        if not title:
            break

        titles.append(title)

    if not titles:
        print("任务内容不能为空。")
        return

    for title in titles:
        tasks.append({"title": title, "done": False})

    save_tasks(tasks)
    print(f"已添加 {len(titles)} 个任务。")
    show_tasks_and_pause(tasks)


def get_task_indexes(tasks):
    """Read one or more task numbers and convert them to valid list indexes."""
    if not tasks:
        print("当前没有任务可操作。")
        return []

    show_tasks(tasks)
    user_input = input("请输入任务编号，多个编号用逗号分隔，输入 q 取消：").strip()

    if user_input.lower() == "q":
        print("已取消操作。")
        return []

    if not user_input:
        print("任务编号不能为空。")
        return []

    task_indexes = []
    task_numbers = split_by_separators(user_input)

    for task_number_text in task_numbers:
        task_number_text = task_number_text.strip()
        if not task_number_text:
            print("输入非法，请使用逗号分隔任务编号。")
            return []

        try:
            task_number = int(task_number_text)
        except ValueError:
            print("输入非法，请输入数字编号。")
            return []

        if task_number < 1 or task_number > len(tasks):
            print(f"任务编号不存在：{task_number}")
            return []

        task_index = task_number - 1
        if task_index not in task_indexes:
            task_indexes.append(task_index)

    return task_indexes


def complete_task(tasks):
    """Mark one or more selected tasks as completed."""
    task_indexes = get_task_indexes(tasks)
    if not task_indexes:
        return

    completed_count = 0

    for task_index in task_indexes:
        if tasks[task_index].get("done"):
            print(f"任务 {task_index + 1} 已经是完成状态。")
            continue

        tasks[task_index]["done"] = True
        completed_count += 1

    if completed_count == 0:
        print("没有需要标记的任务。")
        return

    save_tasks(tasks)
    print(f"已标记 {completed_count} 个任务为完成。")
    show_tasks_and_pause(tasks)


def delete_task(tasks):
    """Delete one or more selected tasks from the task list."""
    task_indexes = get_task_indexes(tasks)
    if not task_indexes:
        return

    deleted_tasks = []

    for task_index in sorted(task_indexes, reverse=True):
        deleted_tasks.append(tasks.pop(task_index))

    save_tasks(tasks)
    print(f"已删除 {len(deleted_tasks)} 个任务。")
    show_tasks_and_pause(tasks)


def show_menu():
    """Display the main menu."""
    print("\nTodo 管理器")
    print("1. 添加任务")
    print("2. 查看任务")
    print("3. 搜索任务")
    print("4. 标记任务完成")
    print("5. 删除任务")
    print("6. 退出")


def main():
    """Run the Todo manager command-line program."""
    tasks = load_tasks()

    while True:
        show_menu()
        choice = input("请选择操作：").strip()

        if choice == "1":
            add_task(tasks)
        elif choice == "2":
            view_tasks(tasks)
        elif choice == "3":
            search_tasks(tasks)
        elif choice == "4":
            complete_task(tasks)
        elif choice == "5":
            delete_task(tasks)
        elif choice == "6":
            print("已退出 Todo 管理器。")
            break
        else:
            print("输入非法，请输入 1-6 之间的数字。")


if __name__ == "__main__":
    main()
