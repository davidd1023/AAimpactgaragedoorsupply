import { _t } from "@web/core/l10n/translation";
import { Component, onWillStart, useState } from "@odoo/owl";
import { Dialog } from "@web/core/dialog/dialog";
import { useService } from "@web/core/utils/hooks";

// CHANGE A DOOR'S TRACKS BEFORE THEY GO TO JORGE (owner, 2026-11-30):
// 3" 15R, 2" 15R, 2" 12R, 3" LHR or 2" LHR. The server picks the new tracks
// the way the Quick Order does and prices them (aa_dealer_orders/track_edit.py);
// this only shows what it would do and asks it to.
export class AaTrackEditDialog extends Component {
    static template = "aa_shop_floor.TrackEditDialog";
    static components = { Dialog };
    static props = ["item", "order", "orderId", "onSaved", "close"];

    setup() {
        this.orm = useService("orm");
        this.ui = useState({ type: this.props.item.track_type || "", preview: null, busy: false, error: "" });
        onWillStart(() => this.preview());
    }

    get item() {
        return this.props.item;
    }

    get unchanged() {
        return this.ui.type === (this.item.track_type || "");
    }

    async choose(type) {
        this.ui.type = type;
        await this.preview();
    }

    async preview() {
        if (!this.ui.type) {
            this.ui.preview = null;
            return;
        }
        try {
            this.ui.preview = await this.orm.call("sale.order", "aa_preview_tracks",
                [[this.props.orderId], this.item.kit_line_id, this.ui.type]);
            this.ui.error = "";
        } catch (error) {
            this.ui.preview = null;
            this.ui.error = error.data?.message || error.message || String(error);
        }
    }

    async save() {
        if (!this.ui.type || this.unchanged || this.ui.busy) {
            return;
        }
        this.ui.busy = true;
        try {
            const saved = await this.orm.call("sale.order", "aa_change_tracks",
                [[this.props.orderId], this.item.kit_line_id, this.ui.type]);
            this.props.close();
            await this.props.onSaved(saved);
        } catch (error) {
            this.ui.error = error.data?.message || error.message || String(error);
        } finally {
            this.ui.busy = false;
        }
    }

    money(value) {
        return (value || 0).toFixed(2);
    }
}
