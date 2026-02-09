"""
Main entry point for the TODO application.
Implements the command loop interface for user interaction with enhanced features.
"""

import sys
import re
from typing import Optional, List
from todo import (
    add_task, list_tasks, mark_task, update_task, delete_task,
    get_task_by_id, Task, search_tasks, filter_tasks, sort_tasks
)


def display_help():
    """Display help information with available commands."""
    print("\nAvailable commands:")
    print("  add [--prio high|medium|low] [--tag tag1] [--tag tag2] \"Title\" \"Description\"")
    print("  list [--filter pending|completed|all] [--prio high|medium|low] [--tag tag1] [--sort prio|alpha|created]")
    print("  update <id> [--prio high|medium|low] [--tag tag1] [--remove-tag tag2]")
    print("  delete <id>  - Delete a task by ID")
    print("  mark <id>    - Toggle task completion status by ID")
    print("  search <keyword> - Search tasks by keyword in title or description")
    print("  help         - Show this help message")
    print("  exit/quit    - Exit the application")


def display_tasks(tasks: List[Task] = None):
    """Display tasks with proper formatting and status indicators."""
    if tasks is None:
        tasks = list_tasks()

    if not tasks:
        print("\nNo tasks found.")
        return

    print("\nYour tasks:")
    for task in tasks:
        status = "[x]" if task.completed else "[ ]"
        priority_display = f"({task.priority.capitalize()})" if task.priority else ""
        tags_display = f"[{', '.join(task.tags)}]" if task.tags else ""
        
        # Combine priority and tags in brackets if both exist
        extra_info = []
        if priority_display:
            extra_info.append(priority_display)
        if tags_display:
            extra_info.append(tags_display)
        
        extra_str = " ".join(extra_info) if extra_info else ""
        
        if extra_str:
            print(f"{status} {extra_str} {task.id}. {task.title}")
        else:
            print(f"{status} {task.id}. {task.title}")
            
        if task.description:
            print(f"      {task.description}")


def parse_add_command(args: str) -> tuple:
    """Parse arguments for the add command including flags."""
    # Define regex patterns for flags
    prio_pattern = r"--prio\s+(high|medium|low)"
    tag_pattern = r"--tag\s+(\w+)"
    
    # Extract priority
    priority_match = re.search(prio_pattern, args)
    priority = priority_match.group(1) if priority_match else "medium"
    
    # Extract tags
    tag_matches = re.findall(tag_pattern, args)
    tags = tag_matches if tag_matches else []
    
    # Remove flags from the string to get title and description
    cleaned_args = re.sub(r"--\w+\s+\w+", "", args).strip()
    
    # Extract title and description using quotes
    title_desc_pattern = r'"([^"]*)"(?:\s+"([^"]*)")?'
    match = re.search(title_desc_pattern, cleaned_args)
    
    if match:
        title = match.group(1) if match.group(1) else ""
        description = match.group(2) if match.group(2) else ""
    else:
        # If no quotes, treat the entire remaining string as title
        title = cleaned_args
        description = ""
    
    return title.strip(), description.strip(), priority, tags


def add_new_task(args: str = ""):
    """Handle adding a new task with user prompts or command line args."""
    try:
        if args:
            # Parse command line arguments
            title, description, priority, tags = parse_add_command(args)
        else:
            # Interactive mode
            print("\nEnter task details:")
            title = input("Title: ").strip()
            if not title:
                print("Error: Title cannot be empty.")
                return
            description = input("Description: ").strip()
            priority = input("Priority (high/medium/low) [medium]: ").strip() or "medium"
            tags_input = input("Tags (comma-separated) []: ").strip()
            tags = [tag.strip() for tag in tags_input.split(",") if tag.strip()] if tags_input else []
        
        # Validate priority
        if priority not in ["high", "medium", "low"]:
            print(f"Error: Invalid priority '{priority}'. Use high, medium, or low.")
            return
        
        new_task = add_task(title, description, priority, tags)
        print(f"Task added with ID: {new_task.id}")
    except ValueError as e:
        print(f"Error: {e}")


def parse_command_flags(args: str) -> tuple:
    """Parse flags from command arguments."""
    # Define regex patterns for flags
    filter_pattern = r"--filter\s+(pending|completed|all)"
    prio_pattern = r"--prio\s+(high|medium|low)"
    tag_pattern = r"--tag\s+(\w+)"
    sort_pattern = r"--sort\s+(prio|alpha|created)"
    
    # Extract filter
    filter_match = re.search(filter_pattern, args)
    status_filter = filter_match.group(1) if filter_match else None
    
    # Extract priority
    priority_match = re.search(prio_pattern, args)
    priority = priority_match.group(1) if priority_match else None
    
    # Extract tags
    tag_matches = re.findall(tag_pattern, args)
    tags = tag_matches if tag_matches else None
    
    # Extract sort option
    sort_match = re.search(sort_pattern, args)
    sort_option = sort_match.group(1) if sort_match else None
    
    return status_filter, priority, tags, sort_option


def handle_list_command(args: str = ""):
    """Handle the list command with optional filters and sorting."""
    if args:
        status_filter, priority, tags, sort_option = parse_command_flags(args)
    else:
        status_filter = priority = tags = sort_option = None
    
    # Apply filters
    filtered_tasks = filter_tasks(status=status_filter, priority=priority, tags=tags)
    
    # Apply sorting
    if sort_option:
        sorted_tasks = sort_tasks(filtered_tasks, by=sort_option)
    else:
        sorted_tasks = filtered_tasks  # Default order
    
    display_tasks(sorted_tasks)


def handle_search_command(keyword: str):
    """Handle the search command."""
    if not keyword:
        print("Usage: search <keyword>")
        return
    
    results = search_tasks(keyword)
    if results:
        print(f"\nSearch results for '{keyword}':")
        display_tasks(results)
    else:
        print(f"No tasks found matching '{keyword}'.")


def handle_update_command(args: str):
    """Handle the update command with optional flags."""
    if not args:
        print("Usage: update <id> [--prio high|medium|low] [--tag tag1] [--remove-tag tag2]")
        return
    
    # Extract task ID
    parts = args.split()
    if not parts:
        print("Usage: update <id> [--prio high|medium|low] [--tag tag1] [--remove-tag tag2]")
        return
    
    try:
        task_id = int(parts[0])
    except ValueError:
        print("Invalid task ID. Please enter a number.")
        return
    
    # Parse flags
    status_filter, priority, tags, sort_option = parse_command_flags(args)
    
    # Check for remove-tag flag separately
    remove_tag_pattern = r"--remove-tag\s+(\w+)"
    remove_tags = re.findall(remove_tag_pattern, args)
    
    # Get the current task
    current_task = get_task_by_id(task_id)
    if not current_task:
        print(f"Task with ID {task_id} not found.")
        return
    
    # Update tags if needed
    final_tags = current_task.tags.copy() if current_task.tags else []
    if tags:
        final_tags.extend(tags)
    if remove_tags:
        for tag_to_remove in remove_tags:
            if tag_to_remove in final_tags:
                final_tags.remove(tag_to_remove)
    
    # Update the task
    try:
        updated_task = update_task(
            task_id=task_id,
            priority=priority,
            tags=final_tags
        )
        if updated_task:
            print("Task updated successfully")
        else:
            print("Failed to update task")
    except ValueError as e:
        print(f"Error: {e}")


def handle_command(command: str):
    """Process a single command from the user."""
    parts = command.strip().split(maxsplit=1)
    if not parts:
        return

    cmd = parts[0].lower()
    args = parts[1] if len(parts) > 1 else ""

    if cmd == "add":
        add_new_task(args)
    elif cmd == "list":
        handle_list_command(args)
    elif cmd == "search":
        handle_search_command(args.strip())
    elif cmd == "mark":
        if not args:
            print("Usage: mark <id>")
            return

        try:
            task_id = int(args)
            task = mark_task(task_id)
            if task:
                status = "complete" if task.completed else "incomplete"
                print(f"Task {task_id} marked as {status}")
            else:
                print(f"Task with ID {task_id} not found.")
        except ValueError:
            print("Invalid task ID. Please enter a number.")
    elif cmd == "update":
        handle_update_command(args)
    elif cmd == "delete":
        if not args:
            print("Usage: delete <id>")
            return

        try:
            task_id = int(args)
            deleted = delete_task(task_id)
            if deleted:
                print(f"Task {task_id} deleted successfully")
            else:
                print(f"Task with ID {task_id} not found.")
        except ValueError:
            print("Invalid task ID. Please enter a number.")
    elif cmd == "help":
        display_help()
    elif cmd in ["exit", "quit"]:
        print("Goodbye!")
        sys.exit(0)
    else:
        print(f"Unknown command: {cmd}. Type 'help' for available commands.")


def main():
    """Main application loop."""
    print("Welcome to the Enhanced TODO application!")
    print("Type 'help' for available commands or 'exit' to quit.")

    while True:
        try:
            command = input("\n> ").strip()
            if not command:
                continue

            handle_command(command)
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            sys.exit(0)
        except EOFError:
            print("\n\nGoodbye!")
            sys.exit(0)


if __name__ == "__main__":
    main()