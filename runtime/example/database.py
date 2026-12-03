#!/usr/bin/env python3
import sys
import os
import shutil
import subprocess

import requests

from env import *
from helpers import *

def pg_env(password=None):
  env = os.environ.copy()
  env["PGPASSWORD"] = password or ADMIN_PASSWORD
  return env


def psql(sql_cmd, quiet=True):
  if not shutil.which("psql"):
    error("psql is not available. Please install PostgreSQL client utilities.")
    sys.exit(1)
  execute(f'psql -q -d "{ADMIN_DB}" -h "{DB_HOST}" -p {DB_PORT} -U "{ADMIN_USER}" -c "{sql_cmd}"', env=pg_env(), quiet=quiet)


def drop_db():
  info(f"Dropping database '{DB_NAME}' if exists...")
  psql(f"DROP DATABASE IF EXISTS {DB_NAME} WITH (FORCE)")
  shutil.rmtree(os.path.join(ODOO_DATA_DIR, "filestore", DB_NAME), ignore_errors=True)
  success("Database dropped.")


def init_db():
  drop_db()
  info(f"Creating database '{DB_NAME}'...")
  psql(f"CREATE DATABASE {DB_NAME}")
  success("Database created.")


def grant_permission():
  info(f"Granting database permissions to user '{DB_ADMIN}'...")
  psql(f"GRANT ALL PRIVILEGES ON DATABASE {DB_NAME} TO {DB_ADMIN}")
  psql(f"ALTER DATABASE {DB_NAME} OWNER TO {DB_ADMIN}")
  psql(f"ALTER SCHEMA public OWNER TO {DB_ADMIN}")
  psql(f"ALTER USER {DB_ADMIN} WITH CREATEDB")
  success("Permissions granted.")


def init_admin():
  info(f"Checking user '{DB_ADMIN}'...")
  res = subprocess.run(
    f'psql -d "{ADMIN_DB}" -h "{DB_HOST}" -p {DB_PORT} -U "{ADMIN_USER}" -tAc "SELECT 1 FROM pg_roles WHERE rolname=\'{DB_ADMIN}\'"',
    shell=True, capture_output=True, text=True, env=pg_env()
  )
  if res.stdout.strip() == "1":
    warning(f"User '{DB_ADMIN}' already exists. Skipping creation.")
  else:
    psql(f"CREATE USER {DB_ADMIN} WITH PASSWORD '{DB_PASSWORD}'")
    success(f"User '{DB_ADMIN}' created.")
  grant_permission()


def init():
  init_db()
  init_admin()
  if os.path.exists("./data"):
    shutil.rmtree("./data")
  success("Initialization complete.")


def dump():
  """Backup qua /web/database/backup của Odoo: file .zip gồm database + filestore"""
  os.makedirs(DUMP_DIR, exist_ok=True)
  info(f"Backing up database '{DB_NAME}' to {DUMP_FILE}...")
  response = requests.post(
    f"{ODOO_URL}/web/database/backup",
    data={"master_pwd": ODOO_MASTER_PASSWORD, "name": DB_NAME, "backup_format": "zip"},
    stream=True,
  )
  # Odoo trả lỗi dạng trang HTML thay vì file
  if "octet-stream" not in response.headers.get("Content-Type", ""):
    error(f"Backup failed: {response.status_code}. Kiểm tra master password, list_db và log Odoo.")
    sys.exit(1)

  with open(DUMP_FILE, "wb") as f:
    for chunk in response.iter_content(chunk_size=1024 * 1024):
      f.write(chunk)
  success(f"Dump completed: {DUMP_FILE}")


def show_help():
  print("""
Usage: Manipulating database
  python database.py [COMMAND] [OPTION]

Commands:
  dump               Backup database + filestore (.zip) qua API của Odoo
  initial            Initialize Database & Admin User
  init-db            Initialize Database
  init-admin         Initialize Admin User
  grant-permission   Grant DB permissions
  drop-db            Drop Database
""")


def main():
  if len(sys.argv) < 2:
    warning("No command provided. Showing help...")
    show_help()
    sys.exit(1)

  cmd = sys.argv[1]
  if cmd == "dump":
    dump()
  elif cmd == "initial":
    init()
  elif cmd == "init-db":
    init_db()
  elif cmd == "init-admin":
    init_admin()
  elif cmd == "grant-permission":
    grant_permission()
  elif cmd == "drop-db":
    drop_db()
  elif cmd == "help":
    show_help()
  else:
    show_help()


if __name__ == "__main__":
  main()
