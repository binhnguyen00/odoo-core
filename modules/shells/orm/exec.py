import io
import sys

from odoo.orm.types import BaseModel
from .base import BaseTool


class ExecTool(BaseTool):
  """Tool to execute arbitrary Python code snippet in Odoo environment."""

  def run(self, code=None, file=None, **kwargs):
    if not code and not file:
      raise ValueError('Either --code or --file must be provided')

    if file:
      with open(file, 'r', encoding='utf-8') as f:
        code = f.read()

    if not code:
      raise ValueError('No Python code provided to execute')

    import odoo

    local_vars = {
      'env': self.env,
      'cr': self.env.cr,
      'self': self.env.user,
      'odoo': odoo,
      'result': None,
    }

    old_stdout = sys.stdout
    old_stderr = sys.stderr
    captured_stdout = io.StringIO()
    captured_stderr = io.StringIO()

    try:
      sys.stdout = captured_stdout
      sys.stderr = captured_stderr
      exec(code, local_vars, local_vars)
    finally:
      sys.stdout = old_stdout
      sys.stderr = old_stderr

    stdout_str = captured_stdout.getvalue()
    stderr_str = captured_stderr.getvalue()
    result = local_vars.get('result')

    res_dict = {
        'status': 'success',
        'stdout': stdout_str,
    }
    if stderr_str:
      res_dict['stderr'] = stderr_str
    if result is not None:
      res_dict['result'] = result

    return res_dict
