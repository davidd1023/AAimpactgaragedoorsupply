"""ADMIN: PUT THE CABLES ON A BOX THAT ASKED FOR THEM AND GOT NO LINE (owner, 2026-12-01).

Before 2026-12-01 the Quick Order wrote "Cable Drums: ... AA cuts it" and no
line for a door with no prepared pair of its height, a high-lift door and an
LHR door, so those cables were never billed nor taken off the reel (S00200,
S00190 on Prod). `aa_add_missing_cables` adds, per kit that asked for Cables
and has no cable line, the pair `Catalog.door_items` now picks - linked to its
kit so the AA calculator cuts it from that door - and puts it on the unpaid
invoice like any part added later. Re-running it adds nothing.
"""
import re

from markupsafe import Markup

from odoo import _, models
from odoo.exceptions import UserError

from .door_options import Catalog

CABLE_NOTE = re.compile(r'\s*\|\s*Cable Drums:[^|\n]*')


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def aa_add_missing_cables(self):
        if not self.env.user.has_group('base.group_system'):
            raise UserError(_("Only an administrator can add cables to a placed order."))
        said = []
        for order in self.sudo():
            if order.state != 'sale':
                continue
            catalog = Catalog(self.env)
            cables = order.order_line.filtered(
                lambda l: l.product_uom_qty and 'Lift Cable' in (l.product_id.name or ''))
            rows = order._aa_door_rows()
            new = self.env['sale.order.line']
            for number, kit in enumerate(order._aa_kit_lines(), start=1):
                if 'Cables' not in (kit.name or '') or not number <= len(rows):
                    continue
                if cables.filtered(lambda c: c.linked_line_id == kit
                                   or f"Cables for Door {number}" in (c.name or '')):
                    continue
                row = rows[number - 1]
                door = {'height': float(row.get('height_in') or 0), 'width': float(row.get('width_in') or 0),
                        'lift': row.get('lift_type') or 'standard', 'high_lift': float(row.get('high_lift') or 0),
                        'track_type': row.get('track_type') or '', 'drum': row.get('drum') or '',
                        'color': 'White', 'tracks': False, 'cables': True, 'trims': ''}
                items, notes = catalog.door_items(door)
                pairs = [p for p, _q, label in items if label == 'Cables']
                if not pairs:
                    continue
                if not kit.aa_door_height_in and door['height']:
                    kit.aa_door_height_in = door['height']
                tag = (row.get('tag') or '').strip()
                name = f"Door {number}" + (f" ({tag})" if tag else '')
                new |= self.env['sale.order.line'].create({
                    'order_id': order.id, 'product_id': pairs[0].id,
                    'product_uom_qty': kit.product_uom_qty, 'linked_line_id': kit.id,
                    'name': f"{pairs[0].display_name}\nCables for {name}",
                })
                kit.name = CABLE_NOTE.sub('', kit.name) + ''.join(f" | {n}" for n in notes if n.startswith('Cable'))
            if not new:
                continue
            invoice = order._aa_reinvoice(new)
            body = Markup("<p>%s</p><ul>%s</ul><p>%s</p>") % (
                _("Lift cables the order asked for and never carried, added by %s:", self.env.user.name),
                Markup().join(Markup("<li>%s x%s - %.2f</li>") % (l.name.replace('\n', ' - '), l.product_uom_qty,
                                                                  l.price_subtotal) for l in new),
                invoice or '')
            order.message_post(body=body)
            said.append(f"{order.name}: {len(new)} line(s), {sum(new.mapped('price_subtotal')):.2f}. {invoice or ''}")
        return said
