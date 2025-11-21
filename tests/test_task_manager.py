import unittest
import json
from pathlib import Path
from core.task_manager import TaskManager

class TestTaskManager(unittest.TestCase):
    def setUp(self):
        self.task_list_name = "test_task_list"
        self.created_by = "test_user"
        self.task_lists_dir = Path("test_task_lists")
        self.task_manager = TaskManager(self.task_list_name, self.created_by, self.task_lists_dir)
        self.task_list_file = self.task_lists_dir / f"{self.task_list_name}.json"

    def tearDown(self):
        if self.task_list_file.exists():
            self.task_list_file.unlink()
        if self.task_lists_dir.exists():
            self.task_lists_dir.rmdir()

    def test_load_or_create_task_list_creates_new_list(self):
        if self.task_list_file.exists():
            self.task_list_file.unlink()
        self.task_manager = TaskManager(self.task_list_name, self.created_by, self.task_lists_dir)
        self.assertTrue(self.task_list_file.exists())
        task_list = self.task_manager.task_list
        self.assertEqual(task_list["name"], self.task_list_name)
        self.assertEqual(task_list["created_by"], self.created_by)
        self.assertEqual(task_list["tasks"], [])

    def test_load_or_create_task_list_loads_existing_list(self):
        # Create a task list file manually
        task_list_data = {
            "name": self.task_list_name,
            "version": "1.0",
            "created_by": self.created_by,
            "created_on": "2025-10-06T12:00:00",
            "tasks": [{"task_id": "1", "subject": "Test Task", "description": "Test Description"}]
        }
        with open(self.task_list_file, 'w') as f:
            json.dump(task_list_data, f)

        task_manager = TaskManager(self.task_list_name, self.created_by, self.task_lists_dir)
        self.assertEqual(task_manager.task_list, task_list_data)

    def test_add_task(self):
        subject = "New Task"
        description = "This is a new task."
        task = self.task_manager.add_task(subject, description)
        self.assertEqual(task["subject"], subject)
        self.assertEqual(task["description"], description)
        self.assertEqual(len(self.task_manager.task_list["tasks"]), 1)

        subject = "Second Task"
        description = "This is a new second task."
        second_task = self.task_manager.add_task(subject, description)
        self.assertEqual(second_task["subject"], subject)
        self.assertEqual(second_task["description"], description)
        self.assertEqual(len(self.task_manager.task_list["tasks"]), 2)

    def test_get_task(self):
        task = self.task_manager.add_task("Test Task", "Test Description")
        retrieved_task = self.task_manager.get_task(task["task_id"])
        self.assertEqual(retrieved_task, task)

    def test_get_task_not_found(self):
        retrieved_task = self.task_manager.get_task("non_existent_id")
        self.assertIsNone(retrieved_task)

    def test_update_task(self):
        task = self.task_manager.add_task("Test Task", "Test Description")
        updates = {"subject": "Updated Task", "status": "In Progress"}
        updated_task = self.task_manager.update_task(task["task_id"], **updates)
        self.assertEqual(updated_task["subject"], "Updated Task")
        self.assertEqual(updated_task["status"], "In Progress")

    def test_update_task_not_found(self):
        updated_task = self.task_manager.update_task("non_existent_id", subject="Updated Task")
        self.assertIsNone(updated_task)

    def test_delete_task(self):
        task = self.task_manager.add_task("Test Task", "Test Description")
        self.assertTrue(self.task_manager.delete_task(task["task_id"]))
        self.assertEqual(len(self.task_manager.task_list["tasks"]), 0)

    def test_delete_task_not_found(self):
        self.assertFalse(self.task_manager.delete_task("non_existent_id"))

    def test_add_comment(self):
        task = self.task_manager.add_task("Test Task", "Test Description")
        comment = "This is a comment."
        comment_data = self.task_manager.add_comment(task["task_id"], comment)
        self.assertEqual(comment_data["comment"], comment)
        self.assertEqual(len(self.task_manager.get_task(task["task_id"])["comments"]), 1)

    def test_add_comment_task_not_found(self):
        comment_data = self.task_manager.add_comment("non_existent_id", "This is a comment.")
        self.assertIsNone(comment_data)

if __name__ == '__main__':
    unittest.main()
