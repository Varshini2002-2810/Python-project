import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from tkinter import PhotoImage
import sqlite3

# Your existing timetable variables, periods, days, etc.
days = 6
periods = 6
recess_break_aft = 4 # recess after 3rd Period
section = None
butt_grid = []

# Define period times (converted periods to time slots)
period_times = [
    "09:30 AM - 10:25 AM",  # Period 1
    "10:25 AM - 11:20 AM",  # Period 2
    "11:40 AM - 12:35 PM",  # Period 3
    "12:35 AM - 1:30 PM",  # Period 4
    "02:10 PM - 03:05 PM",  # Period 5
    "03:05 PM - 02:00 PM"   # Period 6
]

day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
def update_p(d, p, tree, parent):
    try:
        if len(tree.selection()) > 1:
            messagebox.showerror("Bad Select", "Select one subject at a time!")
            parent.destroy()
            return

        row = tree.item(tree.selection()[0])['values']
        
        # If both the faculty and subject code are 'NULL', then we are removing the class assignment
        if row[0] == 'NULL' and row[1] == 'NULL':
            conn.execute(f"DELETE FROM SCHEDULE WHERE ID='{section+str((d*periods)+p)}'")
            conn.commit()
            update_table()
            parent.destroy()
            return
        
        # Get the faculty's ID (INI) and subject code
        faculty_ini = row[0]
        subject_code = row[1]
        
        # Check if the faculty is already assigned to any class during the same period (same day and period)
        cursor = conn.execute(f"SELECT * FROM SCHEDULE WHERE FINI='{faculty_ini}' AND SECTION='{section}'")
        existing_schedule = cursor.fetchall()
        
        # If the faculty is already assigned to a class at the same time, show an error
        for schedule in existing_schedule:
            if schedule[1] == d and schedule[2] == p:  # If same day and period
                messagebox.showerror("Conflict", f"Faculty '{faculty_ini}' is already assigned to a class at this time.")
                parent.destroy()
                return
        
        # Check if the faculty is assigned to the same period (same day and period)
        cursor = conn.execute(f"SELECT * FROM SCHEDULE WHERE FINI='{faculty_ini}' AND DAYID={d} AND PERIODID={p}")
        conflicting_schedule = cursor.fetchall()
        
        # If a conflict exists (same faculty in the same period), remove the previous assignment
        if len(conflicting_schedule) > 0:
            # Delete the previous conflicting entry
            conn.execute(f"DELETE FROM SCHEDULE WHERE ID='{conflicting_schedule[0][0]}'")
            conn.commit()
        
        # Proceed with the schedule update (either updating or adding the new assignment)
        conn.execute(f"REPLACE INTO SCHEDULE (ID, DAYID, PERIODID, SUBCODE, SECTION, FINI) \
            VALUES ('{section+str((d*periods)+p)}', {d}, {p}, '{subject_code}', '{section}', '{faculty_ini}')")
        conn.commit()
        update_table()

    except IndexError:
        messagebox.showerror("Bad Select", "Please select a subject from the list!")
        parent.destroy()
        return

    parent.destroy()



def process_button(d, p):
    print(d, p)
    add_p = tk.Tk()

    # Get subject code list from the database
    cursor = conn.execute("SELECT SUBCODE FROM SUBJECTS")
    subcode_li = [row[0] for row in cursor]
    subcode_li.insert(0, 'NULL')

    # Label10
    tk.Label(
        add_p,
        text='Select Subject',
        font=('Consolas', 12, 'bold')
    ).pack()

    tk.Label(
        add_p,
        text=f'Day: {day_names[d]}',
        font=('Consolas', 12)
    ).pack()

    tk.Label(
        add_p,
        text=f'Period: {p+1}',
        font=('Consolas', 12)
    ).pack()

    tree = ttk.Treeview(add_p)
    tree['columns'] = ('one', 'two')
    tree.column("#0", width=0, stretch=tk.NO)
    tree.column("one", width=70, stretch=tk.NO)
    tree.column("two", width=80, stretch=tk.NO)
    tree.heading('#0', text="")
    tree.heading('one', text="Faculty")
    tree.heading('two', text="Subject Code")
    
    cursor = conn.execute("SELECT FACULTY.INI, FACULTY.SUBCODE1, FACULTY.SUBCODE2, SUBJECTS.SUBCODE\
    FROM FACULTY, SUBJECTS\
    WHERE FACULTY.SUBCODE1=SUBJECTS.SUBCODE OR FACULTY.SUBCODE2=SUBJECTS.SUBCODE")
    for row in cursor:
        print(row)
        tree.insert(
            "",
            0,
            values=(row[0], row[-1])
        )
    tree.insert("", 0, value=('NULL', 'NULL'))
    tree.pack(pady=10, padx=30)

    tk.Button(
        add_p,
        text="OK",
        padx=15,
        command=lambda x=d, y=p, z=tree, d=add_p: update_p(x, y, z, d)
    ).pack(pady=20)

    add_p.mainloop()

def select_sec():
    global section
    section = str(combo1.get())
    print(section)
    update_table()

def update_table():
    for i in range(days):
        for j in range(periods):
            cursor = conn.execute(f"SELECT SUBCODE, FINI FROM SCHEDULE\
                WHERE DAYID={i} AND PERIODID={j} AND SECTION='{section}'")
            cursor = list(cursor)
            print(cursor)
            if len(cursor) != 0:
                butt_grid[i][j]['text'] = str(cursor[0][0]) + '\n' + str(cursor[0][1])
                butt_grid[i][j].update()
                print(i, j, cursor[0][0])
            else:
                butt_grid[i][j]['text'] = "No Class"
                butt_grid[i][j].update()

# Connecting to the database
conn = sqlite3.connect(r'files/timetable.db')

# Creating Table in the database
conn.execute('CREATE TABLE IF NOT EXISTS SCHEDULE\
(ID CHAR(10) NOT NULL PRIMARY KEY,\
DAYID INT NOT NULL,\
PERIODID INT NOT NULL,\
SUBCODE CHAR(10) NOT NULL,\
SECTION CHAR(5) NOT NULL,\
FINI CHAR(10) NOT NULL)')

# DAYID AND PERIODID ARE ZERO INDEXED

# Tkinter GUI setup
tt = tk.Tk()

tt.title('Scheduler')

# Load the image (Make sure to use the correct path)
image = PhotoImage(file="D:/Timetable-Management-System-master/index.png")

# Create the title label with the image on the left and text on the right
title_lab = tk.Label(
    tt,
    text='DEPARTMENT OF MASTER OF COMPUTER APPLICATION\n MCA 3 SEM 2024-2025',
    fg='blue',  # Font color
    font=('Consolas', 20, 'bold', 'underline'),  # Font style
    pady=5,
    image=image,  # Attach the image to the label
    compound='left'  # Position the image to the left of the text
)
title_lab.pack()

table = tk.Frame(tt)
table.pack()

first_half = tk.Frame(table)
first_half.pack(side='left')

recess_frame = tk.Frame(table)
recess_frame.pack(side='left')

second_half = tk.Frame(table)
second_half.pack(side='left')

recess = tk.Label(
    recess_frame,
    text='B\n\nR\n\nE\n\nA\n\nK',
    font=('Consolas', 18, 'italic'),
    width=3,
    relief='sunken'
)
recess.pack()

# Populate day headers
for i in range(days):
    b = tk.Label(
        first_half,
        text=day_names[i],
        font=('Consolas', 12, 'bold'),
        width=9,
        height=2,
        bd=5,
        relief='raised'
    )
    b.grid(row=i+1, column=0)

# Populate period headers with period times
for i in range(periods):
    if i < recess_break_aft:
        b = tk.Label(first_half)
        b.grid(row=0, column=i+1)
    else:
        b = tk.Label(second_half)
        b.grid(row=0, column=i)

    b.config(
        text=period_times[i],  # Display period times
        font=('Consolas', 10, 'bold'),
        width=20,
        height=2,
        bd=7,
        relief='raised'
    )

# Create the timetable buttons
for i in range(days):
    b = []
    for j in range(periods):
        if j < recess_break_aft:
            bb = tk.Button(first_half)
            bb.grid(row=i+1, column=j+1)
        else:
            bb = tk.Button(second_half)
            bb.grid(row=i+1, column=j)

        bb.config(
            text='No Class',  # Initially no class scheduled
            font=('Consolas', 10),
            width=20,
            height=3,
            bd=5,
            relief='raised',
            wraplength=80,
            justify='center',
            command=lambda x=i, y=j: process_button(x, y)
        )
        b.append(bb)

    butt_grid.append(b)
    b = []

# Section selection
sec_select_f = tk.Frame(tt, pady=15)
sec_select_f.pack()

tk.Label(
    sec_select_f,
    text='Select section:  ',
    font=('Consolas', 20, 'bold')
).pack(side=tk.LEFT)

cursor = conn.execute("SELECT DISTINCT SECTION FROM STUDENT")
sec_li = [row[0] for row in cursor]
combo1 = ttk.Combobox(
    sec_select_f,
    values=sec_li,
)
combo1.pack(side=tk.LEFT)
combo1.current(0)

b = tk.Button(
    sec_select_f,
    text="OK",
    font=('Consolas', 20, 'bold'),
    padx=10,
    command=select_sec
)
b.pack(side=tk.LEFT, padx=10)
b.invoke()

update_table()

tt.mainloop()
