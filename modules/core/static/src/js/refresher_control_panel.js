/* Cloned from OCA web_refresher (19.0.1.0.1).
 * Copyright 2022 Tecnativa - Alexandre D. Díaz
 * Copyright 2022 Tecnativa - Carlos Roca
 * Copyright 2023 Taras Shabaranskyi
 * License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl). */

import { ControlPanel } from "@web/search/control_panel/control_panel";
import { patch } from "@web/core/utils/patch";
import { Refresher } from "./refresher";

patch(ControlPanel, {
  components: { ...ControlPanel.components, Refresher },
});

patch(ControlPanel.prototype, {
  get refresherProps() {
    const { config, searchModel } = this.env;
    const forbiddenSubType = ["base_settings"];
    if (forbiddenSubType.includes(config.viewSubType)) {
      return null;
    }
    return {
      searchModel: searchModel,
      pagerProps: this.pagerProps,
    };
  },
});
