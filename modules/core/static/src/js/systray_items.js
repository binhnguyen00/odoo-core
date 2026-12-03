/** @odoo-module **/

import { registry } from "@web/core/registry";

const systrayRegistry = registry.category("systray");

for (const itemKey of ["mail.messaging_menu"]) {
  if (systrayRegistry.contains(itemKey)) {
    systrayRegistry.remove(itemKey);
  }
}
