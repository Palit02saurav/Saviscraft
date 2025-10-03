
import sys
import mysql.connector
from mysql.connector import Error
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                               QLabel, QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                               QTabWidget, QDateEdit, QMessageBox, QComboBox)
from PySide6.QtCore import QDate, Qt
from PySide6.QtGui import QIntValidator, QDoubleValidator

class DatabaseManager:
    def __init__(self):
        self.connection = None
        self.connect()
        
    def connect(self):
        try:
            self.connection = mysql.connector.connect(
                host='localhost',
                user='root', 
                password='',  
                database='billing_app'
            )
            if self.connection.is_connected():
                print("Connected to MySQL database")
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
    
    def disconnect(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("Disconnected from MySQL database")
    
    def execute_query(self, query, params=None, fetch=False):
        cursor = None
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params or ())
            
            if fetch:
                return cursor.fetchall()
            else:
                self.connection.commit()
                return cursor.lastrowid
        except Error as e:
            print(f"Error executing query: {e}")
            return None
        finally:
            if cursor:
                cursor.close()

class CustomerTab(QWidget):
    def __init__(self, db_manager):
        super().__init__()
        self.db_manager = db_manager
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
      
        form_layout = QVBoxLayout()
        
        self.name_input = QLineEdit()
        self.email_input = QLineEdit()
        self.phone_input = QLineEdit()
        self.address_input = QLineEdit()
        
        form_layout.addWidget(QLabel("Name:"))
        form_layout.addWidget(self.name_input)
        form_layout.addWidget(QLabel("Email:"))
        form_layout.addWidget(self.email_input)
        form_layout.addWidget(QLabel("Phone:"))
        form_layout.addWidget(self.phone_input)
        form_layout.addWidget(QLabel("Address:"))
        form_layout.addWidget(self.address_input)
        
       
        button_layout = QHBoxLayout()
        add_button = QPushButton("Add Customer")
        add_button.clicked.connect(self.add_customer)
        button_layout.addWidget(add_button)
        
       
        self.customer_table = QTableWidget()
        self.customer_table.setColumnCount(4)
        self.customer_table.setHorizontalHeaderLabels(["ID", "Name", "Email", "Phone"])
        self.customer_table.setSelectionBehavior(QTableWidget.SelectRows)
        
       
        self.load_customers()
        
        layout.addLayout(form_layout)
        layout.addLayout(button_layout)
        layout.addWidget(self.customer_table)
        
        self.setLayout(layout)
    
    def add_customer(self):
        name = self.name_input.text().strip()
        email = self.email_input.text().strip()
        phone = self.phone_input.text().strip()
        address = self.address_input.text().strip()
        
        if not name:
            QMessageBox.warning(self, "Warning", "Name is required!")
            return
            
        query = """
        INSERT INTO customers (name, email, phone, address)
        VALUES (%s, %s, %s, %s)
        """
        customer_id = self.db_manager.execute_query(query, (name, email, phone, address))
        
        if customer_id:
            QMessageBox.information(self, "Success", "Customer added successfully!")
            self.clear_form()
            self.load_customers()
    
    def clear_form(self):
        self.name_input.clear()
        self.email_input.clear()
        self.phone_input.clear()
        self.address_input.clear()
    
    def load_customers(self):
        query = "SELECT customer_id, name, email, phone FROM customers"
        customers = self.db_manager.execute_query(query, fetch=True)
        
        self.customer_table.setRowCount(0)
        
        if customers:
            self.customer_table.setRowCount(len(customers))
            for row_idx, customer in enumerate(customers):
                for col_idx, value in enumerate(customer):
                    item = QTableWidgetItem(str(value))
                    item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                    self.customer_table.setItem(row_idx, col_idx, item)

class BillingTab(QWidget):
    def __init__(self, db_manager):
        super().__init__()
        self.db_manager = db_manager
        self.current_items = []
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
   
        customer_layout = QHBoxLayout()
        customer_layout.addWidget(QLabel("Customer:"))
        
        self.customer_combo = QComboBox()
        self.load_customers()
        customer_layout.addWidget(self.customer_combo)
        
 
        date_layout = QHBoxLayout()
        date_layout.addWidget(QLabel("Bill Date:"))
        
        self.date_edit = QDateEdit()
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        date_layout.addWidget(self.date_edit)
        
  
        item_form = QVBoxLayout()
        
        self.description_input = QLineEdit()
        self.quantity_input = QLineEdit()
        self.quantity_input.setValidator(QIntValidator(1, 9999))
        self.unit_price_input = QLineEdit()
        self.unit_price_input.setValidator(QDoubleValidator(0, 999999, 2))
        
        item_form.addWidget(QLabel("Item Description:"))
        item_form.addWidget(self.description_input)
        item_form.addWidget(QLabel("Quantity:"))
        item_form.addWidget(self.quantity_input)
        item_form.addWidget(QLabel("Unit Price:"))
        item_form.addWidget(self.unit_price_input)
        
        add_item_button = QPushButton("Add Item")
        add_item_button.clicked.connect(self.add_item)
        item_form.addWidget(add_item_button)
        
        
        self.items_table = QTableWidget()
        self.items_table.setColumnCount(4)
        self.items_table.setHorizontalHeaderLabels(["Description", "Quantity", "Unit Price", "Total"])
        self.items_table.setSelectionBehavior(QTableWidget.SelectRows)
        
     
        total_layout = QHBoxLayout()
        total_layout.addWidget(QLabel("Total Amount:"))
        
        self.total_label = QLabel("0.00")
        total_layout.addWidget(self.total_label)
        
        submit_button = QPushButton("Create Bill")
        submit_button.clicked.connect(self.create_bill)
        total_layout.addWidget(submit_button)
        
        layout.addLayout(customer_layout)
        layout.addLayout(date_layout)
        layout.addLayout(item_form)
        layout.addWidget(self.items_table)
        layout.addLayout(total_layout)
        
        self.setLayout(layout)
    
    def load_customers(self):
        query = "SELECT customer_id, name FROM customers"
        customers = self.db_manager.execute_query(query, fetch=True)
        
        self.customer_combo.clear()
        
        if customers:
            for customer_id, name in customers:
                self.customer_combo.addItem(name, customer_id)
    
    def add_item(self):
        description = self.description_input.text().strip()
        quantity = self.quantity_input.text().strip()
        unit_price = self.unit_price_input.text().strip()
        
        if not description or not quantity or not unit_price:
            QMessageBox.warning(self, "Warning", "All item fields are required!")
            return
            
        quantity = int(quantity)
        unit_price = float(unit_price)
        total = quantity * unit_price
        
        self.current_items.append({
            'description': description,
            'quantity': quantity,
            'unit_price': unit_price,
            'total': total
        })
        
        self.update_items_table()
        self.update_total()
        self.clear_item_form()
    
    def clear_item_form(self):
        self.description_input.clear()
        self.quantity_input.clear()
        self.unit_price_input.clear()
    
    def update_items_table(self):
        self.items_table.setRowCount(len(self.current_items))
        
        for row_idx, item in enumerate(self.current_items):
            self.items_table.setItem(row_idx, 0, QTableWidgetItem(item['description']))
            self.items_table.setItem(row_idx, 1, QTableWidgetItem(str(item['quantity'])))
            self.items_table.setItem(row_idx, 2, QTableWidgetItem(f"{item['unit_price']:.2f}"))
            self.items_table.setItem(row_idx, 3, QTableWidgetItem(f"{item['total']:.2f}"))
    
    def update_total(self):
        total = sum(item['total'] for item in self.current_items)
        self.total_label.setText(f"{total:.2f}")
    
    def create_bill(self):
        if not self.current_items:
            QMessageBox.warning(self, "Warning", "Please add at least one item!")
            return
            
        customer_id = self.customer_combo.currentData()
        if not customer_id:
            QMessageBox.warning(self, "Warning", "Please select a customer!")
            return
            
        bill_date = self.date_edit.date().toString("yyyy-MM-dd")
        total_amount = float(self.total_label.text())
        
       
        try:
            
            bill_query = """
            INSERT INTO bills (customer_id, bill_date, total_amount)
            VALUES (%s, %s, %s)
            """
            bill_id = self.db_manager.execute_query(bill_query, (customer_id, bill_date, total_amount))
            
            if not bill_id:
                raise Exception("Failed to create bill")
            
          
            for item in self.current_items:
                item_query = """
                INSERT INTO bill_items (bill_id, description, quantity, unit_price)
                VALUES (%s, %s, %s, %s)
                """
                self.db_manager.execute_query(item_query, (
                    bill_id,
                    item['description'],
                    item['quantity'],
                    item['unit_price']
                ))
            
            QMessageBox.information(self, "Success", "Bill created successfully!")
            self.reset_form()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to create bill: {str(e)}")
    
    def reset_form(self):
        self.current_items = []
        self.items_table.setRowCount(0)
        self.total_label.setText("0.00")
        self.clear_item_form()

class BillsTab(QWidget):
    def __init__(self, db_manager):
        super().__init__()
        self.db_manager = db_manager
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
       
        filter_layout = QHBoxLayout()
        
        self.customer_combo = QComboBox()
        self.customer_combo.addItem("All Customers", None)
        self.load_customers()
        
        filter_layout.addWidget(QLabel("Filter by Customer:"))
        filter_layout.addWidget(self.customer_combo)
        
        refresh_button = QPushButton("Refresh")
        refresh_button.clicked.connect(self.load_bills)
        filter_layout.addWidget(refresh_button)
        
      
        self.bills_table = QTableWidget()
        self.bills_table.setColumnCount(4)
        self.bills_table.setHorizontalHeaderLabels(["Bill ID", "Customer", "Date", "Total"])
        self.bills_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.bills_table.doubleClicked.connect(self.show_bill_details)
        
  
        self.load_bills()
        
        layout.addLayout(filter_layout)
        layout.addWidget(self.bills_table)
        
        self.setLayout(layout)
    
    def load_customers(self):
        query = "SELECT customer_id, name FROM customers"
        customers = self.db_manager.execute_query(query, fetch=True)
        
        if customers:
            for customer_id, name in customers:
                self.customer_combo.addItem(name, customer_id)
    
    def load_bills(self):
        customer_id = self.customer_combo.currentData()
        
        if customer_id:
            query = """
            SELECT b.bill_id, c.name, b.bill_date, b.total_amount
            FROM bills b
            JOIN customers c ON b.customer_id = c.customer_id
            WHERE b.customer_id = %s
            ORDER BY b.bill_date DESC
            """
            params = (customer_id,)
        else:
            query = """
            SELECT b.bill_id, c.name, b.bill_date, b.total_amount
            FROM bills b
            JOIN customers c ON b.customer_id = c.customer_id
            ORDER BY b.bill_date DESC
            """
            params = None
            
        bills = self.db_manager.execute_query(query, params, fetch=True)
        
        self.bills_table.setRowCount(0)
        
        if bills:
            self.bills_table.setRowCount(len(bills))
            for row_idx, bill in enumerate(bills):
                for col_idx, value in enumerate(bill):
                    item = QTableWidgetItem(str(value) if value is not None else "")
                    item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                    self.bills_table.setItem(row_idx, col_idx, item)
    
    def show_bill_details(self, index):
        bill_id = self.bills_table.item(index.row(), 0).text()
        
        query = """
        SELECT bi.description, bi.quantity, bi.unit_price, 
               (bi.quantity * bi.unit_price) as total
        FROM bill_items bi
        WHERE bi.bill_id = %s
        """
        items = self.db_manager.execute_query(query, (bill_id,), fetch=True)
        
        if not items:
            QMessageBox.information(self, "Bill Details", "No items found for this bill")
            return
            
        details = "Bill Items:\n\n"
        details += "{:<30} {:<10} {:<10} {:<10}\n".format("Description", "Qty", "Price", "Total")
        details += "-" * 60 + "\n"
        
        for item in items:
            details += "{:<30} {:<10} {:<10.2f} {:<10.2f}\n".format(
                item[0], item[1], item[2], item[3]
            )
        
       
        query = """
        SELECT b.bill_id, c.name, b.bill_date, b.total_amount
        FROM bills b
        JOIN customers c ON b.customer_id = c.customer_id
        WHERE b.bill_id = %s
        """
        bill = self.db_manager.execute_query(query, (bill_id,), fetch=True)
        
        if bill:
            summary = "\n\nBill Summary:\n"
            summary += f"Bill ID: {bill[0][0]}\n"
            summary += f"Customer: {bill[0][1]}\n"
            summary += f"Date: {bill[0][2]}\n"
            summary += f"Total Amount: {bill[0][3]:.2f}"
            
            details += summary
        
        QMessageBox.information(self, "Bill Details", details)

class BillingApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db_manager = DatabaseManager()
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle("Billing Application")
        self.setGeometry(100, 100, 800, 600)
        
       
        tabs = QTabWidget()
        
      
        customer_tab = CustomerTab(self.db_manager)
        billing_tab = BillingTab(self.db_manager)
        bills_tab = BillsTab(self.db_manager)
        
        tabs.addTab(customer_tab, "Customers")
        tabs.addTab(billing_tab, "Create Bill")
        tabs.addTab(bills_tab, "View Bills")
        
        self.setCentralWidget(tabs)
    
    def closeEvent(self, event):
        self.db_manager.disconnect()
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    
    try:
        window = BillingApp()
        window.show()
        sys.exit(app.exec())
    except Error as e:
        QMessageBox.critical(None, "Database Error", 
                           f"Could not connect to MySQL database:\n{str(e)}")
        sys.exit(1)