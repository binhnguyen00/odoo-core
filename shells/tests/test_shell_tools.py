import tempfile
from unittest.mock import MagicMock

from odoo.tests import tagged
from odoo.tests.common import TransactionCase

from ..orm.call_kw import CallKwTool
from ..orm.exec import ExecTool
from ..orm.inspect import InspectTool
from ..orm.search_read import SearchReadTool


@tagged('post_install', '-at_install')
class TestShellTools(TransactionCase):

  def setUp(self):
    super().setUp()
    if not hasattr(self, 'env') or self.env is None:
      self.mock_environment = MagicMock()
      self.env = self.mock_environment
    else:
      self.mock_environment = None

  def test_search_read_success(self):
    if self.mock_environment:
      mock_model = MagicMock()
      mock_model.search_read.return_value = [{'id': 1, 'name': 'Administrator'}]
      self.mock_environment.__getitem__.return_value = mock_model

    tool = SearchReadTool(self.env)
    result = tool.run(
      model='res.users',
      domain='[["id", "=", 1]]',
      fields='["id", "name"]',
      limit=5,
    )

    self.assertEqual(result['status'], 'success')
    self.assertEqual(result['model'], 'res.users')
    self.assertIsInstance(result['data'], list)
    self.assertGreaterEqual(result['count'], 0)

  def test_search_read_missing_model(self):
    tool = SearchReadTool(self.env)
    with self.assertRaises(ValueError):
      tool.run(model='')

  def test_call_kw_success(self):
    if self.mock_environment:
      mock_model = MagicMock()
      mock_model.search_count.return_value = 10
      self.mock_environment.__getitem__.return_value = mock_model

    tool = CallKwTool(self.env)
    result = tool.run(
      model='res.users',
      method='search_count',
      args='[[]]',
    )

    self.assertEqual(result['status'], 'success')
    self.assertEqual(result['model'], 'res.users')
    self.assertEqual(result['method'], 'search_count')

  def test_call_kw_missing_model_or_method(self):
    tool = CallKwTool(self.env)
    with self.assertRaises(ValueError):
      tool.run(model='', method='search_count')

    with self.assertRaises(ValueError):
      tool.run(model='res.users', method='')

  def test_inspect_success(self):
    if self.mock_environment:
      mock_field = MagicMock()
      mock_field.type = 'char'
      mock_field.string = 'Name'
      mock_field.required = True
      mock_field.readonly = False

      mock_model = MagicMock()
      mock_model._fields = {'name': mock_field}
      mock_model._description = 'User Model'
      mock_model.search_count.return_value = 5
      self.mock_environment.__getitem__.return_value = mock_model

    tool = InspectTool(self.env)
    result = tool.run(model='res.users')

    self.assertEqual(result['status'], 'success')
    self.assertEqual(result['model'], 'res.users')
    self.assertIn('fields', result)
    self.assertIn('total_count', result)

  def test_inspect_missing_model(self):
    tool = InspectTool(self.env)
    with self.assertRaises(ValueError):
      tool.run(model='')

  def test_exec_code_success(self):
    tool = ExecTool(self.env)
    code_snippet = "result = 42\nprint('Output message')"
    result = tool.run(code=code_snippet)

    self.assertEqual(result['status'], 'success')
    self.assertEqual(result['stdout'], 'Output message\n')
    self.assertEqual(result['result'], 42)

  def test_exec_file_success(self):
    tool = ExecTool(self.env)
    with tempfile.NamedTemporaryFile('w+', suffix='.py', delete=False) as temp_file:
      temp_file.write("result = 'file_executed'\nprint('File output')")
      temp_file_path = temp_file.name

    result = tool.run(file=temp_file_path)

    self.assertEqual(result['status'], 'success')
    self.assertEqual(result['stdout'], 'File output\n')
    self.assertEqual(result['result'], 'file_executed')

  def test_exec_missing_code_and_file(self):
    tool = ExecTool(self.env)
    with self.assertRaises(ValueError):
      tool.run(code=None, file=None)
