import { Notification } from "@web/core/notifications/notification";
import { patch } from "@web/core/utils/patch";

const LEAVE_DURATION = 300;

patch(Notification.prototype, {
  close() {
    if (this.isLeaving) {
      return;
    }
    this.isLeaving = true;
    this.startedTimestamp = false;

    const element = this.autocloseProgress.el?.closest(".o_notification");
    if (element) {
      element.classList.add("o_notification_leaving");
    }

    setTimeout(() => this.props.close(), LEAVE_DURATION);
  },
});
