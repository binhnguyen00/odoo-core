import datetime
import json
import logging
import os
from odoo import SUPERUSER_ID, api
from odoo.modules.registry import Registry
from odoo.orm.types import Environment
from odoo.sql_db import BaseCursor
from odoo.tools import config


class OdooJSONEncoder(json.JSONEncoder):
  """Custom JSON Encoder for Odoo types."""

  def default(self, object):
    if isinstance(object, (datetime.datetime, datetime.date)):
      return object.isoformat()
    if isinstance(object, bytes):
      return object.decode("utf-8", errors="ignore")
    if hasattr(object, "_name") and hasattr(object, "ids"):
      return object.ids
    return super().default(object)


def init_odoo_env(
  config_path: str | None = None,
  db_name: str | None = None,
  update_modules: str | None = None,
  verbose: bool = False,
):
  """Initialize Odoo environment and return (env, cr, registry)."""
  config_path = config_path or os.environ.get("ODOO_CONF")
  if not config_path:
    raise ValueError("Odoo config path is required (pass config_path argument or set ODOO_CONF environment variable)")

  db_name = db_name or os.environ.get("ODOO_DB")
  if not db_name:
    raise ValueError("Odoo database name is required (pass db_name argument or set ODOO_DB environment variable)")

  args_list: list[str] = ["-c", str(config_path), "-d", str(db_name)]

  if not verbose:
    args_list.append("--log-level=error")
    logging.getLogger("odoo").setLevel(logging.ERROR)

  if update_modules:
    modules_list = [module.strip() for module in update_modules.split(",") if module.strip()]
    args_list.extend(["-u", update_modules])
    config.parse_config(args_list)
    registry = Registry.new(db_name, upgrade_modules=modules_list)
  else:
    config.parse_config(args_list)
    registry = Registry(db_name)

  cr: BaseCursor = registry.cursor()
  env: Environment = api.Environment(cr, SUPERUSER_ID, {})
  return env, cr, registry


def format_json(result: dict) -> str:
  """Return formatted JSON string."""
  return json.dumps(result, cls=OdooJSONEncoder, ensure_ascii=False, indent=2)


class BaseTool:
  """Base class for all shell tools."""

  def __init__(self, env: Environment):
    self.env = env

  def run(self, **kwargs):
    raise NotImplementedError("Tools must implement run()")
