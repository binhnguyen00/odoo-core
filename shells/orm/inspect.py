from odoo.orm.types import BaseModel
from .base import BaseTool


class InspectTool(BaseTool):
  """Tool to inspect model metadata, fields, and record count."""

  def run(self, model, **kwargs):
    if not model:
      raise ValueError('Model name is required')

    model_class: BaseModel = self.env[model]
    fields_info = {}

    for field_name, field in model_class._fields.items():
      info = {
        'type': field.type,
        'string': field.string,
        'required': field.required,
        'readonly': field.readonly,
      }
      comodel = getattr(field, 'comodel_name', None)
      if comodel:
        info['relation'] = comodel

      selection = getattr(field, 'selection', None)
      if selection:
        if isinstance(selection, list):
          info['selection'] = selection
        elif callable(selection):
          try:
            info['selection'] = selection(model_class)
          except Exception:
            info['selection'] = '<dynamic>'
      fields_info[field_name] = info

    total_count = model_class.search_count([])

    return {
      'status': 'success',
      'model': model,
      'description': getattr(model_class, '_description', ''),
      'total_count': total_count,
      'fields_count': len(fields_info),
      'fields': fields_info,
    }
