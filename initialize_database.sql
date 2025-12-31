-- Initialize Library Management Database
CREATE DATABASE IF NOT EXISTS library_db;
USE library_db;

-- Create Books table
CREATE TABLE IF NOT EXISTS books (
    id VARCHAR(20) PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    author VARCHAR(255),
    isbn VARCHAR(13),
    status VARCHAR(20) DEFAULT 'Available',
    borrower_name VARCHAR(255),
    borrow_date DATE,
    return_date DATE
);

-- Add sample books (optional)
INSERT INTO books (id, title, author, isbn, status)
VALUES 
    ('B001', 'The Great Gatsby', 'F. Scott Fitzgerald', '9780743273565', 'Available'),
    ('B002', 'To Kill a Mockingbird', 'Harper Lee', '9780446310789', 'Available');