import unittest
import shutil
from pathlib import Path

from generator.logic import validate_inputs, create_project_structure, ValidationError


class TestProjectGeneratorLogic(unittest.TestCase):
    
    def setUp(self):
        """Creates a temporary directory for testing."""
        self.test_dir = Path("temp_test_projects")
        self.test_dir.mkdir(parents=True, exist_ok=True)


    def tearDown(self):
        """Clean up: removes the temporary directory."""
        if self.test_dir.exists():
            # shutil.rmtree works with pathlib.Path objects
            shutil.rmtree(self.test_dir)


    # Validation Tests (Using self.assertRaises for Exception Handling)

    def test_validate_inputs_empty_name(self):
        """Tests that a ValidationError is raised for an empty project name."""
        # using self.assertRaises to check for the specific exception type
        with self.assertRaisesRegex(ValidationError, "Project name cannot be empty"):
            validate_inputs("", str(self.test_dir))

    def test_validate_inputs_whitespace_name(self):
        """Tests that a ValidationError is raised for a project name that is only whitespace."""
        with self.assertRaisesRegex(ValidationError, "Project name cannot be empty"):
            validate_inputs("   ", str(self.test_dir))

    def test_validate_inputs_empty_folder(self):
        """Tests that a ValidationError is raised for an empty target folder."""
        with self.assertRaisesRegex(ValidationError, "You must select a target folder"):
            validate_inputs("myproject", "")

    def test_validate_inputs_project_already_exists(self):
        """Tests that a ValidationError is raised when the target folder already exists."""
        
        # 1: creating the target project folder manually
        existing_path = self.test_dir / "existing_app"
        existing_path.mkdir()

        # 2: asserting that validation raises the error
        with self.assertRaisesRegex(ValidationError, "already exists in that location"):
            validate_inputs("existing_app", str(self.test_dir))

    def test_validate_inputs_valid(self):
        """Tests that valid inputs do not raise an exception."""
        # if no exception is raised, the test passes
        validate_inputs("my_new_project", str(self.test_dir))
        # also test with some spaces in the name, which should be stripped by logic.py
        validate_inputs(" another_app ", str(self.test_dir))


    # Creation Tests (Using pathlib.Path for checks)

    def test_create_project_structure_minimal(self):
        """Tests creation with minimal (src and app.py) options selected."""
        project_name = "minimal_app"
        project_location = str(self.test_dir)
        default_folders = {"src": True, "tests": False, "data": False, "docs": False}
        default_files = {"app": True, "readme": False, "requirements": False}
        custom_folders = []
        custom_files = []

        # running the function
        project_path_str = create_project_structure(
            project_name,
            project_location,
            default_folders,
            default_files,
            custom_folders,
            custom_files
        )
        project_path = Path(project_path_str)

        # checking existence using Path.exists()
        self.assertTrue(project_path.exists())
        self.assertTrue((project_path / "src" / project_name).exists())
        self.assertTrue((project_path / "app.py").exists())

        # checking non-existence
        self.assertFalse((project_path / "tests").exists())
        self.assertFalse((project_path / "requirements.txt").exists())

    def test_create_project_structure_full_with_custom(self):
        """Tests creation with all options, including custom entries and nesting."""
        project_name = "full_custom_app"
        project_location = str(self.test_dir)
        default_folders = {"src": True, "tests": True, "data": True, "docs": True}
        default_files = {"app": True, "readme": True, "requirements": True}
        custom_folders = ["config", "scripts/deploy"]
        custom_files = ["config.ini", "utility.py", "scripts/run.sh"]

        # running the function
        project_path_str = create_project_structure(
            project_name,
            project_location,
            default_folders,
            default_files,
            custom_folders,
            custom_files
        )
        project_path = Path(project_path_str)

        # checking default folders
        self.assertTrue((project_path / "src" / project_name).exists())
        self.assertTrue((project_path / "tests").exists())
        self.assertTrue((project_path / "data").exists())
        self.assertTrue((project_path / "docs").exists())
        
        # checking default files content (using the new pathlib file functions)
        self.assertTrue((project_path / "app.py").read_text().startswith("print"))
        self.assertTrue((project_path / "requirements.txt").exists())

        # checking custom folders (including nested)
        self.assertTrue((project_path / "config").exists())
        self.assertTrue((project_path / "scripts" / "deploy").exists())

        # checking custom files (including file with no extension and nested)
        self.assertTrue((project_path / "config.ini").exists())
        self.assertTrue((project_path / "utility.py").exists()) # ensure_extension added .py
        self.assertTrue((project_path / "scripts" / "run.sh").exists())

    def test_create_project_structure_no_src_nesting(self):
        """Tests that src folder is created but without the inner subfolder if src is not selected."""
        project_name = "no_src_nesting"
        project_location = str(self.test_dir)
        default_folders = {"src": False, "tests": True, "data": False, "docs": False}
        default_files = {}
        custom_folders = ["src"] 
        custom_files = []

        project_path_str = create_project_structure(
            project_name, project_location, default_folders, default_files, custom_folders, custom_files
        )
        project_path = Path(project_path_str)

        # should exist because user added "src" to custom folders
        self.assertTrue((project_path / "src").exists())
        # should NOT exist because the default "src" option was unchecked
        self.assertFalse((project_path / "src" / project_name).exists())


if __name__ == '__main__':
    unittest.main()