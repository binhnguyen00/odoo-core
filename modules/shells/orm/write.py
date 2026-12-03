import ast
import json

from odoo.orm.types import BaseModel
from .base import BaseTool


class WriteTool(BaseTool):
  """Tool to update existing records in an Odoo model."""

  def run(self, model, ids, values, **kwargs):
    if not model:
      raise ValueError('Model name is required')
    if not ids:
      raise ValueError('Record IDs are required')
    if not values:
      raise ValueError('Values dictionary is required')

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

    if isinstance(values, str):
      try:
        values = json.loads(values)
      except Exception:
        values = ast.literal_eval(values)

    model_class: BaseModel = self.env[model]
    records = model_class.browse(ids)
    records.write(values)
    return {
        'status': 'success',
        'model': model,
        'updated_ids': records.ids,
    }
