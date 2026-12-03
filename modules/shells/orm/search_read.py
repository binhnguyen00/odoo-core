import ast
import json

from odoo.orm.types import BaseModel
from .base import BaseTool


class SearchReadTool(BaseTool):
  """Tool to search and read records from an Odoo model."""

  def run(
      self,
      model,
      domain=None,
      fields=None,
      offset=0,
      limit=80,
      order=None,
      **kwargs,
  ):
    if not model:
      raise ValueError('Model name is required')

    if isinstance(domain, str):
      domain = domain.strip()
      if domain:
        try:
          domain = json.loads(domain)
        except Exception:
          domain = ast.literal_eval(domain)
      else:
        domain = []
    elif domain is None:
      domain = []

    if isinstance(fields, str):
      if fields.startswith('[') and fields.endswith(']'):
        try:
          fields = json.loads(fields)
        except Exception:
          fields = ast.literal_eval(fields)
      else:
        fields = [f.strip() for f in fields.split(',') if f.strip()]

    model_class: BaseModel = self.env[model]
    records = model_class.search_read(
      domain=domain,
      fields=fields,
      offset=offset,
      limit=limit,
      order=order
    )
    return {
      'status': 'success',
      'model': model,
      'count': len(records),
      'data': records,
    }
