import os
from dotenv import load_dotenv
import pymysql

# Load variables from .env
load_dotenv()

host = os.getenv('MYSQL_HOST', 'localhost')
port = int(os.getenv('MYSQL_PORT', 3306))
user = os.getenv('MYSQL_USER', 'root')
password = os.getenv('MYSQL_PASSWORD')
database = os.getenv('MYSQL_DATABASE', 'nse_capstone')

if not password:
  raise ValueError(
      'MYSQL_PASSWORD is missing or empty in your .env file. Please add it'
      ' and re-run.'
  )

# Connect to MySQL server (without specifying database first)
conn = pymysql.connect(
    host=host, port=port, user=user, password=password, autocommit=True
)

try:
  with conn.cursor() as cursor:
    # 1. Create database
    cursor.execute(f"""
            CREATE DATABASE IF NOT EXISTS `{database}`
            CHARACTER SET utf8mb4
            COLLATE utf8mb4_0900_ai_ci;
        """)
    cursor.execute(f'USE `{database}`;')

    # 2. Create scored election playbook table
    cursor.execute("""
            CREATE TABLE IF NOT EXISTS nse_election_playbook (
                Name VARCHAR(100) NOT NULL,
                Sector VARCHAR(100) NULL,
                Avg_Daily_Turnover DOUBLE NULL,
                Zero_Vol_Share_Pct DOUBLE NULL,
                Latest_Price_KES DOUBLE NULL,

                Covid20_Ret_Pct DOUBLE NULL,
                Covid20_CAR_Pct DOUBLE NULL,
                Covid20_Ulcer DOUBLE NULL,
                Covid20_Amihud DOUBLE NULL,

                Elec22_Ret_Pct DOUBLE NULL,
                Elec22_CAR_Pct DOUBLE NULL,
                Elec22_Ulcer DOUBLE NULL,
                Elec22_Amihud DOUBLE NULL,

                Macro23_Ret_Pct DOUBLE NULL,
                Macro23_CAR_Pct DOUBLE NULL,
                Macro23_Ulcer DOUBLE NULL,
                Macro23_Amihud DOUBLE NULL,

                GenZ24_Ret_Pct DOUBLE NULL,
                GenZ24_CAR_Pct DOUBLE NULL,
                GenZ24_Ulcer DOUBLE NULL,
                GenZ24_Amihud DOUBLE NULL,

                Avg_Shock_Ret_Pct DOUBLE NULL,
                Avg_Shock_CAR_Pct DOUBLE NULL,
                Avg_Shock_Ulcer DOUBLE NULL,
                Avg_Shock_Amihud DOUBLE NULL,
                Resilience_Score DOUBLE NULL,
                Fragility_Score DOUBLE NULL,
                Playbook_Bucket VARCHAR(50) NULL,

                PRIMARY KEY (Name),
                INDEX idx_playbook_sector (Sector),
                INDEX idx_playbook_bucket (Playbook_Bucket)
            ) ENGINE=InnoDB;
        """)

    # 3. Create cleaned daily stock prices table
    cursor.execute("""
            CREATE TABLE IF NOT EXISTS nse_master_prices (
                Stock_code VARCHAR(30) NULL,
                Name VARCHAR(100) NOT NULL,
                Sector VARCHAR(100) NULL,
                Date DATE NOT NULL,
                Day_Price DOUBLE NULL,
                Previous_Price DOUBLE NULL,
                Price_Change DOUBLE NULL,
                Pct_Change DOUBLE NULL,
                Volume DOUBLE NULL,
                Daily_Turnover DOUBLE NULL,
                Daily_Return DOUBLE NULL,

                PRIMARY KEY (Name, Date),
                INDEX idx_prices_date (Date),
                INDEX idx_prices_sector (Sector),
                CONSTRAINT fk_prices_playbook
                  FOREIGN KEY (Name) REFERENCES nse_election_playbook (Name)
                  ON UPDATE CASCADE
                  ON DELETE RESTRICT
            ) ENGINE=InnoDB;
        """)

    # Verify created tables
    cursor.execute('SHOW TABLES;')
    tables = [row[0] for row in cursor.fetchall()]
    print(f'Connected to `{database}`. Tables ready:', tables)
finally:
  conn.close()