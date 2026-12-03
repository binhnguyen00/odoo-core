import ast
import json

from odoo.orm.types import BaseModel
from .base import BaseTool


class CreateTool(BaseTool):
  """Tool to create records in an Odoo model."""

  def run(self, model, values, **kwargs):
    if not model:
      raise ValueError('Model name is required')
    if not values:
      raise ValueError('Values dictionary is required')

    if isinstance(values, str):
      try:
        values = json.loads(values)
      except Exception:
        values = ast.literal_eval(values)

    model_class: BaseModel = self.env[model]
    records = model_class.create(values)
    return {
      'status': 'success',
      'model': model,
      'ids': records.ids,
      'count': len(records),
    }
