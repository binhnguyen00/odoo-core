import { useBus } from "@web/core/utils/hooks";
import { patch } from "@web/core/utils/patch";
import { SearchBar } from "@web/search/search_bar/search_bar";

const TEXT_FIELD_TYPES = ["char", "text", "html"];

/** The field searched by the text typed in the search bar */
export function getTextSearchItem(searchModel) {
  const textItems = searchModel.getSearchItems(
    (item) => item.type === "field" && TEXT_FIELD_TYPES.includes(item.fieldType)
  );
  return textItems[0];
}

// Facets are not shown: the search text stays in the input, filters and groupings are checked in their menus.
patch(SearchBar.prototype, {
  setup() {
    super.setup();
    this.state.query = this.textSearchValue;
    useBus(this.env.searchModel, "update", () => {
      this.state.query = this.textSearchValue;
    });
  },

  get textSearchItem() {
    return getTextSearchItem(this.env.searchModel);
  },

  get textSearchValue() {
    const searchItem = this.textSearchItem;
    if (!searchItem) {
      return "";
    }
    const queryElements = this.env.searchModel.query.filter((queryElement) => queryElement.searchItemId === searchItem.id);
    return queryElements.map((queryElement) => queryElement.autocompleteValue.value).join(" ");
  },

  onSearchClick() {},

  onSearchInput(event) {
    this.state.query = event.target.value;
  },

  onCompositionEnd() {},

  onSearchKeydown(event) {
    if (event.key !== "Enter" || event.isComposing) {
      return;
    }
    const query = this.state.query.trim();
    const searchItem = this.textSearchItem;

    if (!searchItem) {
      return;
    }
    event.preventDefault();

    // A new search replaces the previous one; an empty one clears it
    const searchModel = this.env.searchModel;
    if (!query) {
      searchModel.deactivateGroup(searchItem.groupId);
      return;
    }
    searchModel.query = searchModel.query.filter((queryElement) => queryElement.searchItemId !== searchItem.id);
    searchModel.addAutoCompletionValues(searchItem.id, {
      label: query,
      operator: "ilike",
      value: query,
    });
  },
});
