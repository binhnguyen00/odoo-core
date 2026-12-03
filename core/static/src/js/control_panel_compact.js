import { useEffect } from "@odoo/owl";
import { patch } from "@web/core/utils/patch";
import { ControlPanel } from "@web/search/control_panel/control_panel";

// Applied in order while the control panel is still crowded: first the search menus, then the main buttons.
const COMPACT_CLASSES = ["o_cp_compact_filters", "o_cp_compact_buttons"];
const MIN_SEARCH_WIDTH = 200;
const AREA_SELECTOR = ".o_control_panel_main, .o_control_panel_breadcrumbs, .o_control_panel_actions, .o_cp_searchview, .o_control_panel_navigation";

function isCrowded(root) {
  const areas = root.querySelectorAll(AREA_SELECTOR);
  const hasOverflow = [...areas].some((area) => area.scrollWidth > area.clientWidth + 1);
  if (hasOverflow) {
    return true;
  }

  // The search input shrinks first, and the input group wraps the filter bar below it once it is gone.
  const searchInput = root.querySelector(".o_searchview");
  const filterBar = root.querySelector(".o_filter_bar");
  if (!searchInput) {
    return false;
  }
  const isFilterBarWrapped = Boolean(filterBar) && filterBar.offsetTop > searchInput.offsetTop + 2;
  return searchInput.offsetWidth < MIN_SEARCH_WIDTH || isFilterBarWrapped;
}

patch(ControlPanel.prototype, {
  setup() {
    super.setup();

    useEffect(
      (root, isSmall) => {
        // Small screens use Odoo's own adaptive layout
        if (!root || isSmall) {
          root?.classList.remove(...COMPACT_CLASSES);
          return;
        }

        const updateCompactLevel = () => {
          root.classList.remove(...COMPACT_CLASSES);
          for (const className of COMPACT_CLASSES) {
            if (!isCrowded(root)) {
              break;
            }
            root.classList.add(className);
          }
        };

        // Deferred to the next frame so the class changes do not re-enter the observer in the same frame
        let frame = null;
        const observer = new ResizeObserver(() => {
          cancelAnimationFrame(frame);
          frame = requestAnimationFrame(updateCompactLevel);
        });
        observer.observe(root);
        for (const area of root.querySelectorAll(".o_control_panel_main_buttons, .o_cp_searchview")) {
          observer.observe(area);
        }
        updateCompactLevel();

        return () => {
          cancelAnimationFrame(frame);
          observer.disconnect();
        };
      },
      () => [this.root.el, this.env.isSmall]
    );
  },
});
