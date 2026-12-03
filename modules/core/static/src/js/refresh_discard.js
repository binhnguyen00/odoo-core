import { useSubEnv } from "@odoo/owl";
import { ConfirmationDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
import { patch } from "@web/core/utils/patch";
import { FormController } from "@web/views/form/form_controller";
import { Refresher } from "@web_refresher/js/refresher.esm";

// On forms the refresh button replaces "discard": Odoo's own reload would save pending changes.
patch(FormController.prototype, {
  setup() {
    super.setup();
    useSubEnv({ discardBeforeRefresh: () => this.discardBeforeRefresh() });
  },

  async discardBeforeRefresh() {
    // The settings page has no auto-save and keeps its own discard button.
    if (this.env.config.viewSubType === "base_settings") {
      return true;
    }

    const isDirty = await this.model.root.isDirty();
    if (!isDirty) {
      return true;
    }

    return new Promise((resolve) => {
      this.dialogService.add(
        ConfirmationDialog,
        {
          title: "Tải lại",
          body: "Các thay đổi chưa lưu sẽ bị hủy. Bạn có muốn tải lại?",
          confirmLabel: "Tải lại",
          cancelLabel: "Ở lại",
          confirm: async () => {
            await this.model.root.discard();
            resolve(true);
          },
          cancel: () => {},
        },
        // Also covers closing the dialog with Escape; resolving twice has no effect.
        { onClose: () => resolve(false) }
      );
    });
  },
});

patch(Refresher.prototype, {
  async onClickRefresh() {
    if (this.env.discardBeforeRefresh) {
      const canRefresh = await this.env.discardBeforeRefresh();
      if (!canRefresh) {
        return;
      }
    }
    return super.onClickRefresh();
  },
});
