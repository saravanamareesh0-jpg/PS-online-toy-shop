
import mysql.connector
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def get_connection():

    host = os.environ.get("DB_HOST", "localhost")

    config = {
        "host": host,
        "port": int(os.environ.get("DB_PORT", "3306")),
        "user": os.environ.get("DB_USER", "root"),
        "password": os.environ.get("DB_PASSWORD", ""),
        "database": os.environ.get("DB_NAME", "toy_shop")
    }

    # TiDB Cloud SSL connection
    if host != "localhost":
        config["ssl_ca"] = os.path.join(BASE_DIR, "isrgrootx1.pem")
        config["ssl_verify_cert"] = True
        config["ssl_verify_identity"] = True

    return mysql.connector.connect(**config)
