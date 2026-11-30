-- Database schema for rooms and students.
-- Relationship: one room has many students (students.room references rooms.id).

DROP TABLE IF EXISTS dbo.students;
DROP TABLE IF EXISTS dbo.rooms;

CREATE TABLE dbo.rooms (
    id INT NOT NULL CONSTRAINT PK_rooms PRIMARY KEY,
    name NVARCHAR(100) NOT NULL
);

CREATE TABLE dbo.students (
    id INT NOT NULL CONSTRAINT PK_students PRIMARY KEY,
    name NVARCHAR(100) NOT NULL,
    birthday DATETIME2 NOT NULL,
    room INT NOT NULL,
    sex CHAR(1) NOT NULL,
    CONSTRAINT FK_students_rooms FOREIGN KEY (room) REFERENCES dbo.rooms (id),
    CONSTRAINT CK_students_sex CHECK (sex IN ('M', 'F'))
);
