"""2" AND 3" TRACKS, ONE PRODUCT PER TYPE (owner, 2026-11-28).

    "quiero los tracks de 2" y 3" en un solo producto con las medidas y
     colores de variantes y sub variantes sin afectar nada mas"

So "2" Horizontal Track" and "3" Horizontal Track" become ONE "Horizontal
Track", and the two verticals one "Vertical Track", each choosing Track Size
(2" / 3") then Colour then Length - the vertical keeps its Track
Preparation. RAW stock is left exactly as it is (owner, same day).

THE VARIANTS ARE MOVED, NOT RE-MADE, AND THAT IS THE WHOLE DESIGN.
The catalogue merge engine (product_variant_merge.py) folds products by
creating new variants and carrying stock across by inventory adjustment,
unreserving and re-reserving open moves. That is the right tool for a
product with no variants, and the wrong one here, for the reason the owner
gave in the middle of asking: "un track terminado se reserva unicamente para
la orden q fue echa" - a finished track belongs to the order it was made for.
A track re-reserved by Odoo can land on a different order.

Every one of these tracks is already a product.product of its own, so it is
simply given to the other template: the 3" variants keep their ids. Their
stock, their reservations, the open work orders and sale lines that name
them, their cost, part numbers, barcodes and reordering rules all point at
the same records they pointed at yesterday, so nothing has to be moved,
repointed or re-reserved. What changes is which template they belong to and
which choice they carry:

  1. a Track Size line (2", 3") is put on the 2" template WITHOUT letting
     Odoo build variants (`create_product_product=False`);
  2. every 2" variant is given 2", in place - the same thing Odoo itself
     does when a one-value attribute is added;
  3. every ACTIVE 3" variant is moved onto the 2" template, its values
     swapped for the 2" template's own value records plus 3";
  4. the template-level prep BoM's lines are moved onto the surviving BoM,
     each line marked with its size so a 3" never draws a 2" RAW, and open
     work orders follow;
  5. vendor prices and anything else naming the 3" template go to the
     survivor;
  6. the survivor is renamed and the empty 3" template archived with the
     archived variants it still holds - old orders keep reading them.

PRICES DO NOT MOVE BY A CENT. A 3" costs a fixed amount more than a 2" -
except that its long lengths step up more than the 2" long lengths do
(horizontal: +41.57 at 96"/108", +48.92 at 120"/132"). An attribute extra is
added, so no pair of extras can say both. The size carries the common
difference and each variant that differs from it carries the rest in
`aa_price_adjust`, which is added to Odoo's own price_extra - so every screen
that prices a variant (the shop, the cart, a quotation, the dealer Quick
Order) gets the same figure it got before. Every price is checked against
the one it had before the family is committed.

ALL OR NOTHING PER TYPE, in a savepoint, and the rehearsal does the whole
thing and rolls it back, exactly like the catalogue merge screen it lives on.
"""

import logging

from odoo import api, fields, models
from odoo.tools import float_compare

_logger = logging.getLogger(__name__)

SIZE_ATTRIBUTE = "spring_engineering.attribute_track_size"
SIZE_VALUES = {
    "2": "spring_engineering.attribute_value_track_size_2",
    "3": "spring_engineering.attribute_value_track_size_3",
}

# (what the report calls it, the survivor's new name, the 2" name, the 3" name)
TRACK_SIZE_FAMILIES = (
    ("Horizontal Track", 'Horizontal Track',
     '2" Horizontal Track', '3" Horizontal Track'),
    ("Vertical Track", 'Vertical Track',
     '2" Vertical Track', '3" Vertical Track'),
)

# THE RAW STOCK TOO (owner, 2026-11-28, asked after the prepared tracks:
# "RAW 2"+3" juntos"): one "Horizontal Track RAW" and one "Vertical Track
# RAW", Track Size -> Stock Length -> Colour (-> Line CHI/ATL where an ATL
# piece exists). (kind, the survivor's new name)
RAW_SIZE_FAMILIES = (
    ("horizontal", "Horizontal Track RAW"),
    ("vertical", "Vertical Track RAW"),
)
RAW_LENGTH = "spring_engineering.attribute_raw_track_length"
RAW_COLOUR = "spring_engineering.attribute_finish_colour"
RAW_LINE = "spring_engineering.attribute_hardware_line"

# What has to agree between the two products before either is touched. A
# different tax, unit or product type would change what a customer is
# charged or how the stock is counted - the same refusals the catalogue
# merge makes.
MUST_AGREE = (
    "type", "is_storable", "uom_id", "categ_id", "taxes_id", "tracking",
    "sale_ok", "purchase_ok", "company_id",
)

# A BoM is the same bench only if these agree; otherwise moving a work order
# from one to the other would change where it is made or how much.
BOM_MUST_AGREE = ("type", "product_qty", "product_uom_id", "picking_type_id",
                  "company_id")


class _SizeRolledBack(Exception):
    pass


class ProductProduct(models.Model):
    _inherit = "product.product"

    # THE PART OF A PRICE NO ATTRIBUTE CAN SAY. See the module docstring:
    # nought on every product but the few 3" lengths whose step up differs
    # from the 2" one.
    aa_price_adjust = fields.Float(
        string="Variant Price Adjustment",
        digits="Product Price",
        copy=False,
        help="Added to this variant's price on top of its attribute extras. "
             "Set when 2\" and 3\" tracks were folded into one product, so "
             "that every variant kept exactly the price it had.",
    )

    @api.depends("product_template_attribute_value_ids.price_extra",
                 "aa_price_adjust")
    def _compute_product_price_extra(self):
        super()._compute_product_price_extra()
        for product in self:
            if product.aa_price_adjust:
                product.price_extra += product.aa_price_adjust


class ProductTemplate(models.Model):
    _inherit = "product.template"

    # ------------------------------------------------------------------
    # entry point
    # ------------------------------------------------------------------

    @api.model
    def _aa_merge_track_sizes(self, dry_run=True):
        """One report per track type, in the catalogue merge's own shape."""
        reports = [
            self._aa_merge_one_track_size(family, dry_run=dry_run)
            for family in TRACK_SIZE_FAMILIES
        ] + [
            self._aa_merge_one_raw_size(family, dry_run=dry_run)
            for family in RAW_SIZE_FAMILIES
        ]
        _logger.info(
            "AA track size merge (%s):\n%s",
            "rehearsal" if dry_run else "FOR REAL",
            self._aa_merge_report(reports),
        )
        return reports

    @api.model
    def _aa_track_size_survivor(self, name):
        """The merged product of that name, or an empty recordset."""
        attribute = self.env.ref(SIZE_ATTRIBUTE, raise_if_not_found=False)
        if not attribute:
            return self.browse()
        return self.with_context(active_test=False, lang="en_US").search([
            ("name", "=", name),
            ("attribute_line_ids.attribute_id", "=", attribute.id),
        ], limit=1)

    @api.model
    def _aa_raw_size_merged_kinds(self):
        """{"horizontal", "vertical"} - the RAW types already folded by size."""
        return {
            kind for kind, survivor in RAW_SIZE_FAMILIES
            if self._aa_track_size_survivor(survivor)
        }

    @api.model
    def _aa_track_size_merged_kinds(self):
        """{"horizontal", "vertical"} - the types already folded by size."""
        return {
            label.split()[0].lower()
            for label, survivor, _two, _three in TRACK_SIZE_FAMILIES
            if self._aa_track_size_survivor(survivor)
        }

    @api.model
    def _aa_merge_one_track_size(self, family, dry_run=True):
        label, survivor_name, two_name, three_name = family
        report = {
            "survivor": "%s (2\" + 3\")" % label,
            "state": "skipped",
            "products": 2,
            "variants": 0,
            "problems": [],
            "notes": [],
        }

        merged = self._aa_track_size_survivor(survivor_name)
        if merged:
            report["state"] = "already merged"
            report["variants"] = len(merged.with_context(
                active_test=True).product_variant_ids)
            return report

        base, other = self._aa_track_size_pair(two_name, three_name, report)
        if report["problems"]:
            return report

        if self.with_context(active_test=False).search_count(
                [("name", "=", survivor_name), ("id", "not in", (base | other).ids)]):
            report["problems"].append(
                "a product called %r already exists, so the merged one cannot"
                " take that name" % survivor_name)
            return report

        self._aa_track_size_check(base, other, report)
        if report["problems"]:
            return report

        try:
            with self.env.cr.savepoint():
                self._aa_track_size_do(base, other, survivor_name, report)
                if report["problems"]:
                    raise _SizeRolledBack()
                if dry_run:
                    raise _SizeRolledBack()
        except _SizeRolledBack:
            report["state"] = "skipped" if report["problems"] else "rehearsed"
        except Exception as exc:  # noqa: BLE001 - same contract as the merge
            report["state"] = "skipped"
            report["problems"].append("merge failed, rolled back: %s" % exc)
            _logger.exception("Track size merge failed for %s", label)
        else:
            report["state"] = "merged"

        return report

    # ------------------------------------------------------------------
    # finding and checking
    # ------------------------------------------------------------------

    @api.model
    def _aa_track_size_pair(self, two_name, three_name, report):
        Tmpl = self.with_context(lang="en_US")
        found = []
        for name in (two_name, three_name):
            tmpl = Tmpl.search([("name", "=", name)])
            if len(tmpl) != 1:
                report["problems"].append(
                    "%r: %d active products of that name, expected one"
                    % (name, len(tmpl)))
            found.append(tmpl[:1])
        return found[0], found[1]

    @api.model
    def _aa_track_size_check(self, base, other, report):
        """Everything that must be true before a row is written."""
        attribute = self.env.ref(SIZE_ATTRIBUTE, raise_if_not_found=False)
        if not attribute:
            report["problems"].append("the Track Size attribute is missing")
            return

        for tmpl in (base, other):
            if attribute in tmpl.attribute_line_ids.attribute_id:
                report["problems"].append(
                    "%r already has a Track Size" % tmpl.name)
        if report["problems"]:
            return

        for fname in MUST_AGREE:
            if fname in base._fields and base[fname] != other[fname]:
                report["problems"].append(
                    "the two products disagree on %s" % base._fields[fname].string)

        if set(base.attribute_line_ids.attribute_id.ids) != set(
                other.attribute_line_ids.attribute_id.ids):
            report["problems"].append(
                "the two products do not offer the same choices")
            return

        # Every value a live 3" uses must already be offered on the 2" -
        # otherwise moving it would add a choice the 2" does not have, and
        # Odoo would build 2" variants nobody stocks.
        offered = {
            (v.attribute_id.id, v.product_attribute_value_id.id)
            for v in base.with_context(active_test=False)
            .attribute_line_ids.product_template_value_ids
        }
        for variant in other.product_variant_ids:
            for ptav in variant.product_template_attribute_value_ids:
                key = (ptav.attribute_id.id, ptav.product_attribute_value_id.id)
                if key not in offered:
                    report["problems"].append(
                        "%s uses %s: %s, which %r does not offer"
                        % (variant.display_name, ptav.attribute_id.name,
                           ptav.name, base.name))

        if report["problems"]:
            return

        Bom = self.env.get("mrp.bom")
        if Bom is None:
            return
        base_boms = Bom.search([("product_tmpl_id", "=", base.id),
                                ("product_id", "=", False)])
        other_boms = Bom.search([("product_tmpl_id", "=", other.id),
                                 ("product_id", "=", False)])
        if len(base_boms) > 1 or len(other_boms) > 1:
            report["problems"].append(
                "more than one template bill of materials on one size")
        elif other_boms and not base_boms:
            report["problems"].append(
                "the 3\" has a bill of materials and the 2\" does not")
        elif other_boms:
            for fname in BOM_MUST_AGREE:
                if base_boms[fname] != other_boms[fname]:
                    report["problems"].append(
                        "the two bills of materials disagree on %s"
                        % Bom._fields[fname].string)
            if other_boms.byproduct_ids:
                report["problems"].append(
                    "the 3\" bill of materials has by-products")
            if set(other_boms.operation_ids.workcenter_id.ids) - set(
                    base_boms.operation_ids.workcenter_id.ids):
                report["problems"].append(
                    "the 3\" bill of materials is worked at a station the 2\""
                    " one is not")

    # ------------------------------------------------------------------
    # doing it
    # ------------------------------------------------------------------

    @api.model
    def _aa_track_size_do(self, base, other, survivor_name, report,
                          rebuild_check=True):
        Product = self.env["product.product"].with_context(active_test=False)
        rounding = self.env.company.currency_id.rounding

        moving = other.product_variant_ids  # the ACTIVE ones
        staying = base.with_context(active_test=False).product_variant_ids
        left_behind = other.with_context(
            active_test=False).product_variant_ids - moving

        # 1. WHAT EVERYTHING IS BEFORE A ROW IS WRITTEN, to check after.
        before = {
            product.id: {
                "price": product.lst_price,
                "qty": product.qty_available,
                "reserved": sum(product.stock_quant_ids.mapped(
                    "reserved_quantity")) if "stock_quant_ids" in product._fields
                else 0.0,
                "cost": product.standard_price,
            }
            for product in (staying | moving)
        }
        old_price_of = {p.id: before[p.id]["price"] for p in moving}

        # 2. THE TRACK SIZE LINE, WITHOUT VARIANTS. Its value records are
        # made; Odoo is told not to build or archive any product yet.
        attribute = self.env.ref(SIZE_ATTRIBUTE)
        two = self.env.ref(SIZE_VALUES["2"])
        three = self.env.ref(SIZE_VALUES["3"])
        first = min(base.attribute_line_ids.mapped("sequence") or [10])
        line = self.env["product.template.attribute.line"].with_context(
            create_product_product=False).create({
                "product_tmpl_id": base.id,
                "attribute_id": attribute.id,
                "value_ids": [(6, 0, (two | three).ids)],
                "sequence": first - 1,
            })
        ptav_of = {v.product_attribute_value_id: v
                   for v in line.product_template_value_ids}
        ptav2, ptav3 = ptav_of[two], ptav_of[three]

        # 3. EVERY 2" IS A 2", in place - archived ones too, the way Odoo
        # writes a one-value attribute onto existing variants.
        for product in staying:
            product.product_template_attribute_value_ids = [(4, ptav2.id)]

        # 4. THE 3" VARIANTS CHANGE TEMPLATE, KEEPING THEIR IDS. Each value
        # is swapped for the 2" template's own record of the same value -
        # the no_variant ones (Track Preparation) included, because open
        # moves and BoM lines carry those too.
        base_ptav = {
            (v.attribute_id.id, v.product_attribute_value_id.id): v
            for v in base.with_context(active_test=False)
            .attribute_line_ids.product_template_value_ids
        }
        base_ptav.update({
            (v.attribute_id.id, v.product_attribute_value_id.id): v
            for v in self.env["product.template.attribute.value"].with_context(
                active_test=False).search([("product_tmpl_id", "=", base.id)])
            if (v.attribute_id.id, v.product_attribute_value_id.id)
            not in base_ptav
        })

        def swap(ptavs):
            out = self.env["product.template.attribute.value"]
            for ptav in ptavs:
                if ptav.product_tmpl_id == base:
                    out |= ptav
                    continue
                key = (ptav.attribute_id.id, ptav.product_attribute_value_id.id)
                if key not in base_ptav:
                    raise ValueError(
                        "%s: %s has no counterpart on %s"
                        % (ptav.attribute_id.name, ptav.name, base.name))
                out |= base_ptav[key]
            return out

        for product in moving:
            product.write({
                "product_tmpl_id": base.id,
                "product_template_attribute_value_ids": [
                    (6, 0, (swap(product.product_template_attribute_value_ids)
                            | ptav3).ids)],
            })

        # 5. THE PRICE. The size carries what most 3" variants differ by;
        # the rest is each variant's own adjustment.
        self.env.flush_all()
        self.env.invalidate_all()
        base = base.browse(base.id)
        moving = Product.browse(moving.ids)
        without_size = {
            p.id: p.lst_price for p in moving}  # ptav3 still at 0 here
        gaps = {}
        for p in moving:
            gap = round(old_price_of[p.id] - without_size[p.id], 2)
            gaps[gap] = gaps.get(gap, 0) + 1
        size_extra = max(sorted(gaps), key=lambda g: gaps[g]) if gaps else 0.0
        ptav3.price_extra = size_extra
        ptav2.price_extra = 0.0
        self.env.flush_all()
        self.env.invalidate_all()
        moving = Product.browse(moving.ids)
        adjusted = 0
        for p in moving:
            rest = round(old_price_of[p.id] - p.lst_price, 2)
            if float_compare(rest, 0.0, precision_rounding=rounding):
                p.aa_price_adjust = rest
                adjusted += 1
        report["notes"].append(
            '3" priced at +%.2f over the 2"; %d variant(s) carry their own'
            " adjustment so no price moves" % (size_extra, adjusted))

        # 6. THE PREP BOM: one bill for both sizes, each line marked with its
        # size. The 3" lines MOVE (their records, so the open work orders'
        # moves still name their own BoM line) and the work orders follow.
        self._aa_track_size_boms(base, other, ptav2, ptav3, swap, report)

        # 7. OPEN MOVES AND WORK ORDERS CARRYING A NO-VARIANT VALUE (Track
        # Preparation) of the old template: the same value, the survivor's
        # record of it.
        for model in ("stock.move", "mrp.production"):
            Model = self.env.get(model)
            if Model is None or "never_product_template_attribute_value_ids" \
                    not in Model._fields:
                continue
            records = Model.with_context(active_test=False).search([
                ("never_product_template_attribute_value_ids.product_tmpl_id",
                 "=", other.id)])
            for record in records:
                record.with_context(skip_compute_move_raw_ids=True).write({
                    "never_product_template_attribute_value_ids": [(6, 0, swap(
                        record.never_product_template_attribute_value_ids).ids)],
                })
            if records:
                report["notes"].append(
                    "%d %s kept their Prepared/Unprepared choice"
                    % (len(records), Model._description or model))

        # 8. VENDOR PRICES name the variant and the template; the template
        # follows the variant.
        sellers = self.env["product.supplierinfo"].with_context(
            active_test=False).search([("product_tmpl_id", "=", other.id)])
        for seller in sellers:
            if seller.product_id and seller.product_id in moving:
                seller.product_tmpl_id = base
            elif not seller.product_id:
                # A price for "any 3"": it is a price for every 3" now.
                for product in moving:
                    seller.copy({"product_tmpl_id": base.id,
                                 "product_id": product.id})
                seller.unlink()
        if sellers:
            report["notes"].append("%d vendor price(s) moved" % len(sellers))

        # Things the shop recounts by itself: the nightly add-on count.
        Suggestion = self.env.get("aa.addon.suggestion")
        if Suggestion is not None:
            stale = Suggestion.search(["|", ("addon_tmpl_id", "=", other.id),
                                       ("product_tmpl_id", "=", other.id)])
            stale.unlink()

        # Routes, tags and shop categories the 3" had and the 2" did not.
        for fname in ("route_ids", "product_tag_ids", "public_categ_ids"):
            if fname in base._fields:
                extra = other[fname] - base[fname]
                if extra:
                    base[fname] = [(4, rec.id) for rec in extra]

        # The 3" page's picture becomes the 3" variants' own picture.
        if "image_1920" in other._fields and other.image_1920:
            for product in moving:
                if not product.image_variant_1920:
                    product.image_variant_1920 = other.image_1920

        # 9. NAMES AND THE OLD PAGE. The 3" template keeps only variants that
        # were already archived, and is archived and unpublished with them.
        base.name = survivor_name
        values = {"active": False}
        if "is_published" in other._fields:
            values["is_published"] = False
        other.write(values)
        if left_behind:
            report["notes"].append(
                "%d archived 3\" product(s) stay archived on the old 3\" page"
                % len(left_behind))

        # 10. ODOO'S OWN VARIANT CHECK, which must find nothing to do now:
        # every combination it expects exists and every product it holds
        # is one of them. NOT for RAW (`rebuild_check=False`): a RAW family
        # is not square - no 2" 10'6", no Black ATL - and those holes are
        # deliberate, exactly as the one-piece RAW fold leaves them.
        count = len(base.with_context(active_test=False).product_variant_ids)
        if rebuild_check:
            base._create_variant_ids()
        self.env.invalidate_all()
        base = base.browse(base.id)
        after_ids = set(base.with_context(active_test=False).product_variant_ids.ids)
        if len(after_ids) != count or not set(before) <= after_ids:
            report["problems"].append(
                "Odoo rebuilt variants after the move (%d -> %d)"
                % (count, len(after_ids)))

        # 11. CHECK EVERY NUMBER AGAINST THE ONE IT HAD.
        self.env.flush_all()
        self.env.invalidate_all()
        for product in Product.browse(list(before)):
            was = before[product.id]
            now = {
                "price": product.lst_price,
                "qty": product.qty_available,
                "reserved": sum(product.stock_quant_ids.mapped(
                    "reserved_quantity")) if "stock_quant_ids" in product._fields
                else 0.0,
                "cost": product.standard_price,
            }
            for key in ("price", "qty", "reserved", "cost"):
                if float_compare(was[key], now[key], precision_digits=2):
                    report["problems"].append(
                        "%s: %s was %s, now %s"
                        % (product.display_name, key, was[key], now[key]))

        report["variants"] = len(base.product_variant_ids)
        report["notes"].append(
            "%d 2\" and %d 3\" variant(s) are now %r, ids kept"
            % (len(staying.filtered("active")), len(moving), survivor_name))

    @api.model
    def _aa_track_size_boms(self, base, other, ptav2, ptav3, swap, report):
        Bom = self.env.get("mrp.bom")
        if Bom is None:
            return
        base_bom = Bom.search([("product_tmpl_id", "=", base.id),
                               ("product_id", "=", False)], limit=1)
        other_bom = Bom.search([("product_tmpl_id", "=", other.id),
                                ("product_id", "=", False)], limit=1)

        # Variant-level BoMs of a moved 3" go with it.
        for bom in Bom.with_context(active_test=False).search([
                ("product_tmpl_id", "=", other.id), ("product_id", "!=", False)]):
            bom.write({
                "product_tmpl_id": base.id,
                "bom_line_ids": [(1, l.id, {
                    "bom_product_template_attribute_value_ids": [(6, 0, swap(
                        l.bom_product_template_attribute_value_ids).ids)]})
                    for l in bom.bom_line_ids],
            })

        if not other_bom:
            return

        # Every 2" line becomes a 2"-only line.
        for bom_line in base_bom.bom_line_ids:
            bom_line.bom_product_template_attribute_value_ids = [(4, ptav2.id)]
        for op in base_bom.operation_ids:
            if op.bom_product_template_attribute_value_ids:
                op.bom_product_template_attribute_value_ids = [(4, ptav2.id)]

        # The 3" lines move, as records, and become 3"-only lines.
        lines = other_bom.bom_line_ids
        for bom_line in lines:
            bom_line.write({
                "bom_id": base_bom.id,
                "bom_product_template_attribute_value_ids": [(6, 0, (swap(
                    bom_line.bom_product_template_attribute_value_ids)
                    | ptav3).ids)],
            })

        # Open work orders follow their lines. Only the BoM changes on a
        # confirmed job - Odoo recomputes nothing else once out of draft,
        # and the two bills were checked to agree on type, quantity, unit
        # and operation type.
        productions = self.env["mrp.production"].search([
            ("bom_id", "=", other_bom.id),
            ("state", "not in", ("done", "cancel"))])
        if productions:
            productions.with_context(skip_compute_move_raw_ids=True).write(
                {"bom_id": base_bom.id})

        # The old bill keeps its operations (done jobs' work orders name
        # them) and is archived.
        other_bom.active = False
        report["notes"].append(
            "%d BoM line(s) moved to one bill for both sizes; %d open job(s)"
            " follow" % (len(lines), len(productions)))


class ProductTemplateRaw(models.Model):
    """THE RAW FOLD: forty-odd one-piece products into two.

    Same principle as the prepared tracks - EVERY PRODUCT KEEPS ITS ID - so
    the RAW reserved by an open Track Prep job, its stock, its cost, its AA
    part number, its min/max rule and the settings that name it all stay put.
    Each RAW piece is today a template of its own with ONE variant and no
    choices; that variant is handed to the survivor and given its choices,
    read off its own name by `_aa_raw_track_facts` (the tested reader).

    WHAT LIVED ON THE OLD TEMPLATE GOES TO THE VARIANT: the 2x2 angle an ATL
    horizontal needs (`aa_variant_prep_*`, which `_aa_prep_part` reads first),
    the vendor prices (given the variant they price), and the picture.
    CHI/ATL becomes the Line choice, which `_aa_line` reads first and
    `_aa_line_twin` pairs variant to variant - the 2026-11-27 design.

    NO HOLES ARE BUILT. Odoo would create a variant for every combination
    nobody stocks (a Black ATL, a 2" 10'6"), and each would take an AA part
    number. They are simply never created: for an `always` attribute a
    combination with no variant is one Odoo already treats as impossible.
    """

    _inherit = "product.template"

    @api.model
    def _aa_raw_pieces(self, kind):
        """{template: (variant, facts)} - the active one-piece RAW products."""
        found = {}
        for template in self.with_context(lang="en_US").search(
                [("name", "ilike", "Track RAW")]):
            variants = template.product_variant_ids
            if len(variants) != 1:
                continue
            facts = variants._aa_raw_track_facts()
            if facts and facts["kind"] == kind:
                found[template] = (variants, facts)
        return found

    @api.model
    def _aa_merge_one_raw_size(self, family, dry_run=True):
        kind, survivor_name = family
        report = {
            "survivor": "%s (2\" + 3\")" % survivor_name,
            "state": "skipped", "products": 0, "variants": 0,
            "problems": [], "notes": [],
        }
        merged = self._aa_track_size_survivor(survivor_name)
        if merged:
            report["state"] = "already merged"
            report["variants"] = len(merged.with_context(
                active_test=True).product_variant_ids)
            return report

        # ALREADY ONE PRODUCT PER SIZE (Prod, 2026-11-30): the per-size RAW
        # families of raw_track_families.py were merged by the Catalogue
        # Merge before this button was pressed, so there are no one-piece
        # products left - there are '2" Horizontal Track RAW' and
        # '3" Horizontal Track RAW', each with its own variants. Fold those
        # the way the prepared tracks are folded, ids kept.
        two_name = '2" %s' % survivor_name
        three_name = '3" %s' % survivor_name
        Tmpl = self.with_context(lang="en_US")
        if Tmpl.search_count([("name", "in", (two_name, three_name))]):
            return self._aa_merge_raw_size_templates(
                survivor_name, two_name, three_name, report, dry_run)

        pieces = self._aa_raw_pieces(kind)
        report["products"] = len(pieces)
        self._aa_raw_size_check(pieces, survivor_name, report)
        if report["problems"]:
            return report

        try:
            with self.env.cr.savepoint():
                self._aa_raw_size_do(pieces, survivor_name, report)
                if report["problems"] or dry_run:
                    raise _SizeRolledBack()
        except _SizeRolledBack:
            report["state"] = "skipped" if report["problems"] else "rehearsed"
        except Exception as exc:  # noqa: BLE001 - same contract as the merge
            report["state"] = "skipped"
            report["problems"].append("merge failed, rolled back: %s" % exc)
            _logger.exception("RAW size merge failed for %s", survivor_name)
        else:
            report["state"] = "merged"
        return report

    @api.model
    def _aa_merge_raw_size_templates(self, survivor_name, two_name, three_name,
                                     report, dry_run=True):
        """Fold '2" X RAW' and '3" X RAW' - each already a product with
        variants - into one 'X RAW' with a Track Size choice.

        The prepared-track fold does the moving (`_aa_track_size_do`). Two
        things differ for RAW: the 3" has lengths the 2" never had (10'6",
        17'6", 15'4"), so those values are first ADDED to the 2"'s choices
        without building any product; and the family is not square, so
        Odoo's own variant rebuild is not run - the holes stay holes, as in
        the one-piece RAW fold.
        """
        report["products"] = 2
        base, other = self._aa_track_size_pair(two_name, three_name, report)
        if report["problems"]:
            return report

        attribute = self.env.ref(SIZE_ATTRIBUTE, raise_if_not_found=False)
        if not attribute:
            report["problems"].append("the Track Size attribute is missing")
            return report
        for tmpl in (base, other):
            if attribute in tmpl.attribute_line_ids.attribute_id:
                report["problems"].append(
                    "%r already has a Track Size" % tmpl.name)
        for fname in MUST_AGREE:
            if fname in base._fields and base[fname] != other[fname]:
                report["problems"].append(
                    "the two products disagree on %s" % base._fields[fname].string)
        if set(base.attribute_line_ids.attribute_id.ids) != set(
                other.attribute_line_ids.attribute_id.ids):
            report["problems"].append(
                "the two products do not offer the same choices")
        if self.with_context(active_test=False).search_count([
                ("name", "=", survivor_name),
                ("id", "not in", (base | other).ids)]):
            report["problems"].append(
                "a product called %r already exists" % survivor_name)
        Bom = self.env.get("mrp.bom")
        if Bom is not None and Bom.with_context(active_test=False).search_count(
                [("product_tmpl_id", "in", (base | other).ids)]):
            report["problems"].append("a RAW piece has a bill of materials")
        if report["problems"]:
            return report

        Product = self.env["product.product"].with_context(active_test=False)
        facts_before = {p.id: p._aa_raw_track_facts()
                        for p in (base | other).product_variant_ids}

        try:
            with self.env.cr.savepoint():
                for oline in other.attribute_line_ids:
                    bline = base.attribute_line_ids.filtered(
                        lambda l, a=oline.attribute_id: l.attribute_id == a)
                    missing = oline.value_ids - bline.value_ids
                    if missing:
                        bline.with_context(create_product_product=False).write(
                            {"value_ids": [(4, v.id) for v in missing]})
                        report["notes"].append(
                            "%s: %s added to the choices (no product made)"
                            % (oline.attribute_id.name,
                               ", ".join(missing.mapped("name"))))

                self._aa_track_size_do(base, other, survivor_name, report,
                                       rebuild_check=False)

                self.env.flush_all()
                self.env.invalidate_all()
                for pid, was in facts_before.items():
                    product = Product.browse(pid)
                    now = product._aa_raw_track_facts()
                    if not was or not now or any(
                            now.get(k) != was.get(k) for k in
                            ("kind", "size", "inches", "colour", "line")):
                        report["problems"].append(
                            "%s now reads as %s, was %s"
                            % (product.display_name, now, was))

                if report["problems"] or dry_run:
                    raise _SizeRolledBack()
        except _SizeRolledBack:
            report["state"] = "skipped" if report["problems"] else "rehearsed"
        except Exception as exc:  # noqa: BLE001 - same contract as the merge
            report["state"] = "skipped"
            report["problems"].append("merge failed, rolled back: %s" % exc)
            _logger.exception("RAW size merge failed for %s", survivor_name)
        else:
            report["state"] = "merged"
        return report

    @api.model
    def _aa_raw_size_check(self, pieces, survivor_name, report):
        if not pieces:
            report["problems"].append("no one-piece RAW products of this type")
            return
        sizes = {facts["size"] for _v, facts in pieces.values()}
        if sizes != {"2", "3"}:
            report["problems"].append(
                "expected 2\" and 3\" pieces, found %s" % sorted(sizes))
        if not self.env.ref(SIZE_ATTRIBUTE, raise_if_not_found=False):
            report["problems"].append("the Track Size attribute is missing")
        templates = list(pieces)
        first = templates[0]
        for tmpl in templates[1:]:
            for fname in MUST_AGREE:
                if fname in tmpl._fields and tmpl[fname] != first[fname]:
                    report["problems"].append(
                        "%r and %r disagree on %s" % (
                            first.name, tmpl.name, tmpl._fields[fname].string))
        lines = {tuple(sorted((l.attribute_id.id, tuple(sorted(l.value_ids.ids)))
                              for l in t.attribute_line_ids)) for t in templates}
        if len(lines) > 1:
            report["problems"].append(
                "the pieces do not all carry the same options")
        for tmpl, (variant, _facts) in pieces.items():
            if variant.product_template_attribute_value_ids:
                report["problems"].append(
                    "%r already has choices on it" % tmpl.name)
        keys = {}
        for tmpl, (_v, f) in pieces.items():
            key = (f["size"], f["inches"], f["colour"], f["line"])
            if key in keys:
                report["problems"].append(
                    "%r and %r are the same piece" % (keys[key], tmpl.name))
            keys[key] = tmpl.name
        if self.with_context(active_test=False).search_count(
                [("name", "=", survivor_name)]):
            report["problems"].append(
                "a product called %r already exists" % survivor_name)
        Bom = self.env.get("mrp.bom")
        if Bom is not None and Bom.with_context(active_test=False).search_count(
                [("product_tmpl_id", "in", [t.id for t in templates])]):
            report["problems"].append("a RAW piece has a bill of materials")

    @api.model
    def _aa_raw_value(self, xmlid, name, sequence=10):
        attribute = self.env.ref(xmlid)
        Value = self.env["product.attribute.value"]
        value = Value.search([("attribute_id", "=", attribute.id),
                              ("name", "=", name)], limit=1)
        return value or Value.create({"attribute_id": attribute.id,
                                      "name": name, "sequence": sequence})

    @api.model
    def _aa_raw_size_do(self, pieces, survivor_name, report):
        from .raw_track_families import raw_length_value

        Product = self.env["product.product"].with_context(active_test=False)
        rounding = self.env.company.currency_id.rounding
        templates = list(pieces)
        variants = Product.browse([v.id for v, _f in pieces.values()])
        facts_of = {v.id: f for v, f in pieces.values()}

        def sold(p):
            return sum(p.stock_quant_ids.mapped("reserved_quantity")) \
                if "stock_quant_ids" in p._fields else 0.0

        before = {p.id: {"price": p.lst_price, "qty": p.qty_available,
                         "reserved": sold(p), "cost": p.standard_price}
                  for p in variants}

        # THE BASE: the best-stocked 2" Black CHI piece, the merge's own rule.
        def rank(t):
            v, f = pieces[t]
            return (f["size"] == "2", f["line"] == "chi", f["colour"] == "Black",
                    v.qty_available, -t.id)
        base = max(templates, key=rank)

        # THE CHOICES, only the values these pieces actually use, in order.
        with_line = any(f["line"] == "atl" for f in facts_of.values())
        sizes = sorted({f["size"] for f in facts_of.values()})
        inches = sorted({f["inches"] for f in facts_of.values()})
        colours = [c for c in ("Black", "White", "Galvanized")
                   if c in {f["colour"] for f in facts_of.values()}]
        size_vals = {s: self.env.ref(SIZE_VALUES[s]) for s in sizes}
        length_vals = {i: self._aa_raw_value(RAW_LENGTH, raw_length_value(i), n)
                       for n, i in enumerate(inches)}
        colour_vals = {c: self._aa_raw_value(RAW_COLOUR, c, n)
                       for n, c in enumerate(colours)}
        line_vals = {l: self._aa_raw_value(RAW_LINE, l.upper(), n)
                     for n, l in enumerate(("chi", "atl"))} if with_line else {}

        Line = self.env["product.template.attribute.line"].with_context(
            create_product_product=False)
        first = min(base.attribute_line_ids.mapped("sequence") or [10])
        made = {}
        for n, (xmlid, values) in enumerate((
                (SIZE_ATTRIBUTE, size_vals), (RAW_LENGTH, length_vals),
                (RAW_COLOUR, colour_vals), (RAW_LINE, line_vals))):
            if not values:
                continue
            ptal = Line.create({
                "product_tmpl_id": base.id,
                "attribute_id": self.env.ref(xmlid).id,
                "value_ids": [(6, 0, [v.id for v in values.values()])],
                "sequence": first - 10 + n,
            })
            made[xmlid] = {v.product_attribute_value_id.id: v
                           for v in ptal.product_template_value_ids}

        # No-variant options the pieces already carry (Track Preparation on
        # the verticals): the survivor's own record of the same value.
        base_nv = {(v.attribute_id.id, v.product_attribute_value_id.id): v
                   for v in self.env["product.template.attribute.value"]
                   .with_context(active_test=False)
                   .search([("product_tmpl_id", "=", base.id)])}

        def swap(ptavs):
            out = self.env["product.template.attribute.value"]
            for ptav in ptavs:
                out |= base_nv.get((ptav.attribute_id.id,
                                    ptav.product_attribute_value_id.id), ptav)
            return out

        # THE BASE FIRST, AND THE TEMPLATE LAST. Odoo allows one live variant
        # per (template, combination), and a one-piece product's combination
        # is empty - so a piece moved before its choices are written collides
        # with the base's own piece, which is also still empty.
        for tmpl in [base] + [t for t in templates if t != base]:
            variant, f = pieces[tmpl]
            chosen = [made[SIZE_ATTRIBUTE][size_vals[f["size"]].id],
                      made[RAW_LENGTH][length_vals[f["inches"]].id],
                      made[RAW_COLOUR][colour_vals[f["colour"]].id]]
            if with_line:
                chosen.append(made[RAW_LINE][line_vals[f["line"]].id])
            values = {"product_template_attribute_value_ids":
                      [(6, 0, [c.id for c in chosen])]}
            if "aa_variant_prep_part_id" in variant._fields \
                    and tmpl.aa_prep_part_id and not variant.aa_variant_prep_part_id:
                values.update({
                    "aa_variant_prep_part_id": tmpl.aa_prep_part_id.id,
                    "aa_variant_prep_part_qty": tmpl.aa_prep_part_qty or 1.0,
                    "aa_variant_prep_note": tmpl.aa_prep_note or False,
                })
            if tmpl.image_1920 and not variant.image_variant_1920:
                values["image_variant_1920"] = tmpl.image_1920
            variant.write(values)
            self.env.flush_all()
            if tmpl != base:
                variant.write({"product_tmpl_id": base.id})
                variant.flush_recordset()

            for seller in self.env["product.supplierinfo"].with_context(
                    active_test=False).search([("product_tmpl_id", "=", tmpl.id)]):
                seller.write({"product_tmpl_id": base.id,
                              "product_id": seller.product_id.id or variant.id})

        for model in ("stock.move", "mrp.production"):
            Model = self.env.get(model)
            if Model is None or "never_product_template_attribute_value_ids" \
                    not in Model._fields:
                continue
            for record in Model.search([
                    ("never_product_template_attribute_value_ids.product_tmpl_id",
                     "in", [t.id for t in templates if t != base])]):
                record.with_context(skip_compute_move_raw_ids=True).write({
                    "never_product_template_attribute_value_ids": [(6, 0, swap(
                        record.never_product_template_attribute_value_ids).ids)]})

        # The template's own CHI/ATL fields described ONE piece; the survivor
        # holds them all, and the Line choice now says which is which.
        clear = {}
        for fname in ("aa_hw_line", "aa_line_twin_id", "aa_prep_part_id",
                      "aa_prep_note"):
            if fname in base._fields and base[fname]:
                clear[fname] = False
        if clear:
            base.write(clear)
        base.name = survivor_name

        Suggestion = self.env.get("aa.addon.suggestion")
        others = [t for t in templates if t != base]
        if Suggestion is not None:
            Suggestion.search(["|", ("addon_tmpl_id", "in", [t.id for t in others]),
                               ("product_tmpl_id", "in", [t.id for t in others])]).unlink()
        for tmpl in others:
            tmpl.write({"active": False, "aa_line_twin_id": False}
                       if "aa_line_twin_id" in tmpl._fields else {"active": False})

        # Prices: nothing may move. All RAW is priced alike today, so this is
        # normally nought everywhere.
        self.env.flush_all()
        self.env.invalidate_all()
        adjusted = 0
        for p in Product.browse(list(before)):
            rest = round(before[p.id]["price"] - p.lst_price, 2)
            if float_compare(rest, 0.0, precision_rounding=rounding):
                p.aa_price_adjust = rest
                adjusted += 1

        self.env.flush_all()
        self.env.invalidate_all()
        base = self.browse(base.id)
        for p in Product.browse(list(before)):
            if p.product_tmpl_id != base:
                report["problems"].append("%s did not move" % p.display_name)
            facts = p._aa_raw_track_facts()
            was = facts_of[p.id]
            if not facts or any(facts[k] != was[k] for k in
                                ("kind", "size", "inches", "colour", "line")):
                report["problems"].append(
                    "%s now reads as %s, was %s" % (p.display_name, facts, was))
            now = {"price": p.lst_price, "qty": p.qty_available,
                   "reserved": sold(p), "cost": p.standard_price}
            for key in now:
                if float_compare(before[p.id][key], now[key], precision_digits=2):
                    report["problems"].append("%s: %s was %s, now %s" % (
                        p.display_name, key, before[p.id][key], now[key]))

        report["variants"] = len(base.product_variant_ids)
        report["notes"].append(
            "%d RAW pieces are now %r, ids kept%s" % (
                len(variants), survivor_name,
                "; %d price adjustment(s)" % adjusted if adjusted else ""))
        if with_line:
            report["notes"].append("CHI/ATL is the Line choice; the 2x2 angle"
                                   " note moved onto each ATL piece")
