-- Users table
CREATE TABLE Users (
    user_id SERIAL PRIMARY KEY,
    user_role VARCHAR(20) NOT NULL CHECK (user_role IN ('member','trainer','admin')),
    user_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(100) NOT NULL,
    phone VARCHAR(20),
    dob DATE,
    gender VARCHAR(10)
);

-- Health metrics
CREATE TABLE HealthMetric (
    metric_id SERIAL PRIMARY KEY,
    member_id INT NOT NULL,
    recorded_at TIMESTAMP NOT NULL,
    height NUMERIC(5,2),
    weight NUMERIC(5,2),
    heart_rate INT,
    body_fat NUMERIC(5,2),
    FOREIGN KEY (member_id) REFERENCES Users(user_id)
);

-- Member goals
CREATE TABLE MemberGoal (
    goal_id SERIAL PRIMARY KEY,
    member_id INT NOT NULL,
    goal_type VARCHAR(20) NOT NULL CHECK (goal_type IN ('target_weight','body_fat')),
    target_value NUMERIC(6,2) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    status VARCHAR(20) NOT NULL CHECK (status IN ('active','completed','cancelled')),
    FOREIGN KEY (member_id) REFERENCES Users(user_id)
);

-- Rooms
CREATE TABLE Room (
    room_id SERIAL PRIMARY KEY,
    room_name VARCHAR(50) NOT NULL UNIQUE,
    capacity INT NOT NULL CHECK (capacity > 0)
);

-- Sessions
CREATE TABLE Session (
    session_id SERIAL PRIMARY KEY,
    session_type VARCHAR(10) NOT NULL CHECK (session_type IN ('PT','Class')),
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP NOT NULL,
    status VARCHAR(20) NOT NULL CHECK (status IN ('scheduled','cancelled','completed')),
    capacity INT NOT NULL CHECK (capacity > 0),
    trainer_id INT NOT NULL,
    room_id INT NOT NULL,
    FOREIGN KEY (trainer_id) REFERENCES Users(user_id),
    FOREIGN KEY (room_id) REFERENCES Room(room_id),
    CHECK (start_time < end_time)
);

-- Trainer availability
CREATE TABLE TrainerAvailability (
    availability_id SERIAL PRIMARY KEY,
    trainer_id INT NOT NULL,
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP NOT NULL,
    recurrence VARCHAR(20) NOT NULL CHECK (recurrence IN ('none','daily','weekly','monthly')),
    FOREIGN KEY (trainer_id) REFERENCES Users(user_id),
    CHECK (start_time < end_time)
);

-- Enrollments
CREATE TABLE Enrollment (
    enrollment_id SERIAL PRIMARY KEY,
    session_id INT NOT NULL,
    member_id INT NOT NULL,
    booked_at TIMESTAMP DEFAULT NOW(),
    status VARCHAR(20) NOT NULL CHECK (status IN ('booked','cancelled')),
    price NUMERIC(8,2) NOT NULL,
    payment_status VARCHAR(20) NOT NULL CHECK (payment_status IN ('unpaid','paid','refunded')),
    payment_method VARCHAR(20) NOT NULL CHECK (payment_method IN ('cash','card')),
    FOREIGN KEY (session_id) REFERENCES Session(session_id),
    FOREIGN KEY (member_id) REFERENCES Users(user_id),
    UNIQUE (session_id, member_id)
);

-- Equipment
CREATE TABLE Equipment (
    equipment_id SERIAL PRIMARY KEY,
    room_id INT NOT NULL,
    equipment_name VARCHAR(100) NOT NULL,
    status VARCHAR(20) NOT NULL CHECK (status IN ('operational','maintenance','out_of_order')),
    FOREIGN KEY (room_id) REFERENCES Room(room_id)
);

-- Maintenance issues
CREATE TABLE MaintenanceIssue (
    issue_id SERIAL PRIMARY KEY,
    equipment_id INT NOT NULL,
    reported_at TIMESTAMP DEFAULT NOW(),
    description TEXT NOT NULL,
    status VARCHAR(20) NOT NULL CHECK (status IN ('open','in_progress','resolved')),
    resolved_at TIMESTAMP,
    FOREIGN KEY (equipment_id) REFERENCES Equipment(equipment_id)
);

-- Create the dashboard view
CREATE VIEW MemberDashboard AS
SELECT 
    u.user_id,
    u.user_name AS member_name,
    hm.height,
    hm.weight,
    hm.heart_rate,
    hm.body_fat,
    hm.recorded_at AS metric_recorded_at,
    mg.goal_type,
    mg.target_value,
    mg.status AS goal_status,
    s.session_type,
    s.start_time,
    s.end_time,
    e.status AS enrollment_status,
    e.payment_status
FROM Users u
LEFT JOIN HealthMetric hm ON u.user_id = hm.member_id
LEFT JOIN MemberGoal mg ON u.user_id = mg.member_id
LEFT JOIN Enrollment e ON u.user_id = e.member_id
LEFT JOIN Session s ON e.session_id = s.session_id
WHERE u.user_role = 'member';



-- Trigger function: enforce session capacity
CREATE OR REPLACE FUNCTION check_capacity()
RETURNS TRIGGER AS $$
DECLARE
    enrolled_count INT;
    session_capacity INT;
BEGIN
    SELECT COUNT(*) INTO enrolled_count
    FROM Enrollment
    WHERE session_id = NEW.session_id AND status = 'booked';

    SELECT capacity INTO session_capacity
    FROM Session
    WHERE session_id = NEW.session_id;

    IF enrolled_count >= session_capacity THEN
        RAISE EXCEPTION 'Cannot enroll, session is full';
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger: capacity enforcement
CREATE TRIGGER check_capacity_trigger
BEFORE INSERT ON Enrollment
FOR EACH ROW
EXECUTE FUNCTION check_capacity();

-- Index: speed up member enrollment lookups
CREATE INDEX idx_enrollment_member ON Enrollment(member_id);