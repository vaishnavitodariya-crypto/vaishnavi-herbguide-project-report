
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os

# Database location
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "herbguide.db")

# Plant database columns
FIELDS = [
    "plant_name", "scientific_name", "benefits", "uses",
    "parts_used", "precautions", "recommended_amount",
    "how_to_use", "when_not_to_use", "side_effects",
    "category", "image_path", "source_reference"
]


def connect_db():
    return sqlite3.connect(DB_PATH)


class HerbGuide:

    def __init__(self, root):
        self.root = root
        self.root.title("HerbGuide - Medicinal Plant information system")
        self.root.geometry("1150x720")
        self.root.minsize(950, 600)
        self.root.configure(bg="#F3F7F2")

        self.selected_id = None

        self.setup_style()
        self.create_interface()
        self.load_plants()

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            rowheight=32,
            font=("Arial", 10),
            background="white",
            fieldbackground="white"
        )

        style.configure(
            "Treeview.Heading",
            font=("Arial", 10, "bold"),
            background="#DCEBDD"
        )

        style.configure(
            "TCombobox",
            padding=6
        )

    def create_interface(self):

        # Header
        header = tk.Frame(self.root, bg="#245C43", height=85)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="HERBGUIDE MEDICINAL PLANT INFORMATION SYSTEM",
            font=("Arial", 25, "bold"),
            bg="#245C43",
            fg="white"
        ).pack(anchor="w", padx=25, pady=(12, 0))

        tk.Label(
            header,
            text="Your Guide to Medicinal Plants",
            font=("Arial", 11),
            bg="#245C43",
            fg="#E2F1E5"
        ).pack(anchor="w", padx=27)

        # Main content
        body = tk.Frame(self.root, bg="#F3F7F2")
        body.pack(fill="both", expand=True, padx=20, pady=18)

        # Dashboard
        self.count_label = tk.Label(
            body,
            text="Loading plants...",
            font=("Arial", 13, "bold"),
            bg="#E0EDE1",
            fg="#245C43",
            padx=15,
            pady=12
        )
        self.count_label.pack(fill="x", pady=(0, 15))

        # Search section
        search_frame = tk.Frame(body, bg="#F3F7F2")
        search_frame.pack(fill="x", pady=5)

        tk.Label(
            search_frame,
            text="Search Plants:",
            font=("Arial", 11, "bold"),
            bg="#F3F7F2"
        ).pack(side="left")

        self.search_var = tk.StringVar()

        search_entry = ttk.Entry(
            search_frame,
            textvariable=self.search_var,
            width=35
        )
        search_entry.pack(side="left", padx=10)

        search_entry.bind(
            "<KeyRelease>",
            lambda event: self.load_plants()
        )

        tk.Label(
            search_frame,
            text="Category:",
            font=("Arial", 10, "bold"),
            bg="#F3F7F2"
        ).pack(side="left", padx=(15, 5))

        self.category_var = tk.StringVar(value="All")

        self.category_box = ttk.Combobox(
            search_frame,
            textvariable=self.category_var,
            state="readonly",
            width=18
        )
        self.category_box.pack(side="left")

        self.category_box.bind(
            "<<ComboboxSelected>>",
            lambda event: self.load_plants()
        )

        # Buttons
        button_frame = tk.Frame(body, bg="#F3F7F2")
        button_frame.pack(fill="x", pady=12)

        tk.Button(
            button_frame,
            text="+ Add Plant",
            command=self.add_plant,
            bg="#245C43",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=15,
            pady=8
        ).pack(side="left", padx=5)

        tk.Button(
            button_frame,
            text="Delete Plant",
            command=self.delete_plant,
            bg="#A94442",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=15,
            pady=8
        ).pack(side="left", padx=5)

        tk.Button(
            button_frame,
            text="Refresh",
            command=self.refresh,
            bg="#477B91",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=15,
            pady=8
        ).pack(side="left", padx=5)

        tk.Button(
            button_frame,
            text="Exit",
            command=self.root.destroy,
            bg="#555555",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=15,
            pady=8
        ).pack(side="left", padx=5)

        # Two-column layout
        content = tk.Frame(body, bg="#F3F7F2")
        content.pack(fill="both", expand=True)

        # Plant list
        left = tk.Frame(content, bg="white")
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))

        tk.Label(
            left,
            text="Medicinal Plant Records",
            font=("Arial", 14, "bold"),
            bg="white",
            fg="#245C43"
        ).pack(anchor="w", padx=12, pady=12)

        columns = ("id", "name", "scientific", "category")

        self.tree = ttk.Treeview(
            left,
            columns=columns,
            show="headings"
        )

        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Plant Name")
        self.tree.heading("scientific", text="Scientific Name")
        self.tree.heading("category", text="Category")

        self.tree.column("id", width=45)
        self.tree.column("name", width=135)
        self.tree.column("scientific", width=160)
        self.tree.column("category", width=85)

        scrollbar = ttk.Scrollbar(
            left,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind(
            "<<TreeviewSelect>>",
            self.show_details
        )

      
        # Details panel
        right = tk.Frame(content, bg="white", width=390)
        right.pack(side="right", fill="both")
        right.pack_propagate(False)

        tk.Label(
            right,
            text="Plant Information",
            font=("Arial", 16, "bold"),
            bg="white",
            fg="#245C43"
        ).pack(anchor="w", padx=15, pady=15)

       
        
               # Frame for details and scrollbar
        details_frame = tk.Frame(right, bg="white")
        details_frame.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 10)
        )

        # Plant details text box
        self.details = tk.Text(
            details_frame,
            font=("Arial", 10),
            wrap="word",
            bg="#FAFCF9",
            relief="flat",
            padx=12,
            pady=12
        )

        # Create vertical scrollbar
        details_scrollbar = ttk.Scrollbar(
            details_frame,
            orient="vertical",
            command=self.details.yview
        )

        # Connect scrollbar to text box
        self.details.configure(
            yscrollcommand=details_scrollbar.set
        )

       

        # Place scrollbar on right
        details_scrollbar.pack(
            side="right",
            fill="y"
        )
 # Place text box
        self.details.pack(
            side="left",
            fill="both",
            expand=True
        )
        


        # Welcome message
        self.details.insert(
            "1.0",
            "Welcome to HerbGuide!\n\n"
            "Select a medicinal plant from the list "
            "to see its complete information."
        )


            
        self.details.config(state="disabled")

         # Footer
        tk.Label(
            self.root,
            text="HerbGuide | Educational Medicinal Plant Information",
            bg="#245C43",
            fg="white",
            font=("Arial", 9),
            pady=8
        ).pack(fill="x")


    def load_plants(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            conn = connect_db()
            cursor = conn.cursor()

            search = self.search_var.get().strip()
            category = self.category_var.get()

            query = """
                SELECT id, plant_name, scientific_name, category
                FROM plants
                WHERE(plant_name LIKE ?
                OR scientific_name LIKE ?)
            """

            params = [f"%{search}%", f"%{search}%"]

            if category != "All":
                query += " AND category = ?"
                params.append(category)

            cursor.execute(query, params)
            records = cursor.fetchall()

            for record in records:
                self.tree.insert("", "end", values=record)

            cursor.execute("SELECT COUNT(*) FROM plants")
            total = cursor.fetchone()[0]

            self.count_label.config(
                text=f"Total Medicinal Plants: {total}   |   Search Results: {len(records)}"
            )

            cursor.execute(
                "SELECT DISTINCT category FROM plants WHERE category IS NOT NULL"
            )

            categories = [
                row[0] for row in cursor.fetchall() if row[0]
            ]

            self.category_box["values"] = ["All"] + categories

            conn.close()

        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))

    def show_details(self, event=None):

        selected = self.tree.selection()

        if not selected:
            return

        values = self.tree.item(selected[0], "values")
        plant_id = values[0]

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM plants WHERE id = ?",
            (plant_id,)
        )

        plant = cursor.fetchone()
        conn.close()

        if not plant:
            return

        self.selected_id = plant_id

        labels = [
            "Plant Name",
            "Scientific Name",
            "Benefits",
            "Uses",
            "Parts Used",
            "Precautions",
            "Recommended Amount",
            "How to Use",
            "When Not to Use",
            "Side Effects",
            "Category",
            "Image Path",
            "Source Reference"
        ]

        self.details.config(state="normal")
        self.details.delete("1.0", "end")

        for index, label in enumerate(labels, start=1):
            self.details.insert(
                "end",
                f"{label}:\n{plant[index] or 'Not provided'}\n\n"
            )

        self.details.config(state="disabled")

    
   
    def add_plant(self):

        window = tk.Toplevel(self.root)
        window.title("Add New Medicinal Plant")
        window.geometry("650x650")
        window.minsize(550, 500)
        window.configure(bg="#F3F7F2")

        # Heading
        tk.Label(
            window,
            text="Add New Plant",
            font=("Arial", 18, "bold"),
            bg="#245C43",
            fg="white",
            pady=12
        ).pack(fill="x")

        # Fixed bottom buttons
        button_frame = tk.Frame(window, bg="#E0EDE1")
        button_frame.pack(side="bottom", fill="x", padx=10, pady=10)

        # Scrollable form
        container = tk.Frame(window, bg="#F3F7F2")
        container.pack(fill="both", expand=True, padx=12, pady=10)

        canvas = tk.Canvas(
            container,
            bg="#F3F7F2",
            highlightthickness=0
        )

        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=canvas.yview
        )

        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        form = tk.Frame(canvas, bg="#F3F7F2")

        form_window = canvas.create_window(
            (0, 0),
            window=form,
            anchor="nw"
        )

        def update_scroll(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))

        form.bind("<Configure>", update_scroll)

        canvas.bind(
            "<Configure>",
            lambda event: canvas.itemconfigure(
                form_window,
                width=event.width
            )
        )

        # Mouse wheel scrolling
        def mouse_scroll(event):
            canvas.yview_scroll(
                int(-1 * (event.delta / 120)),
                "units"
            )

        canvas.bind_all("<MouseWheel>", mouse_scroll)

        entries = {}

        # Create all plant fields
        for field in FIELDS:

            tk.Label(
                form,
                text=field.replace("_", " ").title(),
                bg="#F3F7F2",
                font=("Arial", 10, "bold")
            ).pack(anchor="w", pady=(7, 2))

            entry = ttk.Entry(form, font=("Arial", 10))
            entry.pack(fill="x", pady=(0, 5), ipady=4)

            entries[field] = entry

        # Save plant
        def save_plant():

            data = [
                entries[field].get().strip()
                for field in FIELDS
            ]

            if not data[0] or not data[1]:
                messagebox.showwarning(
                    "Missing Information",
                    "Please enter Plant Name and Scientific Name.",
                    parent=window
                )
                return

            conn = None

            try:
                conn = connect_db()
                cursor = conn.cursor()

                # Check duplicate plant
                cursor.execute(
                    "SELECT id FROM plants "
                    "WHERE LOWER(scientific_name) = LOWER(?)",
                    (data[1],)
                )

                if cursor.fetchone():
                    messagebox.showwarning(
                        "Duplicate Plant",
                        "This plant already exists!",
                        parent=window
                    )
                    return

                # Insert into database
                placeholders = ", ".join(["?"] * len(FIELDS))

                cursor.execute(
                    f"INSERT INTO plants "
                    f"({', '.join(FIELDS)}) "
                    f"VALUES ({placeholders})",
                    data
                )

                conn.commit()

                messagebox.showinfo(
                    "Success",
                    "Plant added successfully!",
                    parent=window
                )

                canvas.unbind_all("<MouseWheel>")
                window.destroy()
                self.refresh()

            except sqlite3.Error as error:

                if conn:
                    conn.rollback()

                messagebox.showerror(
                    "Database Error",
                    str(error),
                    parent=window
                )

            finally:
                if conn:
                    conn.close()

        # Save button
        tk.Button(
            button_frame,
            text="Save Plant",
            command=save_plant,
            bg="#245C43",
            fg="white",
            font=("Arial", 11, "bold"),
            padx=20,
            pady=9
        ).pack(side="right", padx=5)

        # Cancel button
        tk.Button(
            button_frame,
            text="Cancel",
            command=lambda: (
                canvas.unbind_all("<MouseWheel>"),
                window.destroy()
            ),
            bg="#A94442",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=20,
            pady=9
        ).pack(side="right", padx=5)

    def delete_plant(self):

        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning(
                "Select Plant",
                "Please select a plant first."
            )
            return

        values = self.tree.item(selected[0], "values")
        plant_id = values[0]
        plant_name = values[1]

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Do you want to delete {plant_name}?"
        )

        if not confirm:
            return

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM plants WHERE id = ?",
            (plant_id,)
        )

        conn.commit()
        conn.close()

        messagebox.showinfo(
            "Deleted",
            "Plant deleted successfully!"
        )

        self.selected_id = None
        self.refresh()

    def refresh(self):
        self.search_var.set("")
        self.category_var.set("All")
        self.selected_id = None
        self.load_plants()


# Start application
if __name__ == "__main__":
    root = tk.Tk()
    app = HerbGuide(root)
    root.mainloop()

