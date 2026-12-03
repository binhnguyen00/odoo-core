import ast
import json

from odoo.orm.types import BaseModel
from .base import BaseTool


class UnlinkTool(BaseTool):
  """Tool to delete records from an Odoo model."""

  def run(self, model, ids, **kwargs):
    if not model:
      raise ValueError('Model name is required')
    if not ids:
      raise ValueError('Record IDs are required')

    if isinstance(ids, str):
      if ids.startswith('[') and ids.endswith(']'):
        try:
          ids = json.loads(ids)
        except Exception:
          ids = ast.literal_eval(ids)
      else:
        ids = [int(i.strip()) for i in ids.split(',') if i.strip()]
    elif isinstance(ids, int):
      ids = [ids]

    model_class: BaseModel = self.env[model]
    records = model_class.browse(ids)
    records.unlink()
    return {
        'status': 'success',
        'model': model,
        'deleted_ids': ids,
    }
