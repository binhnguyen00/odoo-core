from odoo import models


class IrHttp(models.AbstractModel):
  _inherit = "ir.http"

  def session_info(self):
    session_info = super().session_info()
    company_logo_urls: dict = {}

    for company in self.env.user.company_ids:
      company_logo_urls[company.id] = self._get_company_logo_url(company)

    session_info["company_logo_urls"] = company_logo_urls
    return session_info

  def _get_company_logo_url(self, company):
    """Trả về URL logo của công ty cho thanh điều hướng, hoặc False nếu công ty chưa có logo riêng"""
    if company.uses_default_logo:
      return False

    version_stamp = int(company.partner_id.write_date.timestamp())
    return f"/web/image/res.company/{company.id}/logo_web?unique={version_stamp}"
