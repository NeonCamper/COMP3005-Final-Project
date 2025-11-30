Abdul-SHakur Gbepo
101120228

Program run isntructions:

FIrst before running thisn program you will have to create and populate a database use Postgreql.
First downoload postgresql follow the isntructions, create your password and username if you want
After doing so open you sql shell and sign in 
Next you create you database using command 'CREATE DATABASE fitnessclass;
once your database is created you use the command '\i 'C:/Users/shakg/OneDrive/Desktop/Fall25/COMP3005/Final Project/sql/DDL.sql'
This will create all the tables needed in the database
Next run \i 'C:/Users/shakg/OneDrive/Desktop/Fall25/COMP3005/Final Project/sql/DML.sql'
THis will populate the table with ths initial data:
-- Users
INSERT INTO Users (user_id, user_role, user_name, email, password, phone, dob, gender) VALUES
-- Admin
(1,'admin','Dana White','dana@example.com','admin123','555-1000',NULL,NULL),

-- Members
(2,'member','Alice Johnson','alice@example.com','passalice','555-2000','1995-04-12','F'),
(3,'member','Bob Smith','bob@example.com','passbob','555-2001','1990-07-23','M'),
(4,'member','Clara Brown','clara@example.com','passclara','555-2002','1988-02-10','F'),
(5,'member','David Green','david@example.com','passdavid','555-2003','1992-03-15','M'),
(6,'member','Ella Martinez','ella@example.com','passella','555-2004','1998-06-20','F'),
(7,'member','Frank Wilson','frank@example.com','passfrank','555-2005','1985-11-05','M'),

-- Trainers
(8,'trainer','Chris Lee','chris@example.com','passchris','555-3000',NULL,NULL),
(9,'trainer','Emma Davis','emma@example.com','passemma','555-3001',NULL,NULL),
(10,'trainer','George Hall','george@example.com','passgeorge','555-3002',NULL,NULL),
(11,'trainer','Hannah Scott','hannah@example.com','passhannah','555-3003',NULL,NULL),
(12,'trainer','Ian Clark','ian@example.com','passian','555-3004',NULL,NULL),
(13,'trainer','Julia Adams','julia@example.com','passjulia','555-3005',NULL,NULL);

-- Health Metrics
INSERT INTO HealthMetric (metric_id, member_id, recorded_at, height, weight, heart_rate, body_fat) VALUES
(1,2,'2025-11-01 09:00:00',165.0,60.5,72,18.2),
(2,2,'2025-11-15 09:00:00',165.0,59.8,70,17.9),
(3,3,'2025-11-10 10:00:00',180.0,82.0,75,20.5),
(4,4,'2025-11-12 08:30:00',170.0,68.0,68,19.0),
(5,5,'2025-11-14 09:00:00',175.0,75.0,72,19.5),
(6,6,'2025-11-16 09:00:00',160.0,55.0,70,17.0);

-- Member Goals
INSERT INTO MemberGoal (goal_id, member_id, goal_type, target_value, created_at, status) VALUES
(1,2,'target_weight',58.0,'2025-11-01','active'),
(2,3,'body_fat',18.0,'2025-11-05','active'),
(3,4,'target_weight',65.0,'2025-11-07','completed'),
(4,5,'body_fat',15.0,'2025-11-08','active'),
(5,6,'target_weight',52.0,'2025-11-09','active');

-- Rooms
INSERT INTO Room (room_id, room_name, capacity) VALUES
(1,'Studio A',20),
(2,'Studio B',15),
(3,'Yoga Hall',30);

-- Sessions
INSERT INTO Session (session_id, session_type, start_time, end_time, status, capacity, trainer_id, room_id) VALUES
(1,'PT','2025-12-01 10:00:00','2025-12-01 11:00:00','scheduled',1,8,1),
(2,'Class','2025-12-02 18:00:00','2025-12-02 19:00:00','scheduled',15,9,2),
(3,'Class','2025-12-03 07:00:00','2025-12-03 08:00:00','scheduled',20,10,3),
(4,'PT','2025-12-04 09:00:00','2025-12-04 10:00:00','scheduled',1,11,1),
(5,'Class','2025-12-05 17:00:00','2025-12-05 18:00:00','scheduled',25,12,2),
(6,'PT','2025-12-06 08:00:00','2025-12-06 09:00:00','scheduled',1,13,3);

-- Trainer Availability
INSERT INTO TrainerAvailability (availability_id, trainer_id, start_time, end_time, recurrence) VALUES
(1,8,'2025-12-01 09:00:00','2025-12-01 12:00:00','none'),
(2,9,'2025-12-02 17:00:00','2025-12-02 20:00:00','weekly'),
(3,10,'2025-12-03 06:00:00','2025-12-03 09:00:00','daily'),
(4,11,'2025-12-04 08:00:00','2025-12-04 11:00:00','none'),
(5,12,'2025-12-05 07:00:00','2025-12-05 10:00:00','weekly'),
(6,13,'2025-12-06 09:00:00','2025-12-06 12:00:00','none');

-- Enrollments
INSERT INTO Enrollment (enrollment_id, session_id, member_id, booked_at, status, price, payment_status, payment_method) VALUES
(1,1,2,'2025-11-28 14:00:00','booked',50.00,'paid','card'),
(2,2,3,'2025-11-29 15:00:00','booked',20.00,'unpaid','cash'),
(3,3,4,'2025-11-29 16:00:00','booked',25.00,'paid','card'),
(4,4,5,'2025-11-30 10:00:00','booked',55.00,'paid','cash'),
(5,5,6,'2025-11-30 11:00:00','booked',30.00,'paid','card'),
(6,6,7,'2025-11-30 12:00:00','booked',40.00,'unpaid','cash');

-- Equipment
INSERT INTO Equipment (equipment_id, room_id, equipment_name, status) VALUES
(1,1,'Treadmill','operational'),
(2,1,'Bench Press','operational'),
(3,2,'Spin Bike','maintenance'),
(4,3,'Yoga Mats','operational'),
(5,2,'Rowing Machine','operational'),
(6,3,'Dumbbells','operational');

-- Maintenance Issues
INSERT INTO MaintenanceIssue (issue_id, equipment_id, reported_at, description, status, resolved_at) VALUES
(1,3,'2025-11-20 09:00:00','Spin bike pedal loose','open',NULL),
(2,2,'2025-11-22 10:00:00','Bench press bar needs lubrication','resolved','2025-11-25 14:00:00'),
(3,5,'2025-11-26 11:00:00','Rowing machine chain slipping','in_progress',NULL);

Now that ths data is in the table you are ready to run your scrupt to begin interacting with the program
to run your program open your terminal to where the scrupt file is located
In this case the file is in the Final Project folder, inside the app folder, and it is called Menu.py
Before you run the program first you must make sure that you have python and psycopg2 installed
To do so first download python from your browser
Once it is downloaded and installed, in your open directory run command 'pip install psycopg2
Once this has successfully installed you can run the program with command 'python Menu.py'

Here is a demo video for this project:
https://youtu.be/6RiQaSjDJGM