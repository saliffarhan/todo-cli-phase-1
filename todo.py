"""
Module for managing tasks in the TODO application.
Contains the Task dataclass and functions for task management.
"""

from dataclasses import dataclass, field
from typing import List, Optional
import time


@dataclass
class Task:
    """
    Represents a single TODO item in the application with enhanced organization features.

    Attributes:
        id: Unique identifier for the task, auto-incremented starting from 1
        title: Brief title/description of the task (required, non-empty)
        description: Detailed description of the task (optional, can be empty)
        completed: Status indicator showing if the task is completed (default: False)
        priority: Priority level of the task (values: 'high', 'medium', 'low'; default: 'medium')
        tags: Categories/labels associated with the task (default: empty list)
        created_at: Timestamp of when the task was created (default: current time)
    """
    id: int
    title: str
    description: str
    completed: bool = False
    priority: str = "medium"  # 'high', 'medium', 'low'
    tags: List[str] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)


# Global variables for in-memory storage
task_list: List[Task] = []
next_id: int = 1


def add_task(title: str, description: str = "", priority: str = "medium", tags: List[str] = None) -> Task:
    """
    Adds a new task to the task list with auto-generated ID.

    Args:
        title: The title of the task (required, non-empty)
        description: The description of the task (optional)
        priority: The priority level of the task (default: "medium")
        tags: The list of tags for the task (default: empty list)

    Returns:
        The newly created Task object

    Raises:
        ValueError: If title is empty or contains only whitespace, or if priority is invalid
    """
    global next_id

    # Validate input
    if not title or not title.strip():
        raise ValueError("Title cannot be empty")
    
    if priority not in ["high", "medium", "low"]:
        raise ValueError("Priority must be one of: high, medium, low")
    
    if tags is None:
        tags = []

    # Create new task with auto-incremented ID
    new_task = Task(
        id=next_id, 
        title=title.strip(), 
        description=description.strip(),
        priority=priority,
        tags=tags.copy()
    )
    task_list.append(new_task)

    # Increment ID for next task
    next_id += 1

    return new_task


def list_tasks() -> List[Task]:
    """
    Returns all tasks in the task list.

    Returns:
        A list of all Task objects
    """
    return task_list


def mark_task(task_id: int) -> Optional[Task]:
    """
    Toggles the completion status of a task by ID.

    Args:
        task_id: The ID of the task to mark

    Returns:
        The updated Task object if found, None otherwise
    """
    for task in task_list:
        if task.id == task_id:
            task.completed = not task.completed
            return task
    return None


def update_task(task_id: int, title: str = None, description: str = None, priority: str = None, tags: List[str] = None) -> Optional[Task]:
    """
    Updates the title, description, priority, or tags of a task by ID.

    Args:
        task_id: The ID of the task to update
        title: The new title (optional)
        description: The new description (optional)
        priority: The new priority (optional)
        tags: The new list of tags (optional)

    Returns:
        The updated Task object if found, None otherwise

    Raises:
        ValueError: If title is provided but is empty or contains only whitespace, or if priority is invalid
    """
    for task in task_list:
        if task.id == task_id:
            # Validate title if provided
            if title is not None:
                if not title or not title.strip():
                    raise ValueError("Title cannot be empty")
                task.title = title.strip()

            # Update description if provided
            if description is not None:
                task.description = description.strip()
            
            # Update priority if provided
            if priority is not None:
                if priority not in ["high", "medium", "low"]:
                    raise ValueError("Priority must be one of: high, medium, low")
                task.priority = priority
            
            # Update tags if provided
            if tags is not None:
                task.tags = tags.copy()

            return task
    return None


def delete_task(task_id: int) -> bool:
    """
    Deletes a task by ID from the task list.

    Args:
        task_id: The ID of the task to delete

    Returns:
        True if the task was found and deleted, False otherwise
    """
    global task_list
    initial_length = len(task_list)

    # Filter out the task with the given ID
    task_list = [task for task in task_list if task.id != task_id]

    # Return True if a task was removed
    return len(task_list) < initial_length


def get_task_by_id(task_id: int) -> Optional[Task]:
    """
    Retrieves a task by its ID.

    Args:
        task_id: The ID of the task to retrieve

    Returns:
        The Task object if found, None otherwise
    """
    for task in task_list:
        if task.id == task_id:
            return task
    return None


def search_tasks(keyword: str) -> List[Task]:
    """
    Finds tasks that contain the keyword in title or description.

    Args:
        keyword: The keyword to search for (case-insensitive)

    Returns:
        A list of Task objects that contain the keyword in title or description
    """
    if not keyword:
        return []
    
    keyword_lower = keyword.lower()
    matching_tasks = []
    
    for task in task_list:
        if (keyword_lower in task.title.lower()) or (keyword_lower in task.description.lower()):
            matching_tasks.append(task)
    
    return matching_tasks


def validate_input(input_str: str) -> bool:
    """
    Validates that an input string is not empty or only whitespace.

    Args:
        input_str: The input string to validate

    Returns:
        True if the input is valid (not empty/whitespace), False otherwise
    """
    return bool(input_str and input_str.strip())


def filter_tasks(status: str = None, priority: str = None, tags: List[str] = None) -> List[Task]:
    """
    Filters tasks based on status, priority, and tags.

    Args:
        status: Filter by completion status ('pending', 'completed', 'all') - default is 'all'
        priority: Filter by priority ('high', 'medium', 'low') - default is None (no filter)
        tags: Filter by tags (list of tag strings) - default is None (no filter)

    Returns:
        A list of Task objects that match all specified criteria
    """
    filtered_tasks = []
    
    for task in task_list:
        # Check status filter
        if status is not None:
            if status == 'pending' and task.completed:
                continue
            elif status == 'completed' and not task.completed:
                continue
            elif status != 'all' and status not in ['pending', 'completed']:
                # Invalid status, return empty list
                continue
        
        # Check priority filter
        if priority is not None and task.priority != priority:
            continue
        
        # Check tags filter
        if tags is not None:
            # Need to match at least one tag from the filter list
            if not any(tag in task.tags for tag in tags):
                continue
        
        filtered_tasks.append(task)
    
    return filtered_tasks


def sort_tasks(tasks: List[Task], by: str = 'created') -> List[Task]:
    """
    Sorts tasks based on the specified criteria.

    Args:
        tasks: The list of tasks to sort
        by: The sorting criteria ('priority', 'title', 'created') - default is 'created'

    Returns:
        A list of Task objects sorted according to the specified criteria
    """
    if by == 'priority':
        # Define priority order: high=3, medium=2, low=1
        priority_order = {'high': 3, 'medium': 2, 'low': 1}
        return sorted(tasks, key=lambda task: priority_order.get(task.priority, 0), reverse=True)
    elif by == 'title':
        return sorted(tasks, key=lambda task: task.title.lower())
    elif by == 'created':
        return sorted(tasks, key=lambda task: task.created_at)
    else:
        # Default to created order if invalid sort option
        return sorted(tasks, key=lambda task: task.created_at)