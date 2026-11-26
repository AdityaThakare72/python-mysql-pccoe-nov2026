-- Setup script for the Python with MySQL session
-- Run with:  mysql -u <user> -p < python_mysql_setup.sql
-- (works the same on MySQL 8 and MariaDB)

CREATE DATABASE IF NOT EXISTS python_demo;
USE python_demo;

DROP TABLE IF EXISTS enrollments;
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS courses;
DROP TABLE IF EXISTS employees;
DROP TABLE IF EXISTS accounts;
DROP TABLE IF EXISTS products;

-- Payroll (Assignment 6 - I)
CREATE TABLE employees (
    emp_id      INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(50)  NOT NULL,
    department  VARCHAR(30)  NOT NULL,
    basic_pay   DECIMAL(10,2) NOT NULL,
    allowances  DECIMAL(10,2) NOT NULL DEFAULT 0,
    deductions  DECIMAL(10,2) NOT NULL DEFAULT 0,
    net_salary  DECIMAL(10,2)
);

INSERT INTO employees (name, department, basic_pay, allowances, deductions, net_salary) VALUES
('Amit Kale',     'IT',      40000, 8000, 3000, 45000),
('Riya Sawant',   'HR',      35000, 6000, 2500, 38500),
('Vikram Rane',   'Finance', 50000, 10000, 5000, 55000),
('Sakshi Mane',   'IT',      45000, 9000, 4000, 50000),
('Nikhil Gaikwad','Sales',   30000, 7000, 2000, 35000);

-- Banking (Assignment 6 - II)
CREATE TABLE accounts (
    acc_no   INT PRIMARY KEY,
    holder   VARCHAR(50) NOT NULL,
    balance  DECIMAL(12,2) NOT NULL CHECK (balance >= 0)
);

INSERT INTO accounts VALUES
(1001, 'Amit Kale',   25000),
(1002, 'Riya Sawant', 10000),
(1003, 'Vikram Rane',  5000);

-- Students / courses (JOIN example)
CREATE TABLE students (
    student_id INT AUTO_INCREMENT PRIMARY KEY,
    name       VARCHAR(50) NOT NULL,
    grade      INT
);

CREATE TABLE courses (
    course_id INT AUTO_INCREMENT PRIMARY KEY,
    title     VARCHAR(50) NOT NULL
);

CREATE TABLE enrollments (
    student_id INT,
    course_id  INT,
    PRIMARY KEY (student_id, course_id),
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (course_id)  REFERENCES courses(course_id)
);

INSERT INTO students (name, grade) VALUES
('Aarav Patil', 78), ('Sneha Kulkarni', 92), ('Rohan Deshmukh', 55), ('Tanvi Bhosale', 95);

INSERT INTO courses (title) VALUES ('Python'), ('DBMS'), ('Data Science');

INSERT INTO enrollments VALUES (1,1), (1,2), (2,1), (2,3), (3,2), (4,1), (4,2), (4,3);
