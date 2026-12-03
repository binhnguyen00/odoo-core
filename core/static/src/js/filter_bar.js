import { Component, onWillStart, useState } from "@odoo/owl";
import { CheckboxItem } from "@web/core/dropdown/checkbox_item";
import { Domain } from "@web/core/domain";
import { fuzzyTest } from "@web/core/utils/search";
import { useService } from "@web/core/utils/hooks";
import { SearchBar } from "@web/search/search_bar/search_bar";
import { SearchBarMenu } from "@web/search/search_bar_menu/search_bar_menu";
import { getTextSearchItem } from "@core/js/search_bar_patch";

const PICKER_FIELD_TYPES = ["many2one", "many2many", "selection"];
const PICKER_OPTION_LIMIT = 8;

function removeAutocompleteValue(searchModel, searchItemId, value) {
  searchModel.query = searchModel.query.filter(
    (queryElement) =>
      queryElement.searchItemId !== searchItemId || queryElement.autocompleteValue?.value !== value
  );
  searchModel._notify();
}

export class FilterBarFieldPicker extends Component {
  static template = "core.FilterBarFieldPicker";
  static components = { CheckboxItem };
  static props = { item: Object };

  setup() {
    this.orm = useService("orm");
    this.state = useState({ query: "", options: [] });
    onWillStart(() => this.loadOptions());
  }

  get field() {
    return this.env.searchModel.searchViewFields[this.props.item.fieldName];
  }

  get selectedValues() {
    return this.props.item.autocompleteValues || [];
  }

  isSelected(value) {
    return this.selectedValues.some((selected) => selected.value === value);
  }

  async loadOptions() {
    const item = this.props.item;
    const query = this.state.query.trim();

    if (this.field.type === "selection") {
      this.state.options = this.field.selection.filter(([, label]) =>
        fuzzyTest(query.toLowerCase(), label.toLowerCase())
      );
      return;
    }

    let domain = [];
    if (item.domain) {
      const evalContext = { ...this.env.searchModel.domainEvalContext, ...this.field.context };
      domain = new Domain(item.domain).toList(evalContext);
    }
    this.state.options = await this.orm.call(this.field.relation, "name_search", [], {
      name: query,
      domain: domain,
      limit: PICKER_OPTION_LIMIT,
      context: { ...this.env.searchModel.globalContext, ...this.field.context },
    });
  }

  onQueryInput(event) {
    this.state.query = event.target.value;
    this.loadOptions();
  }

  toggleOption(value, label) {
    const searchModel = this.env.searchModel;
    const item = this.props.item;

    if (this.isSelected(value)) {
      removeAutocompleteValue(searchModel, item.id, value);
      return;
    }
    const operator = item.operator || "=";
    searchModel.addAutoCompletionValues(item.id, { label, operator, value });
  }
}

export class FilterBar extends SearchBarMenu {
  static template = "core.FilterBar";
  static components = { ...SearchBarMenu.components, FilterBarFieldPicker };
  static props = {};

  get activeFilterCount() {
    // The search text shows in the input, not in this count
    const textSearchItem = getTextSearchItem(this.env.searchModel);
    const facets = this.env.searchModel.facets;
    return facets.filter((facet) => ["filter", "field"].includes(facet.type) && facet.groupId !== textSearchItem?.groupId).length;
  }

  get quickFilterItems() {
    return this.filterItems.filter((item) => item.type === "filter");
  }

  get dateFilterItems() {
    return this.filterItems.filter((item) => item.type === "dateFilter");
  }

  get pickerItems() {
    return this.env.searchModel.getSearchItems(
      (item) => item.type === "field" && PICKER_FIELD_TYPES.includes(item.fieldType)
    );
  }

  get activeGroupByCount() {
    return this.groupByItems.filter((item) => item.isActive).length;
  }

  get hasFacets() {
    return this.env.searchModel.facets.length > 0;
  }

  pickerLabel(item) {
    const selectedCount = (item.autocompleteValues || []).length;
    if (selectedCount) {
      return `${item.description} (${selectedCount})`;
    }
    return item.description;
  }

  clearAll() {
    this.env.searchModel.clearQuery();
  }
}

SearchBar.components = { ...SearchBar.components, FilterBar };
