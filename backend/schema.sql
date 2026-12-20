CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(100) NOT NULL,
  email VARCHAR(190) NOT NULL UNIQUE, password_hash VARCHAR(255) NOT NULL);
CREATE TABLE IF NOT EXISTS products (
  id INT PRIMARY KEY, name VARCHAR(150) NOT NULL, price DECIMAL(10,2) NOT NULL);
CREATE TABLE IF NOT EXISTS delivery_slots (
  id INT PRIMARY KEY, label VARCHAR(30) NOT NULL, start_time TIME NOT NULL, end_time TIME NOT NULL,
  capacity INT NOT NULL);
CREATE TABLE IF NOT EXISTS slot_bookings (
  booking_date DATE, slot_id INT, capacity INT NOT NULL, booked INT NOT NULL DEFAULT 0,
  PRIMARY KEY (booking_date, slot_id), FOREIGN KEY (slot_id) REFERENCES delivery_slots(id),
  CHECK (booked <= capacity));
CREATE TABLE IF NOT EXISTS orders (
  id INT AUTO_INCREMENT PRIMARY KEY, user_id INT NOT NULL, booking_date DATE NOT NULL, slot_id INT NOT NULL,
  address VARCHAR(255) NOT NULL, pincode CHAR(6) NOT NULL, latitude DECIMAL(9,6), longitude DECIMAL(9,6),
  total DECIMAL(10,2) NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id),
  FOREIGN KEY (booking_date, slot_id) REFERENCES slot_bookings(booking_date, slot_id));
CREATE TABLE IF NOT EXISTS order_items (
  order_id INT, product_id INT, quantity INT NOT NULL, unit_price DECIMAL(10,2) NOT NULL,
  PRIMARY KEY (order_id, product_id), FOREIGN KEY (order_id) REFERENCES orders(id),
  FOREIGN KEY (product_id) REFERENCES products(id));
CREATE TABLE IF NOT EXISTS delivery_personnel (
  id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(100) NOT NULL, phone VARCHAR(20));
CREATE TABLE IF NOT EXISTS delivery_status (
  order_id INT PRIMARY KEY, personnel_id INT,
  status ENUM('booked','out_for_delivery','delivered','missed') NOT NULL DEFAULT 'booked',
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (order_id) REFERENCES orders(id), FOREIGN KEY (personnel_id) REFERENCES delivery_personnel(id));
INSERT IGNORE INTO products VALUES (1,'Basmati rice, 5 kg',620),(2,'Toor dal, 1 kg',165),
  (3,'Sunflower oil, 1 L',150),(4,'Filter coffee, 500 g',290);
INSERT IGNORE INTO delivery_slots VALUES (1,'9–11 AM','09:00','11:00',10),(2,'11 AM–1 PM','11:00','13:00',10),
  (3,'2–4 PM','14:00','16:00',10),(4,'5–7 PM','17:00','19:00',10);
CREATE TABLE IF NOT EXISTS pincode_locations (
  pincode CHAR(6) PRIMARY KEY, area VARCHAR(60) NOT NULL, latitude DECIMAL(9,6) NOT NULL, longitude DECIMAL(9,6) NOT NULL);
INSERT IGNORE INTO pincode_locations VALUES ('600001','Parrys',13.0878,80.2785),('600004','Mylapore',13.0339,80.2619),
  ('600017','T Nagar',13.0418,80.2341),('600020','Adyar',13.0067,80.2575),('600028','R A Puram',13.0270,80.2655),
  ('600040','Anna Nagar',13.0850,80.2101),('600042','Velachery',12.9815,80.2180),('600096','Perungudi',12.9652,80.2461),
  ('600100','Medavakkam',12.9190,80.1920),('609001','Mayiladuthurai',11.1018,79.6554);
