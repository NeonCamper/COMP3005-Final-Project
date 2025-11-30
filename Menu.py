import psycopg2

try:
    conn = psycopg2.connect(
        dbname="fitnessclub",
        user="postgres",
        password="Student2000",
        host="localhost",
        port="5432"
    )
    cur = conn.cursor()
except Exception as e:
    print("❌ Could not connect to the database.")
    print("Details:", e)
    exit()

# Member Operations
def register_member():
    try:
        name = input("Enter member name: ")
        email = input("Enter email: ")
        password = input("Enter password: ")
        phone = input("Enter phone (optional): ")
        dob = input("Enter date of birth (YYYY-MM-DD, optional): ")
        gender = input("Enter gender (M/F, optional): ")

        # Let PostgreSQL assign user_id automatically
        cur.execute("""
            INSERT INTO Users (user_role, user_name, email, password, phone, dob, gender)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING user_id;
        """, ('member', name, email, password, phone or None, dob or None, gender or None))

        new_id = cur.fetchone()[0]   # capture the auto-assigned ID
        conn.commit()
        print(f"✅ Member registered successfully with ID {new_id}!")

    except psycopg2.Error as e:
        conn.rollback()
        print("❌ Error: Could not register member.")
        print("Details:", e.pgerror)
        
def update_profile():
    try:
        member_id = input("Enter member ID: ")
        print("Which field do you want to update?")
        print("1. Name")
        print("2. Email")
        print("3. Phone")
        choice = input("Select option: ")

        if choice == "1":
            new_value = input("Enter new name: ")
            cur.execute("UPDATE Users SET user_name = %s WHERE user_id = %s", (new_value, member_id))
        elif choice == "2":
            new_value = input("Enter new email: ")
            cur.execute("UPDATE Users SET email = %s WHERE user_id = %s", (new_value, member_id))
        elif choice == "3":
            new_value = input("Enter new phone: ")
            cur.execute("UPDATE Users SET phone = %s WHERE user_id = %s", (new_value, member_id))
        else:
            print("❌ Invalid choice.")
            return

        if cur.rowcount == 0:
            print("❌ No member found with that ID.")
        else:
            conn.commit()
            print("✅ Profile updated successfully!")

    except psycopg2.Error as e:
        conn.rollback()
        print("❌ Error updating profile:", e.pgerror)

def log_health_metric():
    try:
        member_id = input("Enter member ID: ")
        height = input("Enter height (cm one decimal): ")
        weight = input("Enter weight (kg one decimal): ")
        heart_rate = input("Enter heart rate (bpm one decimal): ")
        body_fat = input("Enter body fat % (int): ")

        cur.execute("""
            INSERT INTO HealthMetric (member_id, recorded_at, height, weight, heart_rate, body_fat)
            VALUES (%s, NOW(), %s, %s, %s, %s)
            RETURNING metric_id;
        """, (member_id, height, weight, heart_rate, body_fat))

        new_id = cur.fetchone()[0]
        conn.commit()
        print(f"✅ Health metric logged successfully with ID {new_id}!")

    except psycopg2.Error as e:
        conn.rollback()
        print("❌ Error logging health metric:", e.pgerror)
        
def view_member_goals():
    try:
        member_id = input("Enter member ID: ")

        cur.execute("""
            SELECT goal_id, goal_type, target_value, status
            FROM MemberGoal
            WHERE member_id = %s
        """, (member_id,))
        results = cur.fetchall()

        if not results:
            print("ℹ️ No goals found for this member.")
            return

        print("\n📋 Member Goals:")
        for row in results:
            goal_id, goal_type, target_value, status = row
            print(f"ID: {goal_id} | Type: {goal_type} | Target: {target_value} | Status: {status}")

    except psycopg2.Error as e:
        print("❌ Error retrieving goals:", e.pgerror)
        
def view_dashboard():
    try:
        member_id = input("Enter member ID: ")

        cur.execute("""
            SELECT member_name, height, weight, heart_rate, body_fat, metric_recorded_at,
                   goal_type, target_value, goal_status,
                   session_type, start_time, end_time,
                   enrollment_status, payment_status
            FROM MemberDashboard
            WHERE user_id = %s
            ORDER BY start_time ASC NULLS LAST
        """, (member_id,))
        results = cur.fetchall()

        if not results:
            print("ℹ️ No dashboard data found for this member.")
            return

        print("\n📊 Member Dashboard")
        for row in results:
            (member_name, height, weight, heart_rate, body_fat, metric_recorded_at,
             goal_type, target_value, goal_status,
             session_type, start_time, end_time,
             enrollment_status, payment_status) = row

            # Latest metrics
            if metric_recorded_at:
                print(f"Latest Metrics (recorded {metric_recorded_at}): "
                      f"Height={height}cm, Weight={weight}kg, HR={heart_rate}bpm, Body Fat={body_fat}%")

            # Goals
            if goal_type:
                print(f"🎯 Goal: {goal_type} | Target={target_value} | Status={goal_status}")

            # Upcoming sessions
            if session_type:
                print(f"📅 {session_type} | {start_time} to {end_time} | "
                      f"Enrollment={enrollment_status} | Payment={payment_status}")

    except psycopg2.Error as e:
        print("❌ Error retrieving dashboard:", e.pgerror)
        

# Trainer Operations 
def add_availability():
    try:
        trainer_id = input("Enter trainer ID: ")
        start_time = input("Enter start time (YYYY-MM-DD HH:MM): ")
        end_time = input("Enter end time (YYYY-MM-DD HH:MM): ")
        recurrence = input("Enter recurrence (none/daily/weekly/monthly): ")

        cur.execute("""
            INSERT INTO TrainerAvailability (trainer_id, start_time, end_time, recurrence)
            VALUES (%s, %s, %s, %s)
            RETURNING availability_id;
        """, (trainer_id, start_time, end_time, recurrence))

        new_id = cur.fetchone()[0]
        conn.commit()
        print(f"✅ Availability added successfully with ID {new_id}!")

    except psycopg2.Error as e:
        conn.rollback()   # important to reset transaction state
        print("❌ Error adding availability:", e.pgerror)

        
def view_trainer_sessions():
    try:
        trainer_id = input("Enter trainer ID: ")

        cur.execute("""
            SELECT s.session_id, s.session_type, s.start_time, s.end_time,
                   r.room_name, s.status, COUNT(e.member_id) AS enrolled_members
            FROM Session s
            JOIN Room r ON s.room_id = r.room_id
            LEFT JOIN Enrollment e ON s.session_id = e.session_id AND e.status = 'booked'
            WHERE s.trainer_id = %s
            GROUP BY s.session_id, s.session_type, s.start_time, s.end_time, r.room_name, s.status
            ORDER BY s.start_time ASC
        """, (trainer_id,))
        results = cur.fetchall()

        if not results:
            print("ℹ️ No upcoming sessions found for this trainer.")
            return

        print("\n📅 Upcoming Sessions")
        for row in results:
            session_id, session_type, start_time, end_time, room_name, status, enrolled = row
            print(f"Session {session_id}: {session_type} | {start_time}–{end_time} | Room: {room_name} | Status: {status} | Enrolled Members: {enrolled}")

    except psycopg2.Error as e:
        print("❌ Error retrieving sessions:", e.pgerror)
        

# Admin Operations
def update_room_booking():
    try:
        session_id = input("Enter session ID to update: ")
        new_room_id = input("Enter new room ID: ")

        cur.execute("""
            UPDATE Session
            SET room_id = %s
            WHERE session_id = %s
        """, (new_room_id, session_id))
        conn.commit()

        print("✅ Room booking updated successfully.")

    except psycopg2.Error as e:
        print("❌ Error updating room booking:", e.pgerror)
        
        
def create_new_session():
    try:
        session_type = input("Enter session type (PT/Class): ")
        start_time = input("Enter start time (YYYY-MM-DD HH:MM): ")
        end_time = input("Enter end time (YYYY-MM-DD HH:MM): ")
        capacity = input("Enter class capacity: ")
        trainer_id = input("Enter trainer ID (optional, press Enter to skip): ") or None
        room_id = input("Enter room ID (optional, press Enter to skip): ") or None

        cur.execute("""
            INSERT INTO Session (session_type, start_time, end_time, status, capacity, trainer_id, room_id)
            VALUES (%s, %s, %s, 'scheduled', %s, %s, %s)
            RETURNING session_id;
        """, (session_type, start_time, end_time, capacity, trainer_id, room_id))

        new_id = cur.fetchone()[0]
        conn.commit()
        print(f"✅ Session created successfully with ID {new_id}!")

    except psycopg2.Error as e:
        conn.rollback()   # reset transaction state
        print("❌ Error creating session:", e.pgerror)
        
def view_all_rooms():
    try:
        cur.execute("""
            SELECT room_id, room_name, capacity
            FROM Room
        """)
        rooms = cur.fetchall()

        print("📋 List of Rooms:")
        for r in rooms:
            print(f"ID: {r[0]} | Name: {r[1]} | Capacity: {r[2]}")

    except psycopg2.Error as e:
        print("❌ Error retrieving rooms:", e.pgerror)
        
def view_all_sessions():
    try:
        cur.execute("""
            SELECT session_id, session_type, start_time, end_time, status, capacity, trainer_id, room_id
            FROM Session
            ORDER BY start_time
        """)
        sessions = cur.fetchall()

        print("📋 List of Sessions:")
        for s in sessions:
            print(f"ID: {s[0]} | Type: {s[1]} | Start: {s[2]} | End: {s[3]} | "
                  f"Status: {s[4]} | Capacity: {s[5]} | Trainer: {s[6]} | Room: {s[7]}")

    except psycopg2.Error as e:
        print("❌ Error retrieving sessions:", e.pgerror)

# Login Function
def login():
    email = input("Enter email: ")
    password = input("Enter password: ")

    cur.execute("""
        SELECT user_id, user_role
        FROM Users
        WHERE email = %s AND password = %s
    """, (email, password))
    user = cur.fetchone()

    if user:
        print(f"✅ Login successful! Logged in as {user[1].capitalize()}.")
        return user  # (user_id, user_role)
    else:
        print("❌ Invalid credentials.")
        return None
    
def login_menu():
    while True:
        print("\n=== Welcome to FitnessClub ===")
        print("1. Login")
        print("2. Register New Member")
        print("3. Exit")

        choice = input("Select an option: ")

        if choice == "1":
            return login()   # existing login function
        elif choice == "2":
            register_member()  # new member registration function
        elif choice == "3":
            print("👋 Exiting program. Goodbye!")
            return None
        else:
            print("❌ Invalid choice, try again.")
    
def member_menu():
    while True:
        print("\n=== Member Menu ===")
        print("1. Update Profile")
        print("2. Log Health Metric")
        print("3. View Member Goals")
        print("4. View Dashboard")
        print("5. Logout")

        choice = input("Select an option: ")

        if choice == "1":
            update_profile()
        elif choice == "2":
            log_health_metric()
        elif choice == "3":
            view_member_goals()
        elif choice == "4":
            view_dashboard()
        elif choice == "5":
            break
        else:
            print("❌ Invalid choice, try again.")
        
def trainer_menu():
    while True:
        print("\n=== Trainer Menu ===")
        print("1. Add Availability")
        print("2. View Trainer Sessions")
        print("3. Logout")

        choice = input("Select an option: ")

        if choice == "1":
            add_availability()
        elif choice == "2":
            view_trainer_sessions()
        elif choice == "3":
            break
        else:
            print("❌ Invalid choice, try again.")
        
def admin_menu():
    while True:
        print("\n=== Admin Menu ===")
        print("1. Create New Session")
        print("2. Update Room Booking")
        print("3. View All Sessions")
        print("4. View All Rooms")
        print("5. Logout")

        choice = input("Select an option: ")

        if choice == "1":
            create_new_session()
        elif choice == "2":
            update_room_booking()
        elif choice == "3":
            view_all_sessions()
        elif choice == "4":
            view_all_rooms()
        elif choice == "5":
            break
        else:
            print("❌ Invalid choice, try again.")
    
def main():
    while True:
        # Show login menu (Login, Register, Exit)
        user = login_menu()

        # If user chose Exit
        if user is None:
            break

        user_id, user_role = user

        # Route to correct menu
        if user_role == "member":
            member_menu()
        elif user_role == "trainer":
            trainer_menu()
        elif user_role == "admin":
            admin_menu()
        else:
            print("❌ Unknown role. Exiting.")
            break

main()
cur.close()
conn.close()