"""ADMIN: CHANGE A DOOR'S TRACKS BEFORE THEY GO TO JORGE (owner, 2026-11-30).

*"aveces nosotros cambiamos de tracks 2" y 3" quiero q admin pueda cambiar los
tracks de cualquier tipo de configuracion de tracks q tenemos antes de mandarle
la orden a jorge"*

Per door (one hardware kit line): pick another track type - 3" 15R, 2" 15R,
2" 12R, 3" LHR, 2" LHR - and the order is put right in one go:

* THE KIT LINE carries the new `aa_track_type` and its note says so. The box
  sticker, the FTSC, the lift cable cut and the Work Order Sheet all read the
  kit line, so they follow by themselves.
* THE DOOR'S TRACK LINES are replaced. The old ones go to 0 and their Track
  Prep jobs are cancelled; the new ones are picked exactly as the Quick Order
  picks them (`Catalog.door_items`: the shortest prepared track long enough),
  and a track longer than any prepared one is priced PER INCH off the longest
  (the add-tracks rule). Odoo's own route raises the new Track Prep jobs.
* AN UNPAID INVOICE is redone; a paid one is named in the chatter.

LHR has no prepared track: the old lines come off and nothing is added, the
same as a Quick Order for an LHR door ("Tracks: LHR tracks are prepared by
AA"). Lift type, high lift and the springs are NOT touched here - a radius
change moves the spring turns, so the dialog says to check the springs.

REFUSED once a Track Prep job of that door is started or done, or a track was
delivered: then Jorge has already cut it.

A track line knows its door from its own name ("Tracks for Door 2"), which is
how every Quick Order and add-tracks line is written. With one kit on the
order every track line is that door's.
"""
import re

from markupsafe import Markup

from odoo import _, models
from odoo.exceptions import UserError

from .door_options import TRACK_QTY_PER_DOOR, Catalog, track_lengths
from .models import AA_TRACK_TYPES

TRACK_DOOR_RE = re.compile(r'Tracks for Door (\d+)\b')
TRACK_LABELS = dict(AA_TRACK_TYPES)


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    # ── who may, and what each door has ─────────────────────────────────────

    def _aa_track_edit_allowed(self):
        self.ensure_one()
        return bool(self.env.user.has_group('base.group_system') and self.state == 'sale')

    def _aa_tracks_by_door(self):
        """[(kit line, door number, track lines)], or None when a track line
        cannot be put on a door (several kits and an unnamed track line)."""
        self.ensure_one()
        kits = self._aa_kit_lines()   # the same order _aa_door_rows reads them in
        tracks = self._aa_track_lines()
        if len(kits) == 1:
            return [(kits, 1, tracks)]
        by_door = {}
        for line in tracks:
            hit = TRACK_DOOR_RE.search(line.name or '')
            if not hit:
                return None
            by_door.setdefault(int(hit.group(1)), self.env['sale.order.line'])
            by_door[int(hit.group(1))] |= line
        return [(kit, n, by_door.get(n, self.env['sale.order.line']))
                for n, kit in enumerate(kits, start=1)]

    def _aa_door_track_jobs(self, tracks):
        """The Track Prep jobs of THESE track lines only. _aa_part_jobs finds a
        prepared track's job by order and product, so a second door with the same
        track would come along too; the job's own destination move says which
        sale line it was raised for, and a job raised for another line is left."""
        jobs = self._aa_part_jobs(tracks)
        return jobs.filtered(lambda p: not p.move_dest_ids.sale_line_id
                             or p.move_dest_ids.sale_line_id & tracks)

    def _aa_track_edit_refusal(self, tracks):
        if not tracks:
            return ''
        jobs = self._aa_door_track_jobs(tracks)
        started = jobs.filtered(lambda p: p.state == 'done' or p.workorder_ids.filtered(
            lambda w: w.state in ('progress', 'done')))
        if started:
            return _("Jorge already started or finished these tracks (%s).", ", ".join(started.mapped('name')))
        if any(l.qty_delivered for l in tracks):
            return _("These tracks were already delivered.")
        return ''

    def _aa_track_edit_board(self):
        """For the Shop Floor row: each door's tracks an admin may change, or None."""
        self.ensure_one()
        if not self._aa_track_edit_allowed() or not self._aa_kit_lines():
            return None
        doors = self._aa_tracks_by_door()
        if doors is None:
            return [{'kit_line_id': False, 'door': _("Tracks"), 'locked': _(
                "A track line does not say which door it is for - change it from the sale order.")}]
        rows = {r_idx: row for r_idx, row in enumerate(self._aa_door_rows(), start=1)}
        out = []
        for kit, number, tracks in doors:
            row = rows.get(number, {})
            tag = row.get('tag') or ''
            out.append({
                'kit_line_id': kit.id,
                'door': _("Door %s", number) + (f" ({tag})" if tag else ''),
                'size': _door_size(row),
                'qty': kit.product_uom_qty,
                'track_type': kit.aa_track_type or '',
                'track_label': TRACK_LABELS.get(kit.aa_track_type, _("not set")),
                'lift': _("High Lift %s\"", _num(row.get('high_lift'))) if row.get('lift_type') == 'highlift'
                else _("Standard"),
                'tracks': [f"{l.product_id.display_name} x{l.product_uom_qty:g}" for l in tracks],
                'locked': self._aa_track_edit_refusal(tracks),
                'types': [{'value': v, 'label': l} for v, l in AA_TRACK_TYPES],
            })
        return out or None

    # ── the new tracks ───────────────────────────────────────────────────────

    def _aa_track_plan(self, kit, number, track_type):
        """(lines to create [dict], notes [str]) for this door with `track_type`."""
        self.ensure_one()
        rows = self._aa_door_rows()
        row = rows[number - 1] if number - 1 < len(rows) else {}
        height = float(row.get('height_in') or 0)
        if not height:
            raise UserError(_("The door's height is not on the order, so the tracks cannot be picked."))
        lift = row.get('lift_type') or 'standard'
        high = float(row.get('high_lift') or 0)
        colour = _door_colour(kit, self._aa_tracks_of(kit, number))
        door = {'height': height, 'width': float(row.get('width_in') or 0), 'lift': lift,
                'high_lift': high, 'track_type': track_type, 'color': colour,
                'tracks': True, 'cables': False, 'trims': ''}
        catalog = Catalog(self.env)
        items, notes = catalog.door_items(door)
        qty = kit.product_uom_qty or 1
        tag = (row.get('tag') or '').strip()
        door_name = f"Door {number}" + (f" ({tag})" if tag else '')
        pricelist = self.pricelist_id
        plan = []
        for product, per_door, label in items:
            if label != 'Tracks':
                continue
            n = per_door * qty
            unit = pricelist._get_product_price(product, n) if pricelist else product.lst_price
            plan.append({'product': product, 'qty': n, 'unit': unit,
                         'name': f"{product.display_name}\nTracks for {door_name}"})
        # LONGER THAN ANY PREPARED TRACK: priced per inch off the longest (add_parts.py).
        if 'LHR' not in track_type:
            size = track_type[:1]
            vert, horiz = track_lengths(height, lift, high)
            for kind, items_, need in (('horizontal', catalog.horizontal, horiz),
                                       ('vertical', catalog.vertical, vert)):
                if catalog._shortest(items_, size, colour, need):
                    continue
                fits = sorted((length, p.id, p) for s, length, c, p in items_ if s == size and c == colour)
                if not fits:
                    continue
                length, _pid, longest = fits[-1]
                unit = pricelist._get_product_price(longest, qty) if pricelist else longest.lst_price
                if unit <= 0 or not length:
                    continue
                custom = self.env.ref('aa_dealer_orders.product_custom_track').product_variant_id
                plan.append({
                    'product': custom, 'qty': qty, 'unit': round(unit / length * need, 2),
                    'name': (f'{size}" {kind}, {need:g}" long ({colour}) - custom length, AA prepares it '
                             f'(priced per inch from the {length}" track)\nTracks for {door_name}'),
                })
                notes = [n for n in notes if f'no prepared {size}" {kind}' not in n]
        return plan, [n for n in notes if n.startswith('Tracks')]

    def _aa_tracks_of(self, kit, number):
        for k, n, tracks in self._aa_tracks_by_door() or []:
            if k == kit:
                return tracks
        return self.env['sale.order.line']

    def _aa_track_edit_target(self, kit_line_id):
        self.ensure_one()
        if not self._aa_track_edit_allowed():
            raise UserError(_("Only an administrator can change the tracks of a confirmed order."))
        doors = self._aa_tracks_by_door()
        if doors is None:
            raise UserError(_("A track line does not say which door it is for - change it from the sale order."))
        for kit, number, tracks in doors:
            if kit.id == int(kit_line_id):
                return kit, number, tracks
        raise UserError(_("That door is not on this order."))

    def aa_preview_tracks(self, kit_line_id, track_type):
        """What changing this door to `track_type` would put on the order, changing nothing."""
        self.ensure_one()
        if track_type not in TRACK_LABELS:
            raise UserError(_("Choose a track type."))
        kit, number, tracks = self._aa_track_edit_target(kit_line_id)
        plan, notes = self._aa_track_plan(kit, number, track_type)
        return {
            'old_total': round(sum(tracks.mapped('price_subtotal')), 2),
            'new_total': round(sum(p['unit'] * p['qty'] for p in plan), 2),
            'lines': [{'name': p['name'].split('\n')[0], 'qty': p['qty'],
                       'subtotal': round(p['unit'] * p['qty'], 2)} for p in plan],
            'notes': notes,
            'radius_changed': _radius(kit.aa_track_type) != _radius(track_type),
            'has_springs': bool(self._aa_spring_lines()),
            'rollers': _roller_mismatch(kit, track_type),
        }

    def aa_change_tracks(self, kit_line_id, track_type):
        """Put this door on `track_type`: kit line, track lines, jobs and invoice."""
        self.ensure_one()
        if track_type not in TRACK_LABELS:
            raise UserError(_("Choose a track type."))
        kit, number, tracks = self._aa_track_edit_target(kit_line_id)
        refusal = self._aa_track_edit_refusal(tracks)
        if refusal:
            raise UserError(refusal)
        order = self.sudo()
        kit = kit.sudo()
        tracks = tracks.sudo()
        # A website order hangs the flag angles and brackets off its tracks.
        if 'track_prep_parent_id' in self.env['sale.order.line']._fields:
            tracks |= order.order_line.filtered(lambda l: l.track_prep_parent_id & tracks)
        old_type = kit.aa_track_type
        plan, notes = order._aa_track_plan(kit, number, track_type)
        before = ", ".join(f"{l.product_id.display_name} x{l.product_uom_qty:g} ({l.price_subtotal:.2f})"
                           for l in tracks) or _("no tracks")
        old_total = sum(tracks.mapped('price_subtotal'))

        # THE OLD TRACKS: their Track Prep jobs cancelled, the lines to 0.
        jobs = order._aa_door_track_jobs(tracks)
        for job in jobs:
            job.action_cancel()
        tracks.write({'product_uom_qty': 0})
        invoice_note = order._aa_uninvoice(tracks) if tracks else ''

        # THE KIT LINE: the type, and the note the papers print.
        kit.write({'aa_track_type': track_type, 'name': _kit_note(kit.name, track_type, notes)})

        # THE NEW TRACKS. Odoo's route raises the prepared tracks' jobs; a
        # custom-length one gets its Track Prep task from the station call.
        SOL = self.env['sale.order.line'].sudo()
        new = SOL
        for p in plan:
            line = SOL.create({'order_id': order.id, 'product_id': p['product'].id,
                               'product_uom_qty': p['qty'], 'name': p['name']})
            if p['product'].product_tmpl_id == self.env.ref('aa_dealer_orders.product_custom_track'):
                line.price_unit = p['unit']
            new |= line
        if hasattr(order, '_aa_create_station_productions'):
            order._aa_create_station_productions()
        if new:
            invoice_note = " ".join(filter(None, [invoice_note, order._aa_reinvoice(new)]))
        if jobs and hasattr(jobs, '_aa_tell_the_shop_floor'):
            jobs._aa_tell_the_shop_floor()

        new_total = sum(new.mapped('price_subtotal'))
        after = ", ".join(f"{l.product_id.display_name} x{l.product_uom_qty:g} ({l.price_subtotal:.2f})"
                          for l in new) or _("no tracks")
        body = Markup("<p>%s</p><p><b>%s</b> %s</p><p><b>%s</b> %s</p><p>%s</p>") % (
            _("Door %(n)s tracks changed by %(user)s: %(old)s -> %(new)s (%(o).2f -> %(t).2f).",
              n=number, user=self.env.user.name, old=TRACK_LABELS.get(old_type, _("not set")),
              new=TRACK_LABELS[track_type], o=old_total, t=new_total),
            _("Before:"), before, _("Now:"), after,
            " ".join(filter(None, [" ".join(notes), invoice_note])),
        )
        order.message_post(body=body)
        return {'old_total': round(old_total, 2), 'new_total': round(new_total, 2),
                'notes': notes, 'invoice': invoice_note}


def _door_colour(kit, tracks):
    """The finish the door's tracks come in: what its tracks are now, else
    the kit's Finish Color. Mill Finish and Galvanized are the same thing
    (owner), and the prepared tracks come White, Black or Galvanized."""
    for line in tracks:
        facts = line.product_id._aa_track_facts()
        if facts and facts.get('colour'):
            return facts['colour']
    finish = kit.product_id.product_template_attribute_value_ids.filtered(
        lambda v: v.attribute_id.name == 'Finish Color')[:1].name or ''
    if 'Black' in finish:
        return 'Black'
    if 'Galvani' in finish or 'Mill' in finish:
        return 'Galvanized'
    return 'White'


def _roller_mismatch(kit, track_type):
    """The kit's Track Rollers value when it is not the new track's size
    (a 3" Track Rollers kit on 2" track), else ''. Not changed here: the
    rollers are inside the kit's box, so the dialog only says so."""
    rollers = kit.product_id.product_template_attribute_value_ids.filtered(
        lambda v: 'roller' in (v.attribute_id.name or '').lower())[:1].name or ''
    size = (track_type or '')[:1]
    if rollers and size and not rollers.startswith(f'{size}"'):
        return rollers
    return ''


def _num(value):
    value = float(value or 0)
    return f"{value:g}"


def _door_size(row):
    w, h = float(row.get('width_in') or 0), float(row.get('height_in') or 0)
    return f'{_num(w)}" x {_num(h)}"' if w and h else ''


def _radius(track_type):
    track_type = track_type or ''
    return 'LHR' if 'LHR' in track_type else ('12' if track_type.endswith('12R') else '15')


def _kit_note(name, track_type, notes):
    """The kit line's name with its Track: segment changed and its old
    "Tracks: ..." notes replaced by the new ones."""
    lines = (name or '').split('\n')
    head, rest = lines[0], lines[1:]
    label = f"Track: {TRACK_LABELS[track_type]}"
    out, found = [], False
    for text in rest:
        segments = []
        for seg in text.split(' | '):
            if seg.startswith('Track: '):
                segments.append(label)
                found = True
            elif seg.startswith('Tracks: '):
                continue
            else:
                segments.append(seg)
        if segments:
            out.append(' | '.join(segments))
    if not found:
        out.insert(0, label)
    if notes:
        out[-1] = ' | '.join([out[-1]] + notes)
    return '\n'.join([head] + out)
