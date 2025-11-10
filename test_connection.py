import oracledb

# Load the Instant Client library manually
oracledb.init_oracle_client(lib_dir=r"C:\Users\oorji\Downloads\instantclient-basic-windows.x64-23.7.0.25.01\instantclient_23_7")

# Now make a connection
try:
    connection = oracledb.connect(
        user="OORJA",
        password="OORJA",
        dsn="localhost/XE"
    )
    print("Connected successfully!")
except oracledb.Error as error:
    print(f"Database connection error: {error}")