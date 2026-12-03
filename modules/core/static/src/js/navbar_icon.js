/** @odoo-module **/

import { NavBar } from "@web/webclient/navbar/navbar";
import { session } from "@web/session";
import { user } from "@web/core/user";
import { patch } from "@web/core/utils/patch";

patch(NavBar.prototype, {
  get companyLogoUrl() {
    const companyLogoUrls = session.company_logo_urls || {};
    return companyLogoUrls[user.activeCompany.id] || false;
  },
});
