-- ============================================================
-- LIBRARY MANAGEMENT SYSTEM
-- ULTIMATE FINAL VERSION
-- ORACLE SQL + PL/SQL
-- DJANGO/API READY
-- ============================================================


-- ============================================================
-- SECTION 1: CLEAN DATABASE
-- ============================================================

BEGIN
    FOR t IN (
        SELECT table_name
        FROM user_tables
    )
    LOOP
        EXECUTE IMMEDIATE
            'DROP TABLE ' || t.table_name || ' CASCADE CONSTRAINTS';
    END LOOP;
END;
/

BEGIN
    FOR v IN (
        SELECT view_name
        FROM user_views
    )
    LOOP
        EXECUTE IMMEDIATE
            'DROP VIEW ' || v.view_name;
    END LOOP;
END;
/

BEGIN
    FOR p IN (
        SELECT object_name, object_type
        FROM user_objects
        WHERE object_type IN ('PROCEDURE','FUNCTION','TRIGGER')
    )
    LOOP
        EXECUTE IMMEDIATE
            'DROP ' || p.object_type || ' ' || p.object_name;
    END LOOP;
END;
/

COMMIT;


-- ============================================================
-- SECTION 2: CREATE TABLES
-- ============================================================

-- =========================
-- ROLES
-- =========================
CREATE TABLE roles (
    role_id NUMBER GENERATED AS IDENTITY PRIMARY KEY,

    role_name VARCHAR2(30) UNIQUE NOT NULL,

    description VARCHAR2(200)
);


-- =========================
-- MEMBERSHIP TYPES
-- =========================
CREATE TABLE membership_types (
    membership_type_id NUMBER GENERATED AS IDENTITY PRIMARY KEY,

    type_name VARCHAR2(50) UNIQUE NOT NULL,

    max_books_allowed NUMBER(3) NOT NULL,

    loan_duration_days NUMBER(3) NOT NULL,

    CONSTRAINT chk_max_books
        CHECK (max_books_allowed > 0),

    CONSTRAINT chk_loan_days
        CHECK (loan_duration_days > 0)
);


-- =========================
-- MEMBERS
-- =========================
CREATE TABLE members (
    member_id NUMBER GENERATED AS IDENTITY PRIMARY KEY,

    full_name VARCHAR2(100) NOT NULL,

    email VARCHAR2(150) UNIQUE NOT NULL,

    phone VARCHAR2(20),

    address VARCHAR2(300),

    status VARCHAR2(20)
        DEFAULT 'active'
        NOT NULL,

    join_date DATE
        DEFAULT SYSDATE
        NOT NULL,

    membership_type_id NUMBER NOT NULL,

    created_at TIMESTAMP
        DEFAULT SYSTIMESTAMP
        NOT NULL,

    updated_at TIMESTAMP
        DEFAULT SYSTIMESTAMP
        NOT NULL,

    CONSTRAINT chk_member_status
        CHECK (status IN ('active','inactive')),

    CONSTRAINT fk_member_type
        FOREIGN KEY (membership_type_id)
        REFERENCES membership_types(membership_type_id)
);


-- =========================
-- STAFF
-- =========================
CREATE TABLE staff (
    staff_id NUMBER GENERATED AS IDENTITY PRIMARY KEY,

    full_name VARCHAR2(100) NOT NULL,

    job_title VARCHAR2(50) NOT NULL,

    email VARCHAR2(150) UNIQUE,

    phone VARCHAR2(20)
);


-- =========================
-- USERS
-- =========================
CREATE TABLE users (
    user_id NUMBER GENERATED AS IDENTITY PRIMARY KEY,

    username VARCHAR2(50) UNIQUE NOT NULL,

    email VARCHAR2(150) UNIQUE NOT NULL,

    password_hash VARCHAR2(255) NOT NULL,

    role_id NUMBER NOT NULL,

    member_id NUMBER,

    staff_id NUMBER,

    is_active NUMBER(1)
        DEFAULT 1
        NOT NULL,

    last_login TIMESTAMP,

    created_at TIMESTAMP
        DEFAULT SYSTIMESTAMP
        NOT NULL,

    updated_at TIMESTAMP
        DEFAULT SYSTIMESTAMP
        NOT NULL,

    CONSTRAINT chk_user_active
        CHECK (is_active IN (0,1)),

    CONSTRAINT chk_user_type
        CHECK (
            (member_id IS NOT NULL AND staff_id IS NULL)
            OR
            (member_id IS NULL AND staff_id IS NOT NULL)
        ),

    CONSTRAINT fk_user_role
        FOREIGN KEY (role_id)
        REFERENCES roles(role_id),

    CONSTRAINT fk_user_member
        FOREIGN KEY (member_id)
        REFERENCES members(member_id),

    CONSTRAINT fk_user_staff
        FOREIGN KEY (staff_id)
        REFERENCES staff(staff_id)
);


-- =========================
-- CATEGORIES
-- =========================
CREATE TABLE categories (
    category_id NUMBER GENERATED AS IDENTITY PRIMARY KEY,

    category_name VARCHAR2(100)
        UNIQUE
        NOT NULL
);


-- =========================
-- PUBLISHERS
-- =========================
CREATE TABLE publishers (
    publisher_id NUMBER GENERATED AS IDENTITY PRIMARY KEY,

    publisher_name VARCHAR2(150)
        NOT NULL,

    address VARCHAR2(300)
);


-- =========================
-- AUTHORS
-- =========================
CREATE TABLE authors (
    author_id NUMBER GENERATED AS IDENTITY PRIMARY KEY,

    author_name VARCHAR2(100)
        NOT NULL,

    country VARCHAR2(80)
);


-- =========================
-- BOOKS
-- =========================
CREATE TABLE books (
    book_id NUMBER GENERATED AS IDENTITY PRIMARY KEY,

    title VARCHAR2(255)
        NOT NULL,

    isbn VARCHAR2(30)
        UNIQUE,

    publish_year NUMBER(4),

    category_id NUMBER NOT NULL,

    publisher_id NUMBER NOT NULL,

    shelf_location VARCHAR2(50),

    -- NEW BOOK COVER FIELD
    book_cover VARCHAR2(500),

    created_at TIMESTAMP
        DEFAULT SYSTIMESTAMP
        NOT NULL,

    updated_at TIMESTAMP
        DEFAULT SYSTIMESTAMP
        NOT NULL,

    CONSTRAINT chk_publish_year
        CHECK (publish_year BETWEEN 1000 AND 9999),

    CONSTRAINT fk_book_category
        FOREIGN KEY (category_id)
        REFERENCES categories(category_id),

    CONSTRAINT fk_book_publisher
        FOREIGN KEY (publisher_id)
        REFERENCES publishers(publisher_id)
);


-- =========================
-- BOOK COPIES
-- =========================
CREATE TABLE book_copies (
    copy_id NUMBER GENERATED AS IDENTITY PRIMARY KEY,

    book_id NUMBER NOT NULL,

    barcode VARCHAR2(50)
        UNIQUE
        NOT NULL,

    status VARCHAR2(20)
        DEFAULT 'available'
        NOT NULL,

    updated_at TIMESTAMP
        DEFAULT SYSTIMESTAMP
        NOT NULL,

    CONSTRAINT chk_copy_status
        CHECK (status IN (
            'available',
            'borrowed',
            'lost',
            'damaged'
        )),

    CONSTRAINT fk_copy_book
        FOREIGN KEY (book_id)
        REFERENCES books(book_id)
);


-- =========================
-- BOOK AUTHORS
-- =========================
CREATE TABLE book_authors (
    book_id NUMBER NOT NULL,

    author_id NUMBER NOT NULL,

    CONSTRAINT pk_book_authors
        PRIMARY KEY (book_id, author_id),

    CONSTRAINT fk_ba_book
        FOREIGN KEY (book_id)
        REFERENCES books(book_id),

    CONSTRAINT fk_ba_author
        FOREIGN KEY (author_id)
        REFERENCES authors(author_id)
);


-- =========================
-- LOANS
-- =========================
CREATE TABLE loans (
    loan_id NUMBER GENERATED AS IDENTITY PRIMARY KEY,

    member_id NUMBER NOT NULL,

    staff_id NUMBER NOT NULL,

    loan_date DATE
        DEFAULT SYSDATE
        NOT NULL,

    due_date DATE NOT NULL,

    return_date DATE,

    status VARCHAR2(20)
        DEFAULT 'borrowed'
        NOT NULL,

    created_at TIMESTAMP
        DEFAULT SYSTIMESTAMP
        NOT NULL,

    updated_at TIMESTAMP
        DEFAULT SYSTIMESTAMP
        NOT NULL,

    CONSTRAINT chk_loan_status
        CHECK (status IN (
            'borrowed',
            'returned',
            'late',
            'lost'
        )),

    CONSTRAINT fk_loan_member
        FOREIGN KEY (member_id)
        REFERENCES members(member_id),

    CONSTRAINT fk_loan_staff
        FOREIGN KEY (staff_id)
        REFERENCES staff(staff_id)
);


-- =========================
-- LOAN DETAILS
-- =========================
CREATE TABLE loan_details (
    loan_detail_id NUMBER GENERATED AS IDENTITY PRIMARY KEY,

    loan_id NUMBER NOT NULL,

    copy_id NUMBER NOT NULL,

    return_date DATE,

    status VARCHAR2(20)
        DEFAULT 'borrowed',

    created_at TIMESTAMP
        DEFAULT SYSTIMESTAMP
        NOT NULL,

    updated_at TIMESTAMP
        DEFAULT SYSTIMESTAMP
        NOT NULL,

    CONSTRAINT uq_loan_copy
        UNIQUE (loan_id, copy_id),

    CONSTRAINT chk_ld_status
        CHECK (status IN (
            'borrowed',
            'returned',
            'late',
            'lost'
        )),

    CONSTRAINT fk_ld_loan
        FOREIGN KEY (loan_id)
        REFERENCES loans(loan_id),

    CONSTRAINT fk_ld_copy
        FOREIGN KEY (copy_id)
        REFERENCES book_copies(copy_id)
);


-- =========================
-- RESERVATIONS
-- =========================
CREATE TABLE reservations (
    reservation_id NUMBER GENERATED AS IDENTITY PRIMARY KEY,

    member_id NUMBER NOT NULL,

    book_id NUMBER NOT NULL,

    expiry_date DATE,

    priority NUMBER(3)
        DEFAULT 1
        NOT NULL,

    status VARCHAR2(20)
        DEFAULT 'pending'
        NOT NULL,

    created_at TIMESTAMP
        DEFAULT SYSTIMESTAMP
        NOT NULL,

    CONSTRAINT chk_reservation_status
        CHECK (status IN (
            'pending',
            'fulfilled',
            'cancelled'
        )),

    CONSTRAINT fk_res_member
        FOREIGN KEY (member_id)
        REFERENCES members(member_id),

    CONSTRAINT fk_res_book
        FOREIGN KEY (book_id)
        REFERENCES books(book_id)
);


-- =========================
-- FINES
-- =========================
CREATE TABLE fines (
    fine_id NUMBER GENERATED AS IDENTITY PRIMARY KEY,

    loan_detail_id NUMBER NOT NULL,

    overdue_days NUMBER(5)
        NOT NULL,

    amount NUMBER(10,2)
        NOT NULL,

    fine_status VARCHAR2(20)
        DEFAULT 'unpaid'
        NOT NULL,

    calculated_date DATE
        DEFAULT SYSDATE
        NOT NULL,

    paid_date DATE,

    updated_at TIMESTAMP
        DEFAULT SYSTIMESTAMP
        NOT NULL,

    CONSTRAINT chk_fine_status
        CHECK (fine_status IN ('paid','unpaid')),

    CONSTRAINT chk_fine_amount
        CHECK (amount >= 0),

    CONSTRAINT fk_fine_detail
        FOREIGN KEY (loan_detail_id)
        REFERENCES loan_details(loan_detail_id)
);


-- =========================
-- LOAN PROCESS
-- =========================
CREATE TABLE loan_process (
    process_id NUMBER GENERATED AS IDENTITY PRIMARY KEY,

    loan_id NUMBER NOT NULL,

    action VARCHAR2(20)
        NOT NULL,

    old_status VARCHAR2(20),

    new_status VARCHAR2(20),

    action_date TIMESTAMP
        DEFAULT SYSTIMESTAMP
        NOT NULL,

    staff_id NUMBER NOT NULL,

    description VARCHAR2(500),

    CONSTRAINT chk_process_action
        CHECK (action IN (
            'borrow',
            'return',
            'fine',
            'lost'
        )),

    CONSTRAINT fk_lp_loan
        FOREIGN KEY (loan_id)
        REFERENCES loans(loan_id),

    CONSTRAINT fk_lp_staff
        FOREIGN KEY (staff_id)
        REFERENCES staff(staff_id)
);


-- ============================================================
-- SECTION 3: INDEXES
-- ============================================================

CREATE INDEX idx_copy_status
ON book_copies(status);

CREATE INDEX idx_loans_member
ON loans(member_id);

CREATE INDEX idx_loans_status
ON loans(status);

CREATE INDEX idx_fine_status
ON fines(fine_status);


-- ============================================================
-- SECTION 4: SAMPLE DATA
-- ============================================================

-- Roles
INSERT INTO roles(role_name, description)
VALUES ('admin', 'System administrator');

INSERT INTO roles(role_name, description)
VALUES ('staff', 'Library staff');

INSERT INTO roles(role_name, description)
VALUES ('member', 'Library member');


-- Membership Types
INSERT INTO membership_types(
    type_name,
    max_books_allowed,
    loan_duration_days
)
VALUES ('Student', 3, 14);

INSERT INTO membership_types(
    type_name,
    max_books_allowed,
    loan_duration_days
)
VALUES ('Staff', 5, 30);

INSERT INTO membership_types(
    type_name,
    max_books_allowed,
    loan_duration_days
)
VALUES ('VIP', 10, 60);


-- Staff
INSERT INTO staff(
    full_name,
    job_title,
    email,
    phone
)
VALUES (
    'Dara Sok',
    'Librarian',
    'dara@library.com',
    '012111001'
);

INSERT INTO staff(
    full_name,
    job_title,
    email,
    phone
)
VALUES (
    'Maly Chan',
    'Assistant',
    'maly@library.com',
    '012111002'
);


-- Members
INSERT INTO members(
    full_name,
    email,
    phone,
    address,
    membership_type_id
)
VALUES (
    'Sovan Keo',
    'sovan@gmail.com',
    '010001',
    'Phnom Penh',
    1
);

INSERT INTO members(
    full_name,
    email,
    phone,
    address,
    membership_type_id
)
VALUES (
    'Bopha Lim',
    'bopha@gmail.com',
    '010002',
    'Kandal',
    1
);

INSERT INTO members(
    full_name,
    email,
    phone,
    address,
    membership_type_id
)
VALUES (
    'Visal Noun',
    'visal@gmail.com',
    '010003',
    'Takeo',
    2
);


-- Users
INSERT INTO users(
    username,
    email,
    password_hash,
    role_id,
    staff_id
)
VALUES (
    'admin01',
    'admin@library.com',
    'adminhash',
    1,
    1
);

INSERT INTO users(
    username,
    email,
    password_hash,
    role_id,
    member_id
)
VALUES (
    'sovan01',
    'sovan@gmail.com',
    'memberhash',
    3,
    1
);


-- Categories
INSERT INTO categories(category_name)
VALUES ('Database');

INSERT INTO categories(category_name)
VALUES ('Programming');

INSERT INTO categories(category_name)
VALUES ('Khmer Literature');


-- Publishers
INSERT INTO publishers(
    publisher_name,
    address
)
VALUES (
    'Reahoo Publishing',
    'Phnom Penh'
);

INSERT INTO publishers(
    publisher_name,
    address
)
VALUES (
    'Peace Book Center',
    'Cambodia'
);


-- Authors
INSERT INTO authors(author_name, country)
VALUES ('Nhok Them', 'Cambodia');

INSERT INTO authors(author_name, country)
VALUES ('Krom Ngoy', 'Cambodia');

INSERT INTO authors(author_name, country)
VALUES ('Yeng Virak', 'Cambodia');


-- Books
INSERT INTO books(
    title,
    isbn,
    publish_year,
    category_id,
    publisher_id,
    shelf_location,
    book_cover
)
VALUES (
    'Kolab Pailin',
    '9781111111111',
    1960,
    3,
    1,
    'K-01',
    '/media/books/kolab_pailin.jpg'
);

INSERT INTO books(
    title,
    isbn,
    publish_year,
    category_id,
    publisher_id,
    shelf_location,
    book_cover
)
VALUES (
    'Oracle SQL Basics',
    '9782222222222',
    2020,
    1,
    2,
    'D-01',
    '/media/books/oracle_sql.jpg'
);

INSERT INTO books(
    title,
    isbn,
    publish_year,
    category_id,
    publisher_id,
    shelf_location,
    book_cover
)
VALUES (
    'PLSQL for Beginners',
    '9783333333333',
    2021,
    1,
    2,
    'D-02',
    '/media/books/plsql.jpg'
);


-- Book Authors
INSERT INTO book_authors VALUES (1,1);
INSERT INTO book_authors VALUES (2,3);
INSERT INTO book_authors VALUES (3,3);


-- Book Copies
INSERT INTO book_copies(
    book_id,
    barcode,
    status
)
VALUES (
    1,
    'BC001',
    'available'
);

INSERT INTO book_copies(
    book_id,
    barcode,
    status
)
VALUES (
    1,
    'BC002',
    'borrowed'
);

INSERT INTO book_copies(
    book_id,
    barcode,
    status
)
VALUES (
    2,
    'BC003',
    'available'
);

INSERT INTO book_copies(
    book_id,
    barcode,
    status
)
VALUES (
    3,
    'BC004',
    'available'
);


-- Loans
INSERT INTO loans(
    member_id,
    staff_id,
    loan_date,
    due_date,
    status
)
VALUES (
    1,
    1,
    DATE '2026-05-01',
    DATE '2026-05-15',
    'borrowed'
);


-- Loan Details
INSERT INTO loan_details(
    loan_id,
    copy_id,
    status
)
VALUES (
    1,
    2,
    'borrowed'
);


-- Reservations
INSERT INTO reservations(
    member_id,
    book_id,
    expiry_date,
    priority,
    status
)
VALUES (
    2,
    1,
    DATE '2026-06-01',
    1,
    'pending'
);

COMMIT;


-- ============================================================
-- SECTION 5: VIEWS
-- ============================================================

CREATE OR REPLACE VIEW vw_active_loans AS
SELECT
    l.loan_id,
    m.full_name AS member_name,
    b.title AS book_title,
    b.book_cover,
    bc.barcode,
    l.loan_date,
    l.due_date,
    l.status
FROM loans l
JOIN members m
    ON l.member_id = m.member_id
JOIN loan_details ld
    ON ld.loan_id = l.loan_id
JOIN book_copies bc
    ON bc.copy_id = ld.copy_id
JOIN books b
    ON b.book_id = bc.book_id
WHERE l.status IN ('borrowed','late');


CREATE OR REPLACE VIEW vw_book_availability AS
SELECT
    b.book_id,
    b.title,
    b.book_cover,

    COUNT(bc.copy_id) AS total_copies,

    SUM(
        CASE
            WHEN bc.status = 'available'
            THEN 1
            ELSE 0
        END
    ) AS available_copies

FROM books b

LEFT JOIN book_copies bc
    ON b.book_id = bc.book_id

GROUP BY
    b.book_id,
    b.title,
    b.book_cover;


-- ============================================================
-- SECTION 6: FUNCTION
-- ============================================================

CREATE OR REPLACE FUNCTION fn_calculate_fine(
    p_due_date DATE
)
RETURN NUMBER
IS
    v_days NUMBER;
BEGIN

    v_days := GREATEST(
        0,
        TRUNC(SYSDATE) - p_due_date
    );

    RETURN v_days * 0.50;

END;
/


-- ============================================================
-- SECTION 7: PROCEDURE
-- ============================================================

CREATE OR REPLACE PROCEDURE sp_return_book(
    p_loan_detail_id NUMBER
)
IS
    v_copy_id NUMBER;
    v_loan_id NUMBER;
BEGIN

    SELECT
        copy_id,
        loan_id
    INTO
        v_copy_id,
        v_loan_id
    FROM loan_details
    WHERE loan_detail_id = p_loan_detail_id;


    UPDATE loan_details
    SET
        status = 'returned',
        return_date = SYSDATE,
        updated_at = SYSTIMESTAMP
    WHERE loan_detail_id = p_loan_detail_id;


    UPDATE book_copies
    SET
        status = 'available',
        updated_at = SYSTIMESTAMP
    WHERE copy_id = v_copy_id;


    UPDATE loans
    SET
        status = 'returned',
        return_date = SYSDATE,
        updated_at = SYSTIMESTAMP
    WHERE loan_id = v_loan_id;


    COMMIT;

    DBMS_OUTPUT.PUT_LINE('Book returned successfully');

END;
/


-- ============================================================
-- SECTION 8: TRIGGERS
-- ============================================================

CREATE OR REPLACE TRIGGER trg_members_updated
BEFORE UPDATE ON members
FOR EACH ROW
BEGIN
    :NEW.updated_at := SYSTIMESTAMP;
END;
/

CREATE OR REPLACE TRIGGER trg_loans_updated
BEFORE UPDATE ON loans
FOR EACH ROW
BEGIN
    :NEW.updated_at := SYSTIMESTAMP;
END;
/

CREATE OR REPLACE TRIGGER trg_books_updated
BEFORE UPDATE ON books
FOR EACH ROW
BEGIN
    :NEW.updated_at := SYSTIMESTAMP;
END;
/

-- ============================================================
-- SECTION 9: TEST QUERIES
-- ============================================================

SELECT * FROM members;

SELECT * FROM books;

SELECT * FROM vw_active_loans;

SELECT * FROM vw_book_availability;


SELECT table_name FROM user_tables ORDER BY 1;
SELECT USER FROM DUAL;

-- Add missing Django columns to users table
ALTER TABLE users ADD is_staff NUMBER(1) DEFAULT 0 NOT NULL;
ALTER TABLE users ADD is_superuser NUMBER(1) DEFAULT 0 NOT NULL;
ALTER TABLE users ADD date_joined TIMESTAMP DEFAULT SYSTIMESTAMP NOT NULL;
COMMIT;
