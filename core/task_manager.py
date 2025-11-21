import json
import uuid
from datetime import datetime
from pathlib import Path

class TaskManager:
    """
    A class to manage tasks, including creating, loading, and updating task lists.
    """
    def __init__(self, task_list_name, created_by, task_lists_dir="task_lists"):
        self.task_lists_dir = Path(task_lists_dir)
        self.task_lists_dir.mkdir(exist_ok=True)
        self.task_list_name = task_list_name
        self.task_list_file = self.task_lists_dir / f"{task_list_name}.json"
        self.created_by = created_by
        self.task_list = self._load_or_create_task_list()

    def _load_or_create_task_list(self):
        """
        Loads a task list from a file or creates a new file with one if it doesn't exist.
        Returns a python representation of the task list.
        """
        if self.task_list_file.exists():
            with open(self.task_list_file, 'r') as f:
                return json.load(f)

        task_list = {
            "name": self.task_list_name,
            "version": "1.0",
            "created_by": self.created_by,
            "created_on": datetime.now().isoformat(),
            "tasks": []
        }
        with open(self.task_list_file, 'w') as f:
            json.dump(task_list, f, indent=4)
        return task_list


    def save_task_list(self):
        """
        Saves the current task list to its JSON file.
        """
        with open(self.task_list_file, 'w') as f:
            json.dump(self.task_list, f, indent=4)

    def add_task(self, subject, description, priority="Medium", status="Open"):
        """
        Adds a new task to the task list. Returns the added task.
        """
        task = {
            "task_id": str(uuid.uuid4()),
            "subject": subject,
            "description": description,
            "status": status,
            "date_created": datetime.now().isoformat(),
            "priority": priority,
            "comments": []
        }
        self.task_list["tasks"].append(task)
        self.save_task_list()
        return task

    def get_task(self, task_id):
        """
        Retrieves a task by its ID. Returns None if the task is not found.
        """
        for task in self.task_list["tasks"]:
            if task["task_id"] == task_id:
                return task
        return None

    def update_task(self, task_id, **updates):
        """
        Updates an existing task. Returns None if the task is not found.
        """
        task = self.get_task(task_id)
        if task:
            task.update(updates)
            self.save_task_list()
            return task
        return None

    def delete_task(self, task_id):
        """
        Deletes a task from the task list. Returns True if the task was deleted, False otherwise.
        """
        task = self.get_task(task_id)
        if task:
            self.task_list["tasks"].remove(task)
            self.save_task_list()
            return True
        return False

    def add_comment(self, task_id, comment):
        """
        Adds a comment to a task. Returns None if the task is not found.
        """
        task = self.get_task(task_id)
        if task:
            comment_data = {
                "comment": comment,
                "timestamp": datetime.now().isoformat()
            }
            task["comments"].append(comment_data)
            self.save_task_list()
            return comment_data
        return None
