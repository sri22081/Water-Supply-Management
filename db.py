import oracledb
import config
oracledb.init_oracle_client(lib_dir=r"C:\Users\oorji\Downloads\instantclient-basic-windows.x64-23.7.0.25.01\instantclient_23_7")

def get_connection():
    connection = oracledb.connect(
        user=config.username,
        password=config.password,
        dsn=config.dsn
    )
    return connection