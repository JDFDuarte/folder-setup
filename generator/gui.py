import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from generator.logic import create_project_structure, validate_inputs, ValidationError 


class ProjectGeneratorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Python Project Generator")
        self.root.minsize(500, 650) 

        # main variables
        self.project_name_var = tk.StringVar()
        self.folder_path_var = tk.StringVar()

        # default folder checkboxes
        self.src_var = tk.BooleanVar(value=True)
        self.tests_var = tk.BooleanVar(value=True)
        self.data_var = tk.BooleanVar(value=False)
        self.docs_var = tk.BooleanVar(value=False)

        # default file checkboxes
        self.app_var = tk.BooleanVar(value=True)
        self.readme_var = tk.BooleanVar(value=True)
        self.req_var = tk.BooleanVar(value=True)

        # custom entries storage
        self.custom_folders_listbox = None
        self.custom_files_listbox = None
        self.custom_folder_var = tk.StringVar()
        self.custom_file_var = tk.StringVar()

        self.setup_ui()

    def setup_ui(self):

        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # ___ Project Info ___
        section_info = ttk.LabelFrame(main_frame, text="Project Information")
        section_info.pack(fill="x", pady=10)

        ttk.Label(section_info, text="Project Name:").grid(row=0, column=0, sticky="w")
        ttk.Entry(section_info, textvariable=self.project_name_var).grid(row=0, column=1, sticky="ew")

        ttk.Label(section_info, text="Location:").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Entry(section_info, textvariable=self.folder_path_var).grid(row=1, column=1, sticky="ew")
        ttk.Button(section_info, text="Browse", command=self.browse_folder).grid(row=1, column=2, padx=5)

        section_info.columnconfigure(1, weight=1)

        # ___ Default Folders ___
        section_def_folders = ttk.LabelFrame(main_frame, text="Default Folders")
        section_def_folders.pack(fill="x", pady=10)

        ttk.Checkbutton(section_def_folders, text="src/", variable=self.src_var).pack(anchor="w")
        ttk.Checkbutton(section_def_folders, text="tests/", variable=self.tests_var).pack(anchor="w")
        ttk.Checkbutton(section_def_folders, text="data/", variable=self.data_var).pack(anchor="w")
        ttk.Checkbutton(section_def_folders, text="docs/", variable=self.docs_var).pack(anchor="w")

        # ___ Default Files ___
        section_def_files = ttk.LabelFrame(main_frame, text="Default Files")
        section_def_files.pack(fill="x", pady=10)

        ttk.Checkbutton(section_def_files, text="app.py", variable=self.app_var).pack(anchor="w")
        ttk.Checkbutton(section_def_files, text="README.md", variable=self.readme_var).pack(anchor="w")
        ttk.Checkbutton(section_def_files, text="requirements.txt", variable=self.req_var).pack(anchor="w")

        # ___ Custom Folders ___
        section_custom_folders = ttk.LabelFrame(main_frame, text="Custom Folders")
        section_custom_folders.pack(fill="x", pady=10)

        entry_folders = ttk.Entry(section_custom_folders, textvariable=self.custom_folder_var)
        entry_folders.pack(side="left", fill="x", expand=True)
        ttk.Button(section_custom_folders, text="Add", command=self.add_custom_folder).pack(side="left", padx=5)

        self.custom_folders_listbox = tk.Listbox(section_custom_folders, height=4)
        self.custom_folders_listbox.pack(fill="x", pady=5)

        # ___ Custom Files ___
        section_custom_files = ttk.LabelFrame(main_frame, text="Custom Files")
        section_custom_files.pack(fill="x", pady=10)

        file_entry = ttk.Entry(section_custom_files, textvariable=self.custom_file_var)
        file_entry.pack(side="left", fill="x", expand=True)

        # info icon (Tooltip)
        info_label = ttk.Label(section_custom_files, text="ⓘ", foreground="blue", cursor="question_arrow")
        info_label.pack(side="left", padx=5)

        ToolTip(info_label, "If no extension is given, '.py' will be added automatically.")

        ttk.Button(section_custom_files, text="Add", command=self.add_custom_file).pack(side="left", padx=5)

        self.custom_files_listbox = tk.Listbox(section_custom_files, height=4)
        self.custom_files_listbox.pack(fill="x", pady=5)


        # ___ Create Button ___
        ttk.Button(
            main_frame,
            text="Create Project",
            command=self.create_project
        ).pack(pady=20)


    def browse_folder(self):
        path = filedialog.askdirectory()
        if path:
            self.folder_path_var.set(path)

    def add_custom_folder(self):
        entry = self.custom_folder_var.get().strip()
        if entry:
            self.custom_folders_listbox.insert(tk.END, entry)
            self.custom_folder_var.set("")

    def add_custom_file(self):
        entry = self.custom_file_var.get().strip()
        if entry:
            self.custom_files_listbox.insert(tk.END, entry)
            self.custom_file_var.set("")

    def create_project(self):
        name = self.project_name_var.get().strip()
        location = self.folder_path_var.get().strip()

        # 1: collect settings 
        default_folders = {
            "src": self.src_var.get(),
            "tests": self.tests_var.get(),
            "data": self.data_var.get(),
            "docs": self.docs_var.get(),
        }

        default_files = {
            "app": self.app_var.get(),
            "readme": self.readme_var.get(),
            "requirements": self.req_var.get(),
        }

        custom_folders = [self.custom_folders_listbox.get(i)
                          for i in range(self.custom_folders_listbox.size())]

        custom_files = [self.custom_files_listbox.get(i)
                        for i in range(self.custom_files_listbox.size())]

        # 2: execution with error handling
        try:
            # A. Validation: If invalid, it raises a ValidationError and jumps to the first except block.
            validate_inputs(name, location)
            
            # B. Execution: Only runs if validation passes.
            project_path = create_project_structure(
                name,
                location,
                default_folders,
                default_files,
                custom_folders,
                custom_files
            )

            # C. Success:
            should_continue = messagebox.askyesno(
                "Success", 
                f"Project created successfully at:\n{project_path}\n\nDo you want to create another project?"
            )

            if should_continue:
                self.reset_form()
            else:
                self.root.destroy()

        except ValidationError as e:
            # catches user-specific input errors (e.g., empty name, folder exists)
            messagebox.showwarning("Validation Error", str(e))
            
        except Exception as e:
            # catches unexpected system/OS errors (e.g., Permission denied, Disk Full)
            messagebox.showerror("System Error", f"Failed to create project due to a system issue:\n{e}")


    def reset_form(self):
        """Clears specific inputs for a fresh project creation, keeping location."""
        self.project_name_var.set("")
        
        # clearing custom lists
        self.custom_folders_listbox.delete(0, tk.END)
        self.custom_files_listbox.delete(0, tk.END)
        
        # clearing entry vars (just in case text is lingering)
        self.custom_folder_var.set("")
        self.custom_file_var.set("")
        
        # Note: folder_path_var or checkboxes intentionally NOT cleaned
        # to allow rapid creation of multiple similar projects.


# ___ Tooltip ___
class ToolTip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tip_window = None
        widget.bind("<Enter>", self.show_tip)
        widget.bind("<Leave>", self.hide_tip)

    def show_tip(self, event=None):
        if self.tip_window:
            return

        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + 20

        self.tip_window = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.geometry(f"+{x}+{y}")

        label = tk.Label(
            tw,
            text=self.text,
            background="#ffffe0",
            relief="solid",
            borderwidth=1,
            justify="left",
            padx=5,
            pady=3,
            font=("Segoe UI", 9)
        )
        label.pack()
    
    def hide_tip(self, event=None):
        if self.tip_window:
            self.tip_window.destroy()
            self.tip_window = None


def run():
    root = tk.Tk()
    ProjectGeneratorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    run()