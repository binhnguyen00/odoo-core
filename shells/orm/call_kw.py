import ast
import json

from odoo.orm.types import BaseModel
from .base import BaseTool


class CallKwTool(BaseTool):
  """Tool to call custom model or recordset methods."""

  def run(
      self, model, method, args=None, kwargs=None, ids=None, **extra_kwargs
  ):
    if not model:
      raise ValueError('Model name is required')
    if not method:
      raise ValueError('Method name is required')

    if isinstance(args, str):
      try:
        args = json.loads(args)
      except Exception:
        args = ast.literal_eval(args)
    elif args is None:
      args = []

    if isinstance(kwargs, str):
      try:
        kwargs = json.loads(kwargs)
      except Exception:
        kwargs = ast.literal_eval(kwargs)
    elif kwargs is None:
      kwargs = {}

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
    target = model_class.browse(ids) if ids else model_class
    func = getattr(target, method)
    result = func(*args, **kwargs)

    return {
        'status': 'success',
        'model': model,
        'method': method,
        'result': result,
    }
