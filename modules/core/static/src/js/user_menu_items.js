/** @odoo-module **/

import { registry } from "@web/core/registry";

const userMenuRegistry = registry.category("user_menuitems");

for (const itemKey of ["support", "odoo_account", "documentation", "install_pwa"]) {
  if (userMenuRegistry.contains(itemKey)) {
    userMenuRegistry.remove(itemKey);
  }
}
