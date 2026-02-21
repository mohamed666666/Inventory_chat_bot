"""
SQLite in-memory database setup with schema and mock data.
"""
import sqlite3
from typing import List, Dict, Any


def create_database() -> sqlite3.Connection:
    """
    Create in-memory SQLite database with schema and mock data.
    
    Returns:
        sqlite3.Connection: Database connection
    """
    conn = sqlite3.connect(':memory:')
    conn.row_factory = sqlite3.Row  # Enable column access by name
    
    cursor = conn.cursor()
    
    # Create schema
    cursor.executescript("""
        -- Sites table
        CREATE TABLE Sites (
            SiteId INTEGER PRIMARY KEY,
            SiteName TEXT NOT NULL,
            Location TEXT,
            Status TEXT DEFAULT 'Active'
        );
        
        -- Vendors table
        CREATE TABLE Vendors (
            VendorId INTEGER PRIMARY KEY,
            VendorName TEXT NOT NULL,
            ContactEmail TEXT,
            Status TEXT DEFAULT 'Active'
        );
        
        -- Assets table
        CREATE TABLE Assets (
            AssetId INTEGER PRIMARY KEY,
            AssetName TEXT NOT NULL,
            SiteId INTEGER,
            Status TEXT DEFAULT 'Active',
            PurchaseDate TEXT,
            PurchasePrice REAL,
            FOREIGN KEY (SiteId) REFERENCES Sites(SiteId)
        );
        
        -- Bills table
        CREATE TABLE Bills (
            BillId INTEGER PRIMARY KEY,
            VendorId INTEGER,
            Amount REAL NOT NULL,
            BillDate TEXT,
            Status TEXT DEFAULT 'Pending',
            FOREIGN KEY (VendorId) REFERENCES Vendors(VendorId)
        );
        
        -- PurchaseOrders table
        CREATE TABLE PurchaseOrders (
            POId INTEGER PRIMARY KEY,
            VendorId INTEGER,
            Amount REAL NOT NULL,
            OrderDate TEXT,
            Status TEXT DEFAULT 'Pending',
            FOREIGN KEY (VendorId) REFERENCES Vendors(VendorId)
        );
        
        -- SalesOrders table
        CREATE TABLE SalesOrders (
            SOId INTEGER PRIMARY KEY,
            CustomerName TEXT NOT NULL,
            Amount REAL NOT NULL,
            OrderDate TEXT,
            Status TEXT DEFAULT 'Pending'
        );
    """)
    
    # Insert mock data
    cursor.executescript("""
        -- Sites
        INSERT INTO Sites (SiteId, SiteName, Location, Status) VALUES
        (1, 'Headquarters', 'New York', 'Active'),
        (2, 'Warehouse A', 'Chicago', 'Active'),
        (3, 'Warehouse B', 'Los Angeles', 'Active'),
        (4, 'Branch Office', 'Houston', 'Active'),
        (5, 'Distribution Center', 'Miami', 'Active');
        
        -- Vendors
        INSERT INTO Vendors (VendorId, VendorName, ContactEmail, Status) VALUES
        (1, 'Tech Supplies Inc', 'contact@techsupplies.com', 'Active'),
        (2, 'Office Equipment Co', 'sales@officeequip.com', 'Active'),
        (3, 'Industrial Solutions', 'info@industrialsol.com', 'Active'),
        (4, 'Global Procurement', 'procurement@global.com', 'Active'),
        (5, 'Local Suppliers LLC', 'contact@localsuppliers.com', 'Active');
        
        -- Assets
        INSERT INTO Assets (AssetId, AssetName, SiteId, Status, PurchaseDate, PurchasePrice) VALUES
        (1, 'Laptop Computer', 1, 'Active', '2024-01-15', 1200.00),
        (2, 'Office Desk', 1, 'Active', '2024-02-10', 450.00),
        (3, 'Printer', 2, 'Active', '2024-01-20', 350.00),
        (4, 'Server Rack', 1, 'Active', '2024-03-05', 2500.00),
        (5, 'Forklift', 2, 'Active', '2024-02-28', 15000.00),
        (6, 'Delivery Van', 3, 'Active', '2024-01-10', 35000.00),
        (7, 'Office Chair', 1, 'Active', '2024-02-15', 200.00),
        (8, 'Security Camera System', 4, 'Active', '2024-03-12', 1800.00),
        (9, 'HVAC Unit', 2, 'Active', '2024-01-25', 5000.00),
        (10, 'Storage Shelving', 2, 'Disposed', '2023-12-01', 800.00);
        
        -- Bills
        INSERT INTO Bills (BillId, VendorId, Amount, BillDate, Status) VALUES
        (1, 1, 5000.00, '2024-03-01', 'Paid'),
        (2, 2, 3200.00, '2024-03-05', 'Pending'),
        (3, 3, 15000.00, '2024-03-10', 'Paid'),
        (4, 1, 2800.00, '2024-03-15', 'Pending'),
        (5, 4, 12000.00, '2024-03-20', 'Pending'),
        (6, 2, 4500.00, '2024-02-25', 'Paid'),
        (7, 5, 2100.00, '2024-03-18', 'Pending');
        
        -- PurchaseOrders
        INSERT INTO PurchaseOrders (POId, VendorId, Amount, OrderDate, Status) VALUES
        (1, 1, 8000.00, '2024-03-25', 'Pending'),
        (2, 3, 25000.00, '2024-03-22', 'Approved'),
        (3, 2, 5500.00, '2024-03-28', 'Pending'),
        (4, 4, 18000.00, '2024-03-20', 'Approved'),
        (5, 1, 3200.00, '2024-03-15', 'Pending'),
        (6, 5, 4200.00, '2024-03-10', 'Approved');
        
        -- SalesOrders
        INSERT INTO SalesOrders (SOId, CustomerName, Amount, OrderDate, Status) VALUES
        (1, 'ABC Corporation', 15000.00, '2024-03-01', 'Completed'),
        (2, 'XYZ Industries', 22000.00, '2024-03-05', 'Pending'),
        (3, 'Global Trading Co', 18000.00, '2024-03-10', 'Completed'),
        (4, 'Tech Solutions Inc', 12500.00, '2024-03-15', 'Pending'),
        (5, 'Manufacturing Ltd', 30000.00, '2024-03-20', 'Completed'),
        (6, 'Retail Partners', 8500.00, '2024-03-25', 'Pending');
    """)
    
    conn.commit()
    return conn


def get_database_schema(conn: sqlite3.Connection) -> str:
    """
    Extract database schema information and return formatted string.
    
    Args:
        conn: Database connection
    
    Returns:
        Formatted schema string with table and column information
    """
    cursor = conn.cursor()
    schema_parts = []
    
    # Get all table names
    cursor.execute("""
        SELECT name FROM sqlite_master 
        WHERE type='table' 
        ORDER BY name
    """)
    tables = cursor.fetchall()
    
    for table_row in tables:
        table_name = table_row[0]
        schema_parts.append(f"Table: {table_name}")
        
        # Get column information for this table
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        
        for col in columns:
            col_name = col[1]  # Column name
            col_type = col[2]  # Column type
            schema_parts.append(f"  - {col_name} ({col_type})")
        
        schema_parts.append("")  # Empty line between tables
    
    return "\n".join(schema_parts)


def execute_query(conn: sqlite3.Connection, sql: str) -> List[Dict[str, Any]]:
    """
    Execute a SQL query and return results as list of dictionaries.
    
    Args:
        conn: Database connection
        sql: SQL query string (must be SELECT only)
    
    Returns:
        List of dictionaries representing rows
    
    Raises:
        ValueError: If query is not a SELECT statement
    """
    # Security check: only allow SELECT statements
    sql_upper = sql.strip().upper()
    if not sql_upper.startswith('SELECT'):
        raise ValueError("Only SELECT statements are allowed")
    
    cursor = conn.cursor()
    cursor.execute(sql)
    
    # Convert rows to dictionaries
    rows = cursor.fetchall()
    return [dict(row) for row in rows]

