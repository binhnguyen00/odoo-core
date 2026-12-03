from odoo import models, api


class ResUsers(models.Model):
  _inherit = 'res.users'

  @api.model
  def get_admin_user_ids(self):
    admin_group = self.env.ref('base.group_system', raise_if_not_found=False)
    if admin_group:
      return admin_group.user_ids.ids
    return []

  def set_user_role(self, role):
    admin_group = self.env.ref('base.group_system', raise_if_not_found=False)
    if not admin_group:
      return False
    current_uid = self.env.uid
    for user in self:
      if user.id == current_uid:
        raise ValueError("Không thể thay đổi vai trò của chính mình")
      if role == 'admin' and user not in admin_group.user_ids:
        admin_group.sudo().write({'user_ids': [(4, user.id)]})
      elif role == 'user' and user in admin_group.user_ids:
        admin_group.sudo().write({'user_ids': [(3, user.id)]})
    return True
