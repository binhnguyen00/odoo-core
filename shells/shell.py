#!/usr/bin/env python3
"""
Odoo Shell CLI tool for AI Agents.

Usage:
  python server/modules/shells/shell.py [options] command [args...]

Examples:
  python server/modules/shells/shell.py inspect -m 'res.partner'
  python server/modules/shells/shell.py search_read -m 'res.partner' -d '[]' -f '["name", "email"]'
  python server/modules/shells/shell.py --rollback create -m 'res.partner' -v '{"name": "John", "email": "john@example.com"}'
  python server/modules/shells/shell.py --rollback write -m 'res.partner' -i '[1]' -v '{"name": "Updated"}'
  python server/modules/shells/shell.py --rollback unlink -m 'res.partner' -i '[1]'
  python server/modules/shells/shell.py --rollback call_kw -m 'res.partner' --method search_count --args '[[]]'
  python server/modules/shells/shell.py -u core inspect -m 'res.partner'
  python server/modules/shells/shell.py exec --code "print(env['res.partner'].search_count([]))"
"""

import argparse
import os
import runpy
import sys
import traceback
import warnings
from typing import cast
warnings.filterwarnings("ignore")


# setup and init odoo env
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
MODULES_DIR = os.path.dirname(CURRENT_DIR)
RUNTIME_DIR = os.path.abspath(os.path.join(CURRENT_DIR, "../../runtime/dev"))
VENV = os.path.join(RUNTIME_DIR, ".venv")
PYTHON = os.path.join(VENV, "bin", "python")

if os.path.realpath(sys.prefix) != os.path.realpath(VENV):
  if not os.access(PYTHON, os.X_OK):
    raise RuntimeError(f"DEV Python not found: {PYTHON}")
  os.execv(PYTHON, [PYTHON, os.path.abspath(__file__), *sys.argv[1:]])

dev_settings = runpy.run_path(os.path.join(RUNTIME_DIR, "env.py"))
odoo_dir = cast(str, dev_settings["ODOO_DIR"])
odoo_config_file = cast(str, dev_settings["ODOO_CONFIG_FILE"])
database_name = cast(str, dev_settings["DB_NAME"])

if MODULES_DIR not in sys.path:
  sys.path.insert(0, MODULES_DIR)

if odoo_dir not in sys.path:
  sys.path.insert(0, odoo_dir)

os.environ.setdefault("ODOO_CONF", odoo_config_file)
os.environ.setdefault("ODOO_DB", database_name)

# import tools after init odoo env
try:
  from orm import *
except ImportError:
  raise RuntimeError("Unable to import ORM modules. Please run `python server/modules/shell.py --code \"print(\"ORM modules imported successfully\")\"` to initialize the environment.")

MUTATION_TOOLS = {"create", "write", "unlink", "call_kw", "exec"}
TOOLS_MAP: dict = {
  "search_read": SearchReadTool,
  "create": CreateTool,
  "write": WriteTool,
  "unlink": UnlinkTool,
  "call_kw": CallKwTool,
  "inspect": InspectTool,
  "exec": ExecTool,
}


def main():
  parser = argparse.ArgumentParser(description="Odoo Shell CLI Tool for AI Agents")
  parser.add_argument("--config", help="Path to odoo.conf (defaults to dev config)")
  parser.add_argument("--db", help="Database name (defaults to ODOO_DB or dev)")
  parser.add_argument("-u", "--update", help="Update Odoo module(s) before running tool (comma-separated)")
  parser.add_argument("--rollback", action="store_true", help="Force transaction rollback")
  parser.add_argument("--verbose", action="store_true", help="Show verbose Odoo logs")
  subparsers = parser.add_subparsers(dest="command", required=True, help="Available shell tools")

  # search_read
  search_read_parser = subparsers.add_parser("search_read", help="Search and read model records")
  search_read_parser.add_argument("-m", "--model", required=True, help="Odoo model name")
  search_read_parser.add_argument("-d", "--domain", default="[]", help="Domain filter JSON/eval")
  search_read_parser.add_argument("-f", "--fields", help="List of fields (JSON array or comma-separated)")
  search_read_parser.add_argument("-o", "--offset", type=int, default=0, help="Query offset")
  search_read_parser.add_argument("-l", "--limit", type=int, default=80, help="Query limit")
  search_read_parser.add_argument("--order", help="Order by field(s)")

  # create
  create_parser = subparsers.add_parser("create", help="Create new record(s)")
  create_parser.add_argument("-m", "--model", required=True, help="Odoo model name")
  create_parser.add_argument("-v", "--values", required=True, help="Values dictionary JSON")

  # write
  write_parser = subparsers.add_parser("write", help="Update existing record(s)")
  write_parser.add_argument("-m", "--model", required=True, help="Odoo model name")
  write_parser.add_argument("-i", "--ids", required=True, help="Record ID(s) JSON list/comma-sep")
  write_parser.add_argument("-v", "--values", required=True, help="Values dictionary JSON")

  # unlink
  unlink_parser = subparsers.add_parser("unlink", help="Delete record(s)")
  unlink_parser.add_argument("-m", "--model", required=True, help="Odoo model name")
  unlink_parser.add_argument("-i", "--ids", required=True, help="Record ID(s) JSON list/comma-sep")

  # call_kw
  call_kw_parser = subparsers.add_parser("call_kw", help="Call custom model or recordset method")
  call_kw_parser.add_argument("-m", "--model", required=True, help="Odoo model name")
  call_kw_parser.add_argument("--method", required=True, help="Method name to invoke")
  call_kw_parser.add_argument("--args", default="[]", help="Positional arguments JSON list")
  call_kw_parser.add_argument("--kwargs", default="{}", help="Keyword arguments JSON dict")
  call_kw_parser.add_argument("-i", "--ids", help="Record ID(s) for recordset method")

  # inspect
  inspect_parser = subparsers.add_parser("inspect", help="Inspect model fields and record count")
  inspect_parser.add_argument("-m", "--model", required=True, help="Odoo model name")

  # exec
  exec_parser = subparsers.add_parser("exec", help="Execute arbitrary Python code snippet")
  exec_group = exec_parser.add_mutually_exclusive_group(required=True)
  exec_group.add_argument("--code", help="Python code string")
  exec_group.add_argument("--file", help="Path to Python script file")

  args = parser.parse_args()
  try:
    env, cr, registry = init_odoo_env(config_path=args.config, db_name=args.db, update_modules=args.update, verbose=args.verbose)
  except Exception as e:
    print(format_json({
      "status": "error",
      "error_type": type(e).__name__,
      "message": f"Failed to initialize Odoo environment: {str(e)}",
      "traceback": traceback.format_exc(),
    }))
    sys.exit(1)

  tool_class = TOOLS_MAP.get(args.command)
  if not tool_class:
    print(format_json({
      "status": "error",
      "error_type": "ValueError",
      "message": f"Invalid command: {args.command}",
    }))
    sys.exit(1)

  tool_instance = tool_class(env)
  kwargs = vars(args)

  try:
    response = tool_instance.run(**kwargs)
    if args.command in MUTATION_TOOLS and not args.rollback:
      cr.commit()
    else:
      cr.rollback()
    print(format_json(response))
    sys.exit(0)
  except Exception as e:
    cr.rollback()
    print(format_json({
      "status": "error",
      "command": args.command,
      "error_type": type(e).__name__,
      "message": str(e),
      "traceback": traceback.format_exc(),
    }))
    sys.exit(1)
  finally:
    cr.close()


if __name__ == "__main__":
  main()
