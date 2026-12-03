/** @odoo-module **/

import { titleService } from "@web/core/browser/title_service";
import { patch } from "@web/core/utils/patch";

const BRANDING_NAME = "PA04 Domain GIS";

patch(titleService, {
  start() {
    const service = super.start(...arguments);
    let totalCounter = 0;

    function refreshDocumentTitle() {
      const parts = service.getParts();
      delete parts.branding;
      delete parts.zopenerp;

      const activeParts = Object.values(parts).filter(Boolean);
      const titleText = activeParts.length > 0
        ? `${activeParts.join(" - ")} - ${BRANDING_NAME}`
        : BRANDING_NAME;

      document.title = totalCounter > 0 ? `(${totalCounter}) ${titleText}` : titleText;
    }

    const originalSetParts = service.setParts.bind(service);
    service.setParts = (parts) => {
      originalSetParts(parts);
      refreshDocumentTitle();
    };

    const originalSetCounters = service.setCounters.bind(service);
    service.setCounters = (counters) => {
      totalCounter = Object.values(counters || {}).reduce((accumulator, count) => accumulator + count, 0);
      originalSetCounters(counters);
      refreshDocumentTitle();
    };

    refreshDocumentTitle();
    return service;
  },
});
