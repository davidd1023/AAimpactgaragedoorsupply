"""ADMIN: CHANGE A DOOR'S TRACKS BEFORE THEY GO TO JORGE (owner, 2026-11-30).

See track_edit.py. The new tracks come from the live catalogue, so the tests
assert what they ARE (size, colour, long enough) rather than which product.
"""
from unittest.mock import patch

from odoo import Command
from odoo.exceptions import UserError
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.aa_dealer_orders.door_options import track_lengths
from odoo.addons.aa_dealer_orders.track_edit import _kit_note


@tagged("post_install", "-at_install")
class TrackEditCase(TransactionCase):

    def setUp(self):
        super().setUp()
        self.dealer = self.env["res.partner"].create({
            "name": "Track Edit Dealer", "is_company": True, "aa_order_on_account": True})
        self.kit = self.env["product.template"].create({
            "name": "AA-1600 Track Edit Kit", "type": "consu", "list_price": 500.0,
            "invoice_policy": "order", "aa_dealer_quick_order": True})
        self.old_track = self.env["product.product"].create({
            "name": "Track Edit Old Track", "type": "consu", "list_price": 80.0, "invoice_policy": "order"})

    def _order(self, kits=1):
        lines = []
        for n in range(1, kits + 1):
            lines.append(Command.create({
                "product_id": self.kit.product_variant_id.id,
                "aa_track_type": "3-15R", "aa_lift_type": "standard", "aa_drum": "D400-144",
                "name": f'AA-1600 Kit\nTrack: 3" 15R | Lift: Standard | Drum: D400-144 | '
                        f'Door: Smith {n} | W 192" x H 96" | 300 lb'}))
            lines.append(Command.create({
                "product_id": self.old_track.id, "name": f"Old track\nTracks for Door {n}"}))
        order = self.env["sale.order"].create({"partner_id": self.dealer.id, "order_line": lines})
        order.action_confirm()
        return order

    def _with_tracks(self, order):
        """_aa_track_lines reads track facts; the fixture is a plain product."""
        lines = order.order_line.filtered(lambda l: l.product_id == self.old_track)
        return lines

    def test_kit_note_changes_the_track_and_drops_old_track_notes(self):
        name = ('Kit\nTrack: 3" 15R | Lift: Standard | Drum: D400-144 | W 192" x H 96" | '
                'Tracks: no prepared 3" horizontal for 144" - AA prepares it')
        new = _kit_note(name, "2-12R", ["Tracks: LHR tracks are prepared by AA"])
        self.assertIn('Track: 2" 12R', new)
        self.assertNotIn('Track: 3" 15R', new)
        self.assertNotIn("no prepared 3\"", new)
        self.assertIn("LHR tracks are prepared by AA", new)
        self.assertTrue(new.startswith("Kit\n"))

    def test_board_is_admin_only(self):
        order = self._order()
        clerk = self.env["res.users"].create({
            "name": "Track Edit Clerk", "login": "track_edit_clerk",
            "group_ids": [Command.set([self.env.ref("sales_team.group_sale_salesman").id])]})
        self.assertIsNone(order.with_user(clerk)._aa_track_edit_board())
        rows = order._aa_track_edit_board()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["track_type"], "3-15R")
        self.assertFalse(rows[0]["locked"])
        self.assertEqual(len(rows[0]["types"]), 5)

    def test_plan_picks_tracks_of_the_new_size_long_enough(self):
        order = self._order()
        kit = order._aa_kit_lines()
        plan, _notes = order._aa_track_plan(kit, 1, "2-15R")
        vert, horiz = track_lengths(96, "standard", 0)
        prepared = [p for p in plan if p["product"]._aa_track_facts()]
        if not plan:
            self.skipTest("no 2\" tracks in this catalogue")
        for p in prepared:
            facts = p["product"]._aa_track_facts()
            self.assertEqual(facts["size"], "2")
            self.assertEqual(facts["colour"], "White")
            need = horiz if facts["kind"] == "horizontal" else vert
            self.assertGreaterEqual(facts["length"], need)
            self.assertIn("Tracks for Door 1", p["name"])

    def test_lhr_adds_nothing_and_says_so(self):
        order = self._order()
        plan, notes = order._aa_track_plan(order._aa_kit_lines(), 1, "3-LHR")
        self.assertFalse(plan)
        self.assertTrue(any("LHR" in n for n in notes))

    def test_change_rewrites_the_kit_and_zeroes_the_old_tracks(self):
        order = self._order()
        kit = order._aa_kit_lines()
        old = self._with_tracks(order)
        # Make the fixture count as this door's tracks.
        tracks_fn = lambda self: self.order_line.filtered(  # noqa: E731
            lambda l: l.product_id.name == "Track Edit Old Track" and l.product_uom_qty > 0)
        with patch.object(type(order), "_aa_track_lines", tracks_fn):
            result = order.aa_change_tracks(kit.id, "3-LHR")
        self.assertEqual(kit.aa_track_type, "3-LHR")
        self.assertIn('Track: 3" LHR', kit.name)
        self.assertEqual(old.product_uom_qty, 0)
        self.assertEqual(result["new_total"], 0)
        self.assertIn("tracks changed", order.message_ids[0].body)

    def test_two_doors_need_their_door_number(self):
        order = self._order(kits=2)
        tracks_fn = lambda self: self.order_line.filtered(  # noqa: E731
            lambda l: l.product_id.name == "Track Edit Old Track" and l.product_uom_qty > 0)
        with patch.object(type(order), "_aa_track_lines", tracks_fn):
            doors = order._aa_tracks_by_door()
            self.assertEqual([n for _k, n, _t in doors], [1, 2])
            self.assertTrue(all(len(t) == 1 for _k, _n, t in doors))
            kit2 = doors[1][0]
            order.aa_change_tracks(kit2.id, "2-LHR")
            first, second = order._aa_kit_lines()
            self.assertEqual(first.aa_track_type, "3-15R", "door 1 is left alone")
            self.assertEqual(second.aa_track_type, "2-LHR")

    def test_bad_type_refused(self):
        order = self._order()
        with self.assertRaises(UserError):
            order.aa_change_tracks(order._aa_kit_lines().id, "4-99R")


@tagged("post_install", "-at_install")
class CablePairCase(TransactionCase):
    """Every box that asks for cables gets a cable line (owner, 2026-12-01)."""

    def setUp(self):
        super().setUp()
        from odoo.addons.aa_dealer_orders.door_options import Catalog
        self.catalog = Catalog(self.env)
        if not self.catalog.cables:
            self.skipTest("no prepared cable pairs in this catalogue")

    def _cables(self, **door):
        base = {"width": 120, "height": 99, "lift": "standard", "high_lift": 0, "track_type": "3-15R",
                "drum": "D400-96", "color": "White", "tracks": False, "cables": True, "trims": ""}
        base.update(door)
        items, notes = self.catalog.door_items(base)
        return [p for p, _q, label in items if label == "Cables"], notes

    def test_a_nine_foot_door_still_gets_a_pair_of_its_size(self):
        pairs, _notes = self._cables()
        self.assertEqual(len(pairs), 1)
        self.assertIn('1/8"', pairs[0].display_name)

    def test_high_lift_and_lhr_get_a_pair(self):
        for door in ({"lift": "highlift", "high_lift": 17, "drum": "D525-54"},
                     {"track_type": "3-LHR"}):
            pairs, _notes = self._cables(**door)
            self.assertEqual(len(pairs), 1, door)
