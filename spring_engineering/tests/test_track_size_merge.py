"""2" AND 3" TRACKS INTO ONE PRODUCT PER TYPE (owner, 2026-11-28).

What has to be true afterwards is what he said in two sentences: one product
with the sizes, colours and lengths as choices, "sin afectar nada mas" - and
"un track terminado se reserva unicamente para la orden q fue echa". So the
tests are about what must NOT change: the 3" products' ids, their stock and
the reservation an order already holds on them, every price to the cent, the
RAW each size is cut from, and the work orders already open.
"""

from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestTrackSizeMerge(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        env = cls.env
        cls.stock = env.ref("stock.stock_location_stock")
        cls.colour = env.ref("spring_engineering.attribute_finish_colour")
        cls.length = env.ref("spring_engineering.attribute_track_length")
        Value = env["product.attribute.value"]

        def value(attribute, name):
            found = Value.search([("attribute_id", "=", attribute.id),
                                  ("name", "=", name)], limit=1)
            return found or Value.create({"attribute_id": attribute.id,
                                          "name": name})

        cls.black = value(cls.colour, "Black")
        cls.white = value(cls.colour, "White")
        cls.l96 = value(cls.length, '96"')
        cls.l120 = value(cls.length, '120"')

        # Anything of the owner's own that would collide with the fixture.
        env["product.template"].search([("name", "in", (
            '2" Horizontal Track', '3" Horizontal Track', "Horizontal Track",
            '2" Vertical Track', '3" Vertical Track', "Vertical Track"))]).write(
            {"active": False, "name": "zz moved aside by test"})

        cls.two = cls._track('2" Horizontal Track', 'CH-HT-2"', 100.0, 20.0)
        cls.three = cls._track('3" Horizontal Track', 'CH-HT-3"', 140.0, 27.0)

        cls.raw2 = cls._raw('2" Horizontal Track RAW - 9\'6" Black')
        cls.raw3 = cls._raw('3" Horizontal Track RAW - 9\'6" Black')

    @classmethod
    def _track(cls, name, code, price, long_extra):
        env = cls.env
        tmpl = env["product.template"].create({
            "name": name, "default_code": code, "type": "consu",
            "is_storable": True, "list_price": price, "sale_ok": True,
            "is_published": True,
            "attribute_line_ids": [
                (0, 0, {"attribute_id": cls.colour.id,
                        "value_ids": [(6, 0, (cls.black | cls.white).ids)]}),
                (0, 0, {"attribute_id": cls.length.id,
                        "value_ids": [(6, 0, (cls.l96 | cls.l120).ids)]}),
            ],
        })
        long_value = tmpl.attribute_line_ids.product_template_value_ids.filtered(
            lambda v: v.product_attribute_value_id == cls.l120)
        long_value.price_extra = long_extra
        for variant in tmpl.product_variant_ids:
            variant.standard_price = price / 2
        return tmpl

    @classmethod
    def _raw(cls, name):
        return cls.env["product.product"].create({
            "name": name, "type": "consu", "is_storable": True})

    def _variant(self, tmpl, colour, length):
        return tmpl.with_context(active_test=False).product_variant_ids.filtered(
            lambda p: colour in p.product_template_attribute_value_ids
            .product_attribute_value_id
            and length in p.product_template_attribute_value_ids
            .product_attribute_value_id)

    def _sized(self, size, colour, length):
        """A variant of the merged product, found by its choices."""
        found = self._variant(self.two, colour, length).filtered(
            lambda p: p._aa_chosen_track_size() == size)
        self.assertEqual(len(found), 1)
        return found

    def _put(self, variant, quantity):
        self.env["stock.quant"].with_context(inventory_mode=True).create({
            "product_id": variant.id, "location_id": self.stock.id,
            "inventory_quantity": quantity,
        }).action_apply_inventory()

    def _merge(self, dry_run=False):
        reports = self.env["product.template"]._aa_merge_track_sizes(
            dry_run=dry_run)
        return {r["survivor"]: r for r in reports}["Horizontal Track (2\" + 3\")"]

    # ------------------------------------------------------------------

    def test_a_rehearsal_changes_nothing(self):
        three_black = self._variant(self.three, self.black, self.l96)
        report = self._merge(dry_run=True)

        self.assertEqual(report["state"], "rehearsed", report["problems"])
        self.assertTrue(self.three.active)
        self.assertEqual(three_black.product_tmpl_id, self.three)
        self.assertEqual(self.two.name, '2" Horizontal Track')

    def test_one_product_same_ids_same_prices(self):
        before = {}
        for tmpl in (self.two, self.three):
            for variant in tmpl.product_variant_ids:
                before[variant.id] = variant.lst_price

        report = self._merge()

        self.assertEqual(report["state"], "merged", report["problems"])
        survivor = self.two
        self.assertEqual(survivor.name, "Horizontal Track")
        self.assertFalse(self.three.active)
        self.assertEqual(len(survivor.product_variant_ids), 8)
        self.assertEqual(set(survivor.product_variant_ids.ids), set(before))

        for variant in survivor.product_variant_ids:
            self.assertAlmostEqual(variant.lst_price, before[variant.id], 2,
                                   variant.display_name)

        # +40 on the short lengths, +47 on the long: the size says 40, the
        # long 3" carries the other 7 itself.
        long3 = self._sized("3", self.black, self.l120)
        self.assertAlmostEqual(long3.aa_price_adjust, 7.0, 2)
        self.assertFalse(self._sized("3", self.black, self.l96).aa_price_adjust)
        self.assertFalse(self._sized("2", self.black, self.l120).aa_price_adjust)

    def test_the_size_is_read_off_the_variant(self):
        self._merge()
        for size in ("2", "3"):
            variant = self._sized(size, self.white, self.l120)
            facts = variant._aa_track_facts()
            self.assertEqual(facts["size"], size, variant.display_name)
            self.assertEqual(facts["kind"], "horizontal")
            self.assertEqual(facts["length"], 120.0)
            self.assertEqual(facts["colour"], "White")
            self.assertEqual(
                self.env["sale.order"]._track_prep_track_size(variant), size)

    def test_a_reserved_finished_track_stays_with_its_order(self):
        three_black = self._variant(self.three, self.black, self.l96)
        self._put(three_black, 5.0)
        customer = self.env["res.partner"].create({"name": "Dealer"})
        picking_type = self.env.ref("stock.picking_type_out")
        picking = self.env["stock.picking"].create({
            "partner_id": customer.id,
            "picking_type_id": picking_type.id,
            "location_id": self.stock.id,
            "location_dest_id": self.env.ref("stock.stock_location_customers").id,
            "move_ids": [(0, 0, {
                "product_id": three_black.id, "product_uom_qty": 2.0,
                "location_id": self.stock.id,
                "location_dest_id": self.env.ref(
                    "stock.stock_location_customers").id,
            })],
        })
        picking.action_confirm()
        picking.action_assign()
        line = picking.move_ids.move_line_ids
        self.assertEqual(line.quantity, 2.0)

        report = self._merge()

        self.assertEqual(report["state"], "merged", report["problems"])
        self.assertEqual(three_black.product_tmpl_id, self.two)
        self.assertEqual(three_black.qty_available, 5.0)
        self.assertEqual(picking.move_ids.product_id, three_black)
        self.assertEqual(picking.move_ids.move_line_ids, line)
        self.assertEqual(line.quantity, 2.0)
        self.assertEqual(picking.state, "assigned")

    def test_each_size_is_still_cut_from_its_own_raw(self):
        if "mrp.bom" not in self.env:
            self.skipTest("mrp is not installed")
        Bom = self.env["mrp.bom"]
        boms = {}
        for tmpl, raw in ((self.two, self.raw2), (self.three, self.raw3)):
            black = tmpl.attribute_line_ids.product_template_value_ids.filtered(
                lambda v: v.product_attribute_value_id == self.black)
            boms[tmpl] = Bom.create({
                "product_tmpl_id": tmpl.id, "type": "normal",
                "bom_line_ids": [(0, 0, {
                    "product_id": raw.id, "product_qty": 1,
                    "bom_product_template_attribute_value_ids": [(6, 0, black.ids)],
                })],
            })

        three_black = self._variant(self.three, self.black, self.l96)
        production = self.env["mrp.production"].create({
            "product_id": three_black.id, "bom_id": boms[self.three].id,
            "product_qty": 1})
        production.action_confirm()
        raw_move = production.move_raw_ids

        report = self._merge()
        self.assertEqual(report["state"], "merged", report["problems"])

        survivor_bom = boms[self.two]
        self.assertFalse(boms[self.three].active)
        self.assertEqual(production.bom_id, survivor_bom)
        self.assertEqual(production.move_raw_ids, raw_move)
        self.assertEqual(raw_move.product_id, self.raw3)
        self.assertEqual(raw_move.bom_line_id.bom_id, survivor_bom)

        two_black = self._sized("2", self.black, self.l96)
        for variant, raw in ((two_black, self.raw2), (three_black, self.raw3)):
            _boms, lines = survivor_bom.explode(variant, 1)
            self.assertEqual([l[0].product_id for l in lines], [raw],
                             variant.display_name)

    def test_twice_is_once(self):
        self._merge()
        again = self._merge()
        self.assertEqual(again["state"], "already merged")
        self.assertEqual(again["variants"], 8)

    def test_the_old_one_per_length_families_are_not_offered_again(self):
        self._merge()
        families = self.env["product.template"]._aa_track_families()
        self.assertFalse([f for f in families if "Horizontal" in f["survivor"]])

    def test_refused_when_the_two_disagree_on_tax(self):
        tax = self.env["account.tax"].create({"name": "odd tax", "amount": 3})
        self.three.taxes_id = tax
        report = self._merge()
        self.assertEqual(report["state"], "skipped")
        self.assertTrue(self.three.active)


@tagged("post_install", "-at_install")
class TestRawTrackSizeMerge(TransactionCase):
    """RAW 2" and 3" into one product per type (owner, 2026-11-28)."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        env = cls.env
        cls.stock = env.ref("stock.stock_location_stock")
        env["product.template"].search([("name", "ilike", "Track RAW")]).write(
            {"active": False})
        cls.angle = env["product.product"].create({
            "name": "2x2 Angle ATL (11'6\")", "type": "consu"})
        cls.pieces = {}
        # The base (2" Black CHI) is made LAST on purpose: a one-piece
        # product moved before its choices are written collides with it.
        for name, cost in (
                ('3" Horizontal Track RAW - 9\'6" Black', 30.0),
                ('2" Horizontal Track RAW - 11\'6" Galvanized', 22.0),
                ('2" Horizontal Track RAW - 11\'6" Galvanized ATL', 21.0),
                ('3" Horizontal Track RAW - 11\'6" White', 33.0),
                ('2" Horizontal Track RAW - 9\'6" Black', 20.0)):
            tmpl = env["product.template"].create({
                "name": name, "type": "consu", "is_storable": True,
                "list_price": 1.0, "sale_ok": False})
            tmpl.product_variant_id.standard_price = cost
            cls.pieces[name] = tmpl
        atl = cls.pieces['2" Horizontal Track RAW - 11\'6" Galvanized ATL']
        if "aa_prep_part_id" in atl._fields:
            atl.write({"aa_prep_part_id": cls.angle.id, "aa_prep_part_qty": 1,
                       "aa_prep_note": "bolt the 2x2 angle on",
                       "aa_hw_line": "atl"})

    def _merge(self, dry_run=False):
        reports = self.env["product.template"]._aa_merge_track_sizes(
            dry_run=dry_run)
        return {r["survivor"]: r for r in reports}[
            'Horizontal Track RAW (2" + 3")']

    def test_rehearsal_changes_nothing(self):
        report = self._merge(dry_run=True)
        self.assertEqual(report["state"], "rehearsed", report["problems"])
        self.assertTrue(all(t.active for t in self.pieces.values()))

    def test_one_product_ids_and_facts_kept(self):
        variants = {n: t.product_variant_id for n, t in self.pieces.items()}
        facts = {n: v._aa_raw_track_facts() for n, v in variants.items()}
        costs = {n: v.standard_price for n, v in variants.items()}
        black3 = variants['3" Horizontal Track RAW - 9\'6" Black']
        self.env["stock.quant"].with_context(inventory_mode=True).create({
            "product_id": black3.id, "location_id": self.stock.id,
            "inventory_quantity": 7}).action_apply_inventory()

        report = self._merge()
        self.assertEqual(report["state"], "merged", report["problems"])

        survivor = self.env["product.template"].search(
            [("name", "=", "Horizontal Track RAW")])
        self.assertEqual(len(survivor), 1)
        # Five pieces, five variants: no hole was built.
        self.assertEqual(
            set(survivor.with_context(active_test=False).product_variant_ids.ids),
            {v.id for v in variants.values()})
        for name, variant in variants.items():
            self.assertEqual(variant.product_tmpl_id, survivor)
            self.assertEqual(variant._aa_raw_track_facts(), facts[name], name)
            self.assertAlmostEqual(variant.standard_price, costs[name])
            self.assertAlmostEqual(variant.lst_price, 1.0)
        self.assertEqual(black3.qty_available, 7)
        self.assertEqual(len(self.env["product.template"].search(
            [("name", "ilike", "Track RAW")])), 1)

        atl = variants['2" Horizontal Track RAW - 11\'6" Galvanized ATL']
        if "aa_variant_prep_part_id" in atl._fields:
            self.assertEqual(atl._aa_prep_part()[0], self.angle)
            self.assertEqual(atl._aa_line(), "atl")
            chi = variants['2" Horizontal Track RAW - 11\'6" Galvanized']
            self.assertEqual(atl._aa_line_twin(), chi)
            self.assertFalse(chi._aa_prep_part()[0])

    def test_twice_is_once(self):
        self._merge()
        self.assertEqual(self._merge()["state"], "already merged")
        self.assertFalse([f for f in self.env["product.template"]
                          ._aa_raw_track_families() if "Horizontal" in f["survivor"]])
