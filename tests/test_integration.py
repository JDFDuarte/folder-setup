import unittest
from unittest.mock import patch, MagicMock
import tkinter as tk
import shutil
import os
import stat
import time
import gc # garbage collection
from pathlib import Path

from generator.gui import ProjectGeneratorGUI
from generator.logic import ValidationError 


# ___ Helper Function: Handles OS-Level Permission Errors ___
def handle_access_error(func, path, exc_info):
    """Used by rmtree to set file writable and retry."""
    if not os.access(path, os.W_OK):
        # changing permissions to be writable
        os.chmod(path, stat.S_IWUSR)
        try:
            # retrying the function (e.g., os.remove or os.rmdir)
            func(path)
        except Exception:
            # if still fails after chmod, re-raise the original error
            raise exc_info[1]
    else:
        # re-raises for other errors
        raise exc_info[1]

# ___ Helper Function: Safe Directory Removal with Retries ___
def safe_remove_dir(path):
    """Recursively deletes a directory, applying retries for Windows locks."""
    path = Path(path)
    if not path.exists():
        return
    
    #  retry loop against transient OS locks
    for i in range(5): 
        try:
            shutil.rmtree(path.as_posix(), ignore_errors=False, onerror=handle_access_error)
            return
        except PermissionError:
            # introducing increasing delay before the next retry
            time.sleep(0.05 * (i + 1)) 
            continue
        except Exception:
            raise # raising other non-PermissionErrors
    
    # if all retries fail (which should be extremely rare now), 
    # try one last time, ignoring errors.
    print(f"\n[CLEANUP WARNING] Failed to fully remove {path.name} after retries. Ignoring final errors.")
    shutil.rmtree(path.as_posix(), ignore_errors=True)


# -----------------------------------------------------------

# defining correct patch targets (maintenance and referencing)
VALIDATE_PATCH = 'generator.gui.validate_inputs'
CREATE_PATCH = 'generator.gui.create_project_structure'
ASKYESNO_PATCH = 'tkinter.messagebox.askyesno'
SHOWWARNING_PATCH = 'tkinter.messagebox.showwarning'
SHOWERROR_PATCH = 'tkinter.messagebox.showerror'


class TestGUIIntegration(unittest.TestCase):
    
    def setUp(self):
        """Initialize the Tkinter root and the GUI instance."""
        self.root = tk.Tk()
        self.root.withdraw() 
        self.app = ProjectGeneratorGUI(self.root)
        
        self.test_dir = Path("temp_integration_tests")
        self.test_dir.mkdir(parents=True, exist_ok=True)
        self.app.folder_path_var.set(str(self.test_dir))

    def tearDown(self):
        """Clean up the Tkinter root and the temporary directory."""
        # destroying the root early to release resources
        self.root.destroy() 
        
        # processing pending Tkinter events *before* cleanup
        try:
            self.root.update_idletasks()
        except tk.TclError:
            pass # ignoring if the root is already fully destroyed

        # forcing garbage collection to clean up unused objects
        gc.collect() 
        
        # using the cleanup function with retries
        safe_remove_dir(self.test_dir)


    # Integration Tests

    @patch(SHOWWARNING_PATCH)
    @patch(VALIDATE_PATCH, side_effect=ValidationError("Mocked Name Error")) 
    def test_create_project_validation_failure(self, mock_validate, mock_showwarning):
        """
        Tests that when logic.validate_inputs raises a ValidationError,
        the GUI catches it and displays a warning messagebox.
        """
        self.app.project_name_var.set("") 
        self.app.create_project()
        
        mock_validate.assert_called_once()
        mock_showwarning.assert_called_once()
        self.assertIn("Validation Error", mock_showwarning.call_args[0][0])

    
    @patch(ASKYESNO_PATCH, return_value=False)
    @patch(CREATE_PATCH, return_value="C:/Mocked/Project/Path") 
    @patch(VALIDATE_PATCH, return_value=None) 
    def test_create_project_success_and_quit(self, mock_validate, mock_create, mock_askyesno):
        """
        Tests successful flow: project is created, success message shown, 
        user selects 'No' to quit, and the root window is destroyed.
        """
        self.app.root.destroy = MagicMock() # replacing the real destroy with a mock
        
        self.app.project_name_var.set("SuccessApp")
        self.app.custom_folders_listbox.insert(tk.END, "custom_folder_a")
        
        self.app.create_project()
        
        mock_validate.assert_called_once() 
        mock_create.assert_called_once()
        mock_askyesno.assert_called_once()
        self.app.root.destroy.assert_called_once() # verifying if mock destroy was called


    @patch(ASKYESNO_PATCH, return_value=True)
    @patch(CREATE_PATCH, return_value="C:/Mocked/Project/Path") 
    @patch(VALIDATE_PATCH, return_value=None) 
    def test_create_project_success_and_reset(self, mock_validate, mock_create, mock_askyesno):
        """
        Tests successful flow: user selects 'Yes' to continue, and the form is reset.
        """
        self.app.project_name_var.set("AppToClear")
        self.app.custom_folders_listbox.insert(tk.END, "should_be_removed")
        
        self.app.create_project()
        
        mock_validate.assert_called_once()
        mock_create.assert_called_once()
        mock_askyesno.assert_called_once()
        
        # checking that reset_form was executed
        self.assertEqual(self.app.project_name_var.get(), "") 
        self.assertEqual(self.app.custom_folders_listbox.size(), 0) 


    @patch(SHOWERROR_PATCH)
    @patch(VALIDATE_PATCH, return_value=None)
    @patch(CREATE_PATCH, side_effect=PermissionError("Mocked OS Error")) 
    def test_create_project_system_failure(self, mock_create, mock_validate, mock_showerror):
        """
        Tests that if the logic encounters a non-validation error (like a PermissionError),
        the GUI catches it and displays a system error messagebox.
        """
        self.app.create_project()
        
        mock_validate.assert_called_once()
        mock_create.assert_called_once()
        mock_showerror.assert_called_once()
        
        self.assertIn("System Error", mock_showerror.call_args[0][0])