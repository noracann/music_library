import sqlite3

def init_db():
    """Create the table if it doesn't exist."""
    conn = sqlite3.connect("music_library.db")
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS music (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        composer TEXT NOT NULL,
        year INTEGER
    )
    """)
    conn.commit()
    conn.close()

def add_work(title, composer, year):
    """Insert a new work into the database."""
    conn = sqlite3.connect("music_library.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO music (title, composer, year) VALUES (?, ?, ?)", 
                   (title, composer, year))
    conn.commit()
    conn.close()

def view_works():
    """Fetch all works in the library."""
    conn = sqlite3.connect("music_library.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM music")
    rows = cursor.fetchall()
    conn.close()
    return rows

def search_work(keyword):
    """Search works by title or composer."""
    conn = sqlite3.connect("music_library.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM music WHERE title LIKE ? OR composer LIKE ?", 
                   ('%' + keyword + '%', '%' + keyword + '%'))
    rows = cursor.fetchall()
    conn.close()
    return rows

def edit_work():
    """Edit an existing work by searching for it first."""
    keyword = input("Enter title, composer, year, or ID to find work: ").strip()
    conn = sqlite3.connect("music_library.db")
    cursor = conn.cursor()

    # Try searching by ID if it's a number
    if keyword.isdigit():
        cursor.execute("SELECT * FROM music WHERE id = ?", (int(keyword),))
    else:
        # Search by title, composer, or year
        try:
            year = int(keyword)
            cursor.execute("SELECT * FROM music WHERE year = ?", (year,))
        except ValueError:
            cursor.execute("SELECT * FROM music WHERE title LIKE ? OR composer LIKE ?",
                           ('%' + keyword + '%', '%' + keyword + '%'))
    
    results = cursor.fetchall()

    if not results:
        print(" No matching work found.")
        conn.close()
        return

    # If multiple results, show and let user pick
    if len(results) > 1:
        print("Multiple works found:")
        for w in results:
            print(f"{w[0]}. {w[1]} by {w[2]} ({w[3]})")
        selection = input("Enter the ID of the work you want to edit: ").strip()
        if not selection.isdigit():
            print(" Invalid selection.")
            conn.close()
            return
        work_id = int(selection)
        cursor.execute("SELECT * FROM music WHERE id = ?", (work_id,))
        work = cursor.fetchone()
        if not work:
            print(" Work not found.")
            conn.close()
            return
    else:
        work = results[0]
        work_id = work[0]

    print(f"Editing: {work[1]} by {work[2]} ({work[3]})")
    
    # Prompt for new values
    new_title = input("New Title (leave blank to keep current): ").strip() or work[1]
    new_composer = input("New Composer (leave blank to keep current): ").strip() or work[2]
    new_year_input = input("New Year (leave blank to keep current): ").strip()
    
    # Safe conversion for year
    if new_year_input:
        try:
            new_year = int(new_year_input)
        except ValueError:
            print(" Invalid year input, keeping current value.")
            new_year = work[3]
    else:
        new_year = work[3]

    # Update in database
    cursor.execute("UPDATE music SET title = ?, composer = ?, year = ? WHERE id = ?",
                   (new_title, new_composer, new_year, work_id))
    conn.commit()
    conn.close()
    print(" Work updated!")


# -------------------------
# Main menu loop
# -------------------------
init_db()  # make sure table exists first!

while True:
    print("\n🎵 Music Library Menu 🎵")
    print("1. Add Work")
    print("2. View Works")
    print("3. Search Work")
    print("4. Edit Work")
    print("5. Exit")
    
    choice = input("Choose an option: ")
    
    if choice == "1":
        title = input("Title: ")
        composer = input("Composer: ")
        year = input("Year (or leave blank): ")
        year = int(year) if year.strip() else None
        add_work(title, composer, year)
        print(" Work added!")
        
    elif choice == "2":
        works = view_works()
        if not works:
            print("No works in library yet.")
        else:
            for w in works:
                print(f"{w[0]}. {w[1]} by {w[2]} ({w[3]})")
            
    elif choice == "3":
        keyword = input("Search keyword: ")
        results = search_work(keyword)
        if not results:
            print("No matches found.")
        else:
            for r in results:
                print(f"{r[0]}. {r[1]} by {r[2]} ({r[3]})")

    elif choice == "4":
        edit_work()
            
    elif choice == "5":
        print(" Goodbye!")
        break
    else:
        print("Invalid choice. Try again.")