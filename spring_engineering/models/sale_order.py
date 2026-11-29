import math
import re

from odoo import _, models
from odoo.exceptions import ValidationError
from odoo.http import request
from odoo.tools.misc import formatLang

from .sale_order_line import FASTENER_ROLES

# The attribute value that means "send it ready to fit". Matched on the VALUE's
# name rather than on an xml id, so the owner can attach the attribute to track
# products by hand - which is how the other product options on these pages are
# set up - without the code needing to know which products those are.
PREPARED = "prepared"

# WHICH FLAG ANGLE A PREPARED TRACK TAKES: the one that fits its track (owner,
# 2026-10-22, after looking it up - "3" do infact use 6-3/8", so could you make
# it so that 3" tracks automatically use the 6-3/8" and the 2" tracks use
# 5.9""). A 2" track takes the 5.9", a 3" track the 6-3/8".
#
# THE SHOP HAS BEEN SENDING 5.9" TO EVERY TRACK, which is what the owner saw
# when he tested. Not by rule: the lookup ordered its matches by name and 5.9
# sorts before 6-3/8, so a 3" prepared track has been getting the short angle
# by alphabet. Anything already shipped that way is wrong on the job.
#
# {track size: (how that flag angle's size is spelled, what to call it)}. The
# regexes are loose about the separator because a catalogue spells a fraction
# several ways; the labels are for the message a customer reads when the part
# is missing, so they are spelled the way the owner spells them.
TRACK_PREP_FLAG_BY_TRACK_SIZE = {
    "2": (r"5\s*\.\s*9(?!\d)", '5.9"'),
    "3": (r"6\s*-?\s*3\s*/\s*8", '6-3/8"'),
}


class SaleOrder(models.Model):
    _inherit = "sale.order"

    # --- the least this shop will take as an order ----------------------------
    #
    # SAID ONCE, WHERE EVERY WAY OUT OF THE CART ALREADY ASKS. Odoo's own
    # question is _is_cart_ready, and it is asked in three places that matter:
    # the checkout button keys its `disabled` on it, the payment routes call
    # _check_cart_is_ready_to_be_paid which calls it, and the cart page passes
    # it to the template. Answering it is therefore the whole of the rule -
    # there is no fourth door to bolt, and nothing to keep in step.
    #
    # The amount is a WEBSITE setting, so an order with no website - anything
    # raised in the back office - has no minimum and is never held up by this.

    def _aa_amount_for_minimum(self):
        """What counts towards the minimum: the goods, before tax.

        DELIVERY DOES NOT COUNT, and neither does tax. A minimum order is about
        how much is being bought, and letting the shipping charge make up the
        difference would mean a far-away customer qualifies with a smaller
        order than one next door. This is the Subtotal the cart page shows, so
        the figure the customer is asked to reach is the figure in front of
        them.
        """
        self.ensure_one()

        return sum(
            line.price_subtotal
            for line in self.order_line
            if not line.is_delivery and not line.display_type
        )

    def _aa_minimum_shortfall(self):
        """How much this cart is short, or 0 when it may be checked out.

        AN EMPTY CART IS NOT "SHORT". It cannot be checked out either, but Odoo
        says that for itself and the cart page says so in plain words; adding
        "spend another $500" to an empty cart would be two messages about the
        same nothing.
        """
        self.ensure_one()

        minimum = self.website_id.aa_minimum_order_amount or 0.0

        if minimum <= 0 or not self.order_line:
            return 0.0

        goods = self._aa_amount_for_minimum()
        currency = self.currency_id or self.website_id.currency_id

        # COMPARED IN MONEY, NOT IN FLOATING POINT. A cart of exactly the
        # minimum can land a hundredth of a cent under it once a few lines
        # have been added up, and refusing that order - with a message asking
        # for $0.00 more - is indefensible.
        if currency and currency.compare_amounts(goods, minimum) >= 0:
            return 0.0

        if not currency and goods >= minimum:
            return 0.0

        return minimum - goods

    def _is_cart_ready(self):
        return super()._is_cart_ready() and not self._aa_minimum_shortfall()

    def _check_cart_is_ready_to_be_paid(self):
        """Say which rule stopped it, rather than "verify previous steps".

        Odoo's message for a cart that is not ready has to cover every reason
        at once, so it names none of them. A customer who cannot pay because
        of a rule nobody has told them about has no way to work out what to do
        next, and the honest answer is short.
        """
        shortfall = self._aa_minimum_shortfall()

        if shortfall:
            raise ValidationError(_(
                "Orders start at %(minimum)s. Your cart comes to %(total)s,"
                " so please add %(short)s more before checking out.",
                minimum=self._aa_money(
                    self.website_id.aa_minimum_order_amount),
                total=self._aa_money(self._aa_amount_for_minimum()),
                short=self._aa_money(shortfall),
            ))

        return super()._check_cart_is_ready_to_be_paid()

    def _allow_express_checkout(self):
        """The express buttons are a door of their own.

        Apple Pay and the like skip the cart's own button entirely, so a
        minimum that only disabled that button would be no minimum at all for
        anybody who used them.
        """
        return (super()._allow_express_checkout()
                and not self._aa_minimum_shortfall())

    def _aa_money(self, amount):
        """An amount as the customer reads it, for a message."""
        self.ensure_one()
        currency = self.currency_id or self.website_id.currency_id

        return formatLang(self.env, amount or 0.0,
                          currency_obj=currency) if currency else "%.2f" % (
            amount or 0.0)

    # THE PRODUCTS WHOSE PRICE IS CONFIGURED, NOT LISTED. Both deliberately
    # list at zero: what they cost is worked out by the calculator from cone,
    # steel, labour and markup, and written onto the line.
    CONFIGURED_PRICE_PRODUCTS = (
        "spring_engineering.product_custom_spring",
        "spring_engineering.product_custom_filler",
    )

    def _door_configured_price_products(self):
        products = self.env["product.product"]

        for ref in self.CONFIGURED_PRICE_PRODUCTS:
            template = self.env.ref(ref, raise_if_not_found=False)

            if template:
                products |= template.sudo().product_variant_ids

        return products

    def _get_update_prices_lines(self):
        """Leave a configured assembly's price alone when prices are recomputed.

        THE BUG THIS FIXES CHARGED NOTHING. A custom spring assembly priced at
        342.56 reached the payment step and became 0.00, and stayed 0.00 on
        every page after it - the customer could pay nothing for a made-to-order
        assembly.

        _recompute_prices runs whenever the pricelist changes, and the pricelist
        resolves late in checkout, when the partner is finally known. It calls
        _compute_price_unit with force_price_recomputation, which overrides even
        a manually written price, and the product deliberately lists at zero, so
        zero is what it computed. An ordinary quantity change never did this,
        which is why the cart looked right until the last screen.

        This hook exists for exactly this: Odoo documents it as excluding lines
        that should not be updated from the pricelist. These lines never came
        from a pricelist - the price is cone plus steel plus labour, times the
        markup - so there is nothing for a pricelist to say about them.
        """
        lines = super()._get_update_prices_lines()
        configured = self._door_configured_price_products()

        if not configured:
            return lines

        return lines - lines.filtered(lambda l: l.product_id in configured)

    # --- what counts as a prepared vertical track -----------------------------

    def _track_prep_is_prepared(self, line):
        """True when this cart line is a vertical track ordered PREPARED."""
        values = line.product_no_variant_attribute_value_ids

        return any(
            (v.name or "").strip().lower() == PREPARED for v in values
        )

    def _track_prep_door_height_feet(self, line):
        """The door height a cart line's track is for, in FEET."""
        return self._track_prep_height_from_name(
            line.product_id.display_name or "")

    def _track_prep_height_from_name(self, name):
        """The door height this track is for, in FEET, or 0 if unreadable.

        READ FROM THE PRODUCT NAME, because that is where it lives: the
        products are named like "CH-VT-2-2 Vertical Track 76-7 door height
        black", and the figure before "door height" is the door height in FEET.

        Name parsing is fragile and this is the fragile part of the feature, so
        it fails LOUDLY rather than guessing: a name this cannot read adds no
        parts and tells the customer to call, instead of silently shipping the
        wrong number of brackets. If the naming ever changes, the warning says
        so on the first order rather than after fifty.
        """
        # THE FOOT MARK IS THE POINT. The live products are named
        #
        #   [CH-VT-2"] 2" Vertical Track 76" - 7' Door Height Black
        #
        # so the figure before "Door Height" carries a PRIME - 7' - and the
        # first version of this pattern allowed only "ft", "foot" and "feet".
        # It read nothing, and every prepared track came back "we could not
        # read the door height". The inch marks are why this must not simply
        # grab the first number either: 2" and 76" both appear before it.
        #
        # Accepted: 7' Door Height, 7’ Door Height, 7 ft door height, 76-7 door
        # height, and a bare "8 door height".
        hit = re.search(
            r"(\d+(?:\.\d+)?)\s*(?:'|\u2019|ft\.?|foot|feet)?\s*[-\u2013]?\s*door\s*height",
            name,
            re.I,
        )

        if not hit:
            return 0

        feet = float(hit.group(1))

        # A plausible door is between 5 and 20 feet. Anything else means the
        # number matched is not a door height, so treat it as unreadable.
        if not 5 <= feet <= 20:
            return 0

        return feet

    # THE JAMB BRACKETS ONE VERTICAL TRACK NEEDS, by door height.
    #
    # Taken from the owner's own garage door calculator, which carries the rule
    # as a table - andy0808al.github.io/garage-door-calculator, the JB array:
    #
    #     {min:0,   max:84,  j10:4, j12:4,  j14:4,  j16:null}
    #     {min:85,  max:96,  j10:4, j12:5,  j14:5,  j16:null}
    #     {min:97,  max:108, j10:4, j12:5,  j14:5,  j16:2}
    #     ... up to 192 inches
    #
    # PER TRACK, which is what a customer buys. The calculator calls these
    # numbers "per side" and doubles them for a door, because a door has two
    # vertical tracks - but the shop sells the tracks ONE AT A TIME, so the
    # per-side figure is the per-product figure and no doubling belongs here.
    # The owner states it plainly: "for one track its 4/4/4 for a 7 foot door",
    # and "when buying vertical tracks users are buying them individually not
    # in pairs".
    #
    # These quantities have now been wrong in both directions. They were first
    # read off a configurator result pasted into chat, which gave 6, 8 and 10
    # brackets by section count. Then the calculator's own table replaced that,
    # but doubled, on the belief that one product was the L & R pair - a belief
    # taken from the words "(L & R pair)" in a pasted track description, never
    # checked against what the product actually is. Doubled, every prepared
    # track shipped twice the brackets it needs.
    #
    # The table reaches 16 ft, which is what closes the 11 and 12 ft gap that
    # used to refuse those doors.
    BRACKET_MIX = (
        (0, 7, {"10": 4, "12": 4, "14": 4}),
        (8, 8, {"10": 4, "12": 5, "14": 5}),
        (9, 9, {"10": 4, "12": 5, "14": 5, "16": 2}),
        (10, 10, {"10": 4, "12": 5, "14": 5, "16": 4}),
        (11, 11, {"10": 4, "12": 5, "14": 5, "16": 6}),
        (12, 12, {"10": 4, "12": 6, "14": 6, "16": 6}),
        (13, 13, {"10": 4, "12": 6, "14": 6, "16": 8}),
        (14, 14, {"10": 4, "12": 6, "14": 8, "16": 8}),
        (15, 15, {"10": 4, "12": 6, "14": 8, "16": 10}),
        (16, 16, {"10": 4, "12": 6, "14": 10, "16": 10}),
    )

    # The catalogue part numbers, which are what the lookup keys on - a SKU is
    # a far steadier handle than a name someone may retitle.
    BRACKET_CODES = {
        "10": "ATL-610J10JBBR",
        "12": "ATL-614J12JBBR",
        "14": "ATL-616J14JBBR",
        "16": "ATL-616J16JBBR",
    }

    def _track_prep_bracket_mix(self, height_feet):
        """{size: quantity for ONE track} for this door, or {} if off the table.

        Off the table means off it. The table stops at 16 ft because the
        owner's calculator stops at 192 inches, and continuing the pattern past
        it would be inventing a trade rule rather than following one. A height
        it does not cover adds nothing and says to call.
        """
        for low, high, mix in self.BRACKET_MIX:
            if low <= height_feet <= high:
                return dict(mix)

        return {}

    # WHERE A BRACKET'S SIZE LIVES IN ITS NAME. Anchored on the hash the owner
    # writes, or the "J-" the catalogue uses, so the size is read from the
    # place it is declared rather than from the first number that happens to
    # appear - a pack count, a length, a price.
    _BRACKET_SIZE_ANCHORED = r"(?:#|\bJ-?)\s*-?\s*(\d+)"
    # A name with no hash at all - "Jamb Bracket 10 Black" - declares its size
    # with a bare number, so that is the fallback reading.
    _BRACKET_SIZE_BARE = r"(?<!\d)(\d+)(?!\d)"

    def _track_prep_declared_size(self, name):
        """The size this product's name claims to be, as an int, or None.

        ONE PRODUCT IS ONE SIZE, which is true of every bracket the owner
        stocks, and reading the name that way is what keeps a size-12 bracket
        named "Jamb Bracket # 12 Black (10 pack)" from answering to size 10.
        The alternative - asking "does 10 appear anywhere in this name" - says
        yes to that product, and the customer gets the wrong bracket.
        """
        for pattern in (self._BRACKET_SIZE_ANCHORED, self._BRACKET_SIZE_BARE):
            hit = re.search(pattern, name or "", re.I)

            if hit:
                return int(hit.group(1))

        return None

    def _track_prep_bracket_product(self, size, colour):
        """The jamb bracket of this size, in the track's finish.

        THE BRACKETS ARE COLOUR-MATCHED, like the flag angles. The owner stocks
        "Jamb Bracket # 10 Black" and "Jamb Bracket # 10 White" - eight
        products, four per finish - and only four of them belong on any given
        track.

        TOLERANT, BECAUSE AN EXACT NAME IS A TRAP. This once required the name
        to be exactly "Jamb Bracket # 10 Black". Any difference - "#10" without
        the space, a hyphen, a double space, a trailing one - matched nothing,
        and a bracket that is not found does not fail by itself: _track_prep_sync
        abandons the WHOLE preparation, removing every part and adding none. So
        one space in one product name empties the order of brackets AND flag
        angles, leaving the track by itself. That is a great deal of consequence
        to hang on a space.

        An earlier version before that searched only the catalogue part numbers
        and the "J-10 Jamb Bracket" names from garage_door_supply's data. The
        live site has neither, so every prepared track was refused with a list
        of three part numbers that exist nowhere.
        """
        Product = self.env["product.product"].sudo()

        # 1. The names the owner actually stocks, and the obvious variant of
        #    them. First, so the ordinary case never depends on the scan below
        #    and always answers with the same product.
        for pattern in ("Jamb Bracket # %s %s", "Jamb Bracket #%s %s"):
            found = Product.search(
                [("name", "=ilike", pattern % (size, colour))], limit=1
            )

            if found:
                return found

        # 2. Anything that reads like a jamb bracket of this size in this
        #    finish - including, since the colours and sizes were folded into
        #    one product (owner, 2026-10-21), a VARIANT of one. The size and
        #    the finish used to be in the name and are now values on the
        #    variant, so the reading is done on _aa_choice_text: the name with
        #    the chosen values on the end. Before the merge that is just the
        #    name, which is why this one path serves both.
        wanted = int(size)
        candidates = Product.browse()

        for product in Product.search([("name", "ilike", "jamb")]):
            name = product._aa_choice_text()

            if not re.search(r"\bbracket\b", name, re.I):
                continue

            # A black track must never be given a white bracket, so the finish
            # is required as a WHOLE WORD - Black does not match Blackened.
            if not re.search(r"\b%s\b" % re.escape(colour), name, re.I):
                continue

            if self._track_prep_declared_size(name) == wanted:
                candidates |= product

        # ONE ANSWER, ALWAYS THE SAME ONE. This used to order by name and take
        # the first, which no longer separates anything: every variant of a
        # product carries its product's name.
        if candidates:
            return candidates._aa_pick_stable()

        # 3. The catalogue part numbers, for a database carrying
        #    garage_door_supply's data instead of the owner's own products.
        code = self.BRACKET_CODES.get(size)

        if code:
            found = Product.search([("default_code", "=", code)], limit=1)

            if found:
                return found

        return Product.search(
            [("name", "=ilike", "J-%s Jamb Bracket" % size)], limit=1
        )

    def _track_prep_flag_name(self, colour, track_size=None):
        """What the lookup wanted, phrased so a person can search for it.

        With the size in it when the track stated one, because "Flag Angle
        White" sends somebody looking at two products and this says which.
        """
        wanted = TRACK_PREP_FLAG_BY_TRACK_SIZE.get(track_size or "")

        if wanted:
            return "Flag Angle %s %s" % (wanted[1], colour)

        return "Flag Angle %s" % colour

    def _track_prep_bracket_name(self, size, colour):
        """What the lookup wanted, phrased so a person can search for it."""
        return "Jamb Bracket # %s %s" % (size, colour)

    # ONE PER TRACK. A flag angle sits at the top of a single vertical track,
    # so a door takes two and a track takes one - which is what the owner asked
    # for in the first place: "jamb brackets, just 1 flag angle". The owner's
    # own kit configurator returns "2 flag angles" for a 9' x 7' DOOR, the same
    # answer counted the other way round.
    #
    # This was 2 for as long as the bracket table was doubled, on the same
    # mistaken belief that one product was the L & R pair.
    FLAG_ANGLES_PER_TRACK = 1

    # The finishes a track and its flag angle come in. Matched as whole words so
    # a track that merely mentions a colour elsewhere in its name is not caught.
    COLOURS = ("Black", "White")

    def _track_prep_colour(self, line):
        """The finish of a cart line's track."""
        return self._track_prep_colour_from_name(
            line.product_id.display_name or "")

    def _track_prep_colour_from_name(self, name):
        """The track's finish, as the flag angle products spell it, or None.

        The flag angle has to MATCH THE TRACK: the products are "Flag Angle
        Black" and "Flag Angle White", so a black track must not ship a white
        angle. There is no sensible default here - shipping the wrong colour is
        a return - so an unrecognised finish adds nothing and says so, the same
        as an unreadable height.
        """
        for colour in self.COLOURS:
            if re.search(r"\b%s\b" % colour, name or "", re.I):
                return colour

        return None

    # HOW A TRACK SAYS WHAT SIZE IT IS, in the two places it says it: the name
    # leads with it ('2" Vertical Track 100" - 9\' Door Height Black') and the
    # part number carries it (CH-VT-2", CH-HT-3"). The code is tried as well as
    # the name because a name can be retitled, and because the display name a
    # line carries starts with the reference in brackets.
    #
    # The 100" in the middle of that name is why this is anchored on the words
    # "Vertical"/"Horizontal Track" rather than on "the first number": a track
    # states its length in inches too, and reading that as a track size would
    # ask for a 100" flag angle.
    _TRACK_SIZE_PATTERNS = (
        r"(\d)\s*\"\s*(?:Vertical|Horizontal)\s+Track",
        r"\b(?:CH-)?[VH]T-\s*(\d)",
    )

    def _track_prep_track_size_from_name(self, name):
        """The track's size - "2" or "3" - or None if it does not say.

        None is not a default: nothing guesses between the two flag angles,
        because the one that does not fit is for other things. A track whose
        size cannot be read falls back to a flag angle that states no size at
        all, and failing that to the setting.
        """
        for pattern in self._TRACK_SIZE_PATTERNS:
            hit = re.search(pattern, name or "", re.I)

            if hit and hit.group(1) in TRACK_PREP_FLAG_BY_TRACK_SIZE:
                return hit.group(1)

        return None

    def _track_prep_configured_part(self, key):
        """The product named in the settings for this role, or an empty set."""
        ref = self.env["ir.config_parameter"].sudo().get_param(
            "spring_engineering.track_prep_%s_product_id" % key
        )

        if not ref:
            return self.env["product.product"]

        try:
            return self.env["product.product"].sudo().browse(int(ref)).exists()
        except (TypeError, ValueError):
            return self.env["product.product"]

    def _track_prep_track_size(self, product):
        """"2", "3" or None for a track product - its Track Size first.

        SINCE 2" AND 3" ARE ONE PRODUCT (owner, 2026-11-28) the size is a
        variant value, and the name no longer leads with it: the display name
        reads 'Vertical Track (3", Black, ...)'. The value is asked first; the
        name and the part number (CH-VT-3") are still read after, for the
        archived products old orders point at.
        """
        if product:
            size = product._aa_chosen_track_size()
            if size:
                return size

        return self._track_prep_track_size_from_name(
            product.display_name if product else "")

    def _track_prep_flag_product(self, line):
        """The flag angle matching a cart line's track - finish AND size."""
        return self._track_prep_flag_for_colour(
            self._track_prep_colour(line),
            self._track_prep_track_size(line.product_id),
        )

    def _track_prep_flag_states_a_size(self, text, colour):
        """Does this flag angle say what size it is?

        The question is asked so that a catalogue which does not state a size -
        "Flag Angle - Black" - keeps being matched, while one that states the
        WRONG size is refused rather than substituted. Take the words every
        flag angle has out of the name, take the finish out, and see whether a
        measurement is left.
        """
        rest = re.sub(r"\bflag\b|\bangles?\b", "", text or "", flags=re.I)

        if colour:
            rest = re.sub(r"\b%s\b" % re.escape(colour), "", rest, flags=re.I)

        return bool(re.search(r"\d", rest))

    def _track_prep_flag_for_colour(self, colour, track_size=None):
        """The flag angle in the track's own finish AND of its own size.

        Looked up BY NAME rather than configured, because the right one depends
        on the track rather than on a setting: its finish has to match, and so
        does its size - a 2" track takes the 5.9", a 3" track the 6-3/8"
        (owner, 2026-10-22). The setting stays as a fallback for a track these
        products do not cover.

        `track_size` of None means the track did not say. Nothing guesses
        between the two sizes in that case, because the one that does not fit
        is for other things.
        """
        if colour:
            Product = self.env["product.product"].sudo()
            exact = Product.search(
                [("name", "=ilike", "Flag Angle %s" % colour)], limit=1
            )

            if exact:
                return exact

            # SAME TOLERANCE AS THE BRACKETS, for the same reason: a flag angle
            # that is not found takes the whole preparation down with it, so
            # "Flag Angle - Black" costing the customer every bracket on the
            # order is not a trade the strict lookup was ever worth making.
            #
            # AND THE SAME READING: the finish moved off the name and onto the
            # variant when the two flag angle sizes became one product, so this
            # reads the name with the chosen values on the end.
            candidates = Product.browse()

            for product in Product.search([("name", "ilike", "flag")]):
                name = product._aa_choice_text()

                if re.search(r"\bangle\b", name, re.I) \
                        and re.search(r"\b%s\b" % re.escape(colour), name, re.I):
                    candidates |= product

            # THE 5.9" ONE, AND ONLY THAT ONE (owner, 2026-10-22: "every track
            # takes 5.9" currently, that other size is for other things").
            #
            # It had been getting that answer by alphabet - the old lookup
            # ordered by name and 5.9 sorts before 6-3/8 - which was right
            # entirely by luck. Asking for the size by name instead means
            # reordering the attribute's values, or adding a third size to the
            # catalogue, cannot quietly change which part a customer is sent.
            wanted = TRACK_PREP_FLAG_BY_TRACK_SIZE.get(track_size or "")

            if wanted:
                sized = candidates.filtered(
                    lambda p: re.search(wanted[0], p._aa_choice_text()))

                if sized:
                    return sized._aa_pick_stable()

            # A FLAG ANGLE THAT NAMES NO SIZE IS STILL A FLAG ANGLE. The
            # tolerance this lookup has always had is for spellings - "Flag
            # Angle - Black", "FLAG ANGLE BLACK", "Black Flag Angle" - and a
            # catalogue that does not state a size is not stating the wrong
            # one. Refusing those would have been a regression, and it is
            # what the first draft of this rule did.
            unsized = candidates.filtered(
                lambda p: not self._track_prep_flag_states_a_size(
                    p._aa_choice_text(), colour))

            if unsized:
                return unsized._aa_pick_stable()

            # WHAT IS LEFT STATES A SIZE THAT IS NOT THIS TRACK'S, and that is
            # the one thing not to send - a 5.9" angle on a 3" track does not
            # fit. Fall through to the setting, and if that is empty the
            # preparation refuses itself and tells the customer to call. An
            # order finished by hand beats a part that bolts to nothing.
        return self._track_prep_configured_part("flag")

    # --- keeping the parts in step with the track -----------------------------

    def _track_prep_requirements(self, product, qty=1.0):
        """({role: (part, quantity)}, warning): what preparing this track needs.

        ONE PLACE WORKS IT OUT, so the price the shop page shows and the lines
        the cart books cannot disagree. The cart calls this to create the
        lines; product_template calls it to price the Prepared option before
        anything is in a cart.

        A warning means nothing is added - every part or none, because a
        prepared track missing its brackets is not a thing the owner sells.
        """
        height_feet = self._track_prep_height_from_name(
            product.display_name or "")

        if not height_feet:
            return {}, _(
                "We could not read the door height from “%s”, so the jamb"
                " brackets and flag angle were not added. Please call us and we"
                " will prepare it for you.",
                product.display_name,
            )

        colour = self._track_prep_colour_from_name(product.display_name or "")
        track_size = self._track_prep_track_size(product)

        if not colour:
            return {}, _(
                "We could not tell what finish “%s” is, so the flag angle was"
                " not added - it has to match the track. Please call us and we"
                " will prepare it for you.",
                product.display_name,
            )

        mix = self._track_prep_bracket_mix(height_feet)

        if not mix:
            return {}, _(
                "A %s ft door is outside the sizes we prepare tracks for, so"
                " the parts were not added. Please call us and we will prepare"
                " it for you.",
                ("%g" % height_feet),
            )

        wanted = {
            "flag": (
                self._track_prep_flag_for_colour(colour, track_size),
                self.FLAG_ANGLES_PER_TRACK * qty,
            ),
        }

        for size, count in mix.items():
            wanted["jamb_%s" % size] = (
                self._track_prep_bracket_product(size, colour),
                count * qty,
            )

        missing = [k for k, (p, _q) in wanted.items() if not p]

        if missing:
            # NAME WHAT IS MISSING, THE WAY THE OWNER NAMES IT. The first
            # version of this said "the parts are not configured yet", which
            # sent someone looking for a setting that does not exist. The
            # second named the catalogue PART NUMBERS - better, but they were
            # the numbers from a module the live site does not have, so the
            # message listed three codes that exist nowhere. A product name is
            # something that can actually be searched for in the back end.
            wants = ", ".join(sorted(
                self._track_prep_bracket_name(key.replace("jamb_", ""), colour)
                if key.startswith("jamb_")
                else self._track_prep_flag_name(colour, track_size)
                for key in missing
            ))

            return {}, _(
                "We are missing a part needed to prepare this track (%s), so it"
                " was not added. Please call us and we will prepare it for you.",
                wants,
            )

        return wanted, None

    def _track_prep_sync(self, line):
        """Create, update or remove the parts belonging to one track line."""
        self.ensure_one()

        existing = self.order_line.filtered(lambda l: l.track_prep_parent_id == line)

        if not line.exists() or not self._track_prep_is_prepared(line):
            existing.unlink()
            return None

        wanted, warning = self._track_prep_requirements(
            line.product_id, line.product_uom_qty)

        if warning:
            existing.unlink()

            return warning

        for role, (product, qty) in wanted.items():
            part = existing.filtered(lambda l: l.track_prep_role == role)[:1]

            if part:
                if part.product_uom_qty != qty:
                    part.product_uom_qty = qty
                continue

            self.env["sale.order.line"].create({
                "order_id": self.id,
                "product_id": product.id,
                "product_uom_qty": qty,
                "track_prep_parent_id": line.id,
                "track_prep_role": role,
            })

        # Anything linked to this track that is no longer one of the two roles -
        # left over from an earlier version of this rule - goes.
        existing.filtered(lambda l: l.track_prep_role not in wanted).unlink()

        return None

    # --- hooks ----------------------------------------------------------------

    # --- how much of one thing a cart may hold --------------------------------

    def _aa_quantity_limit(self):
        """The most of one product this website will take, 0 for no limit."""
        self.ensure_one()

        return self.website_id.aa_maximum_line_quantity or 0

    def _aa_bounded_quantity(self, wanted):
        """A quantity the shop can actually sell, and why it was changed.

        THE BOX ON THE PRODUCT PAGE IS A TEXT FIELD. Odoo renders it as
        <input type="text" data-min="1">, and data-min is a hint its own
        script reads - not a rule any browser keeps. So what reaches here is
        whatever was typed: a thousand thousand, minus one, or nothing that is
        a number at all. The page can be tidied up and should be, but the page
        is not where this can be settled: anybody can post to the route
        without it.

        Returns the quantity to use and a note for the customer, which is
        empty when nothing was changed.
        """
        self.ensure_one()

        try:
            quantity = float(wanted)
        except (TypeError, ValueError):
            quantity = float("nan")

        if not math.isfinite(quantity):
            return 1.0, _(
                "That is not a number we can order, so we put one in the cart."
            )

        if quantity < 1:
            return 1.0, _(
                "An order cannot hold less than one of something, so we put"
                " one in the cart."
            )

        limit = self._aa_quantity_limit()

        if limit and quantity > limit:
            return float(limit), _(
                "We can take up to %(limit)s of any one item in an order, so"
                " that is what was added. Please call us if you need more.",
                limit=limit,
            )

        return quantity, ""

    def _verify_updated_quantity(self, order_line, product_id, new_qty, uom_id,
                                 **kwargs):
        """Odoo's own hook for exactly this, used by BOTH ways in.

        The add route and the cart's own quantity box both come through here,
        so the rule is written once and there is no second door. Odoo skips
        this entirely for a quantity of zero or less on an UPDATE, which is
        how a line is removed - so nothing here can stop a customer emptying
        their cart.
        """
        new_qty, warning = super()._verify_updated_quantity(
            order_line, product_id, new_qty, uom_id, **kwargs)
        quantity, note = self._aa_bounded_quantity(new_qty)

        return quantity, "\n".join(filter(None, [warning, note]))

    def _cart_find_product_line(self, *args, **kwargs):
        """A PART THE SYNC OWNS IS NOT THE CUSTOMER'S LINE.

        Odoo adds to the cart by looking for a line that already holds the
        product and, if it finds one, updating THAT line instead of making a
        new one. A prepared vertical track brings its own jamb brackets, so a
        customer who then bought loose brackets of the same size was handed
        the track's line - which this module refuses to let anybody edit
        directly, because a prepared track with the wrong number of brackets
        is not a thing the owner sells.

        That refusal answers in the shape the cart page reads, and the add
        route wanted another, so the page died on a KeyError before the
        customer could be told anything at all.

        Two wrongs, and this is the one that matters: the customer asked for
        brackets of their own and there was never a reason to touch the
        track's. Lines the sync owns - every part with a role: bracket, flag
        angle, stud or nut - are kept out of the search, so an add makes the
        customer a line of their own and the sync keeps its hands on its own.
        """
        lines = super()._cart_find_product_line(*args, **kwargs)

        return lines.filtered(lambda line: not line.track_prep_role)

    def _cart_add(self, product_id, quantity=1.0, *, uom_id=None, **kwargs):
        """Add a track, then add what preparing it needs."""
        # BOUNDED BEFORE super(), not only inside the hook. Odoo adds to an
        # EXISTING line by asking for "what it holds plus what you asked for",
        # and it does that arithmetic before the hook sees anything: adding
        # minus one of something already in the cart came to zero, and zero
        # means remove. A customer typing -1 deleted the line instead.
        quantity, note = self._aa_bounded_quantity(quantity)
        result = super()._cart_add(product_id, quantity, uom_id=uom_id, **kwargs)

        if note:
            result["warning"] = "\n".join(
                filter(None, [result.get("warning"), note]))
        line = self.env["sale.order.line"].browse(result.get("line_id"))

        if line.exists():
            warning = self._track_prep_sync(line)

            if warning:
                result["warning"] = "\n".join(filter(None, [result.get("warning"), warning]))

        # AFTER the track's own parts, because those parts are brackets and
        # the fasteners are counted from them.
        warning = self._fastener_sync()

        if warning:
            result["warning"] = "\n".join(filter(None, [result.get("warning"), warning]))

        return result

    def _cart_update_line_quantity(self, line_id, quantity, **kwargs):
        """Follow the track's quantity, and never let a part be edited alone.

        A customer who sets the track to 3 gets three doors' worth of brackets.
        A customer who edits the BRACKET line directly is redirected to the
        track, because a prepared track with the wrong number of brackets is
        not a thing the owner sells - and silently accepting the edit would
        ship exactly that.
        """
        line = self.env["sale.order.line"].browse(line_id)

        # A FASTENER IS NOT OPTIONAL, so it is not editable on its own either.
        # The cart owes one per bracket; changing that number by hand would
        # ship brackets nobody can fit.
        if line.exists() and line.track_prep_role in self.FASTENER_ROLES:
            self._fastener_sync()

            return self._fastener_answer(line_id, line)

        if line.exists() and line.track_prep_parent_id:
            parent = line.track_prep_parent_id

            if quantity <= 0:
                # Removing a part means the track is no longer prepared.
                result = super()._cart_update_line_quantity(parent.id, 0, **kwargs)
            else:
                self._track_prep_sync(parent)
                result = self._fastener_answer(line_id, line)

            # EVERY WAY OUT OF THIS METHOD COUNTS THE BRACKETS AGAIN. These two
            # returned without doing so, and that is what left a cart holding
            # nothing but studs and nuts: taking a prepared track away by
            # removing one of ITS OWN parts goes down this branch, the track
            # and its brackets went, and the fasteners stayed behind with the
            # quantity the brackets used to have.
            self._fastener_sync()

            return result

        result = super()._cart_update_line_quantity(line_id, quantity, **kwargs)

        if line.exists():
            self._track_prep_sync(line)

        self._fastener_sync()

        return result

    def _fastener_answer(self, line_id, line):
        """What to tell the page about a line the sync may have just removed.

        READ AFTER THE SYNC, NOT BEFORE. Asking a deleted record for its
        quantity is what produced "Missing Record. Record does not exist or has
        been deleted" when somebody pressed Remove on the last stud in a cart
        with no brackets left: the rule quite correctly took the line away, and
        then this went looking for it.
        """
        line = line.exists()

        # THE WHOLE SHAPE, NOT THE TWO KEYS THE CART PAGE READS. Odoo's add
        # route reads added_qty off whatever comes back, because an add whose
        # product is already in the cart is served by the UPDATE method - so a
        # short answer here is not a smaller answer, it is a crash on a page
        # that was only trying to put a bracket in a basket.
        return {
            "added_qty": 0,
            "line_id": line_id,
            "quantity": line.product_uom_qty if line else 0,
            "warning": "",
        }

    # --- what every jamb bracket is fitted with -------------------------------
    #
    # A BRACKET DOES NOT GO ON THE DOOR BY ITSELF. Each one takes a knurled
    # stud and a flange nut, so the cart owes one of each per bracket - four
    # brackets, four studs, four nuts.
    #
    # WRITTEN AS A RULE ABOUT THE CART, not as a step in the two places a
    # bracket can arrive. It can come from the shop, bought on its own, or
    # from a prepared track, which adds a graduated mix of sizes by itself -
    # and the quantity of either can change afterwards. Counting what the cart
    # holds and making the fasteners match is one rule that cannot disagree
    # with itself; a step bolted onto each path is two rules that can.
    FASTENER_ROLES = FASTENER_ROLES

    # THE OWNER'S OWN SPELLINGS FIRST - "1/4 X 3/4 KNURLEL STUD 18-8" and
    # "Flage Nuts 1/4 20" - then a tolerant read, because a name typed twice is
    # a name typed differently. The patterns allow the spelling with the n and
    # the one without, which is the difference between flange and flage.
    FASTENER_NAMES = {
        "stud": "1/4 X 3/4 KNURLEL STUD 18-8",
        "nut": "Flage Nuts 1/4 20",
        "lag": "Lag Screws",
        "bolt": "Track/Hanger Bolt/Nut",
    }
    FASTENER_PATTERNS = {
        "stud": (r"\bstud\b", r"knurl"),
        "nut": (r"\bnuts?\b", r"\bflan?ge\b"),
        # \blag\b, NOT "lag": the catalogue is full of FLAG angles, and a
        # loose search for those three letters finds every one of them.
        "lag": (r"\blag\b", r"\bscrews?\b"),
        # HANGER as well as BOLT. The catalogue has a hex LAG bolt in it, so
        # reading for "bolt" alone would hand the bearing plates the wrong
        # fixing - and the slashes in "Track/Hanger Bolt/Nut" are word breaks
        # to a regex, so each word still stands on its own.
        "bolt": (r"\bhanger\b", r"\bbolts?\b"),
    }
    FASTENER_LABELS = {
        "stud": "knurled stud", "nut": "flange nut", "lag": "lag screw",
        "bolt": "track/hanger bolt and nut"}
    # What to pull out of the catalogue before reading names closely. It used
    # to be "/4", which every stud and nut name happens to contain and no lag
    # screw need, so the search looked straight past them.
    FASTENER_SEARCH = {
        "stud": "stud", "nut": "nut", "lag": "lag", "bolt": "bolt"}

    # WHAT EACH PART BRINGS WITH IT, per one of them ordered.
    #
    # Stated by the owner, 2026-10-16. A table rather than four rules,
    # because they are the same rule: something that cannot be fitted with
    # what is in the box, and a cart that has to say so before it is paid
    # for.
    #
    # A line of a product sold as a PAIR counts as one, on the owner's
    # instruction - two lag screws for the line, not two for each plate in
    # it.
    FASTENER_RECIPES = {
        "jamb": {"stud": 1, "nut": 1, "lag": 1},
        "flag": {"lag": 3, "stud": 4, "nut": 4},
        "bearing_plate": {"lag": 2, "bolt": 4},
        "spring_anchor": {"lag": 2},
    }

    def _fastener_host_kind(self, line):
        """Which recipe this line takes, if any.

        The flag angle is recognised by the ROLE the track preparation gave
        it as well as by its name, because the prepared track adds two of
        them itself and they are the same part either way.
        """
        if self._fastener_is_bracket(line):
            return "jamb"

        if line.track_prep_role == "flag":
            return "flag"

        name = line.product_id.display_name or ""

        def says(*words):
            return all(re.search(w, name, re.I) for w in words)

        if says(r"\bflag\b", r"\bangle\b"):
            return "flag"

        if says(r"\bbearing\b", r"\bplate\b"):
            return "bearing_plate"

        if says(r"\bspring\b", r"\banchor\b"):
            return "spring_anchor"

        return None

    def _fastener_host_recipe(self, line):
        """How many of each companion this line owes, or an empty dict."""
        if line.track_prep_role in self.FASTENER_ROLES:
            # A companion is never a host. Nothing in the table matches one
            # today, and a lag screw that bred lag screws would not stop.
            return {}

        return self.FASTENER_RECIPES.get(self._fastener_host_kind(line), {})

    def _fastener_is_bracket(self, line):
        """Is this cart line a jamb bracket, however it got here?"""
        product = line.product_id

        if not product:
            return False

        if product.default_code and product.default_code in self.BRACKET_CODES.values():
            return True

        name = product.display_name or ""

        return bool(
            re.search(r"\bjamb\b", name, re.I)
            and re.search(r"\bbracket\b", name, re.I)
        )

    def _fastener_product(self, role):
        """The stud or the nut, found the way the brackets are found."""
        Product = self.env["product.product"].sudo()
        exact = Product.search(
            [("name", "=ilike", self.FASTENER_NAMES[role])], limit=1)

        if exact:
            return exact

        first, second = self.FASTENER_PATTERNS[role]
        search = self.FASTENER_SEARCH[role]

        for product in Product.search([("name", "ilike", search)], order="name"):
            name = product.name or ""

            if re.search(first, name, re.I) and re.search(second, name, re.I):
                return product

        # The same settings fallback the flag angle has, for a catalogue that
        # names these something this cannot read.
        return self._track_prep_configured_part(role)

    def _fastener_count_in_the_header(self):
        """Tell the navbar what the cart now holds.

        THE BADGE IS A SESSION VALUE, NOT A QUERY. website_sale caches
        cart_quantity in the session - _verify_cart_after_update writes it, and
        a page rendered afterwards reads it rather than counting the lines - so
        changing lines underneath it leaves the number stale. That is why the
        header kept saying 24 over an empty cart until something else was
        added: the next add wrote the figure again.

        This runs after the fasteners have moved, which is after the update
        that triggered it has already written its own.
        """
        if request:
            request.session["website_sale_cart_quantity"] = self.cart_quantity

    def _fastener_sync(self):
        """What each part brings with it, hung underneath that part.

        FOUR THINGS NOW TAKE COMPANIONS, not one - see FASTENER_RECIPES - so
        this counts what the cart holds against that table rather than
        knowing a rule about brackets. A flag angle is the interesting one:
        the prepared track adds two of them itself, and each one brings
        three lag screws, four studs and four nuts of its own.

        PER HOST LINE, not per cart. They used to be one stud line and one
        nut line counted across everything, which was simpler and wrong in two
        ways the owner asked about: the cart could not show them under the
        bracket they belong to, and a prepared track - which brings three
        bracket lines of different sizes - had no way to say which pair went
        with which. Hanging each pair off its own bracket also means the link
        deletes them: track_prep_parent_id cascades, so taking a bracket out
        takes its fasteners with it.
        """
        self.ensure_one()
        recipes = {}

        for line in self.order_line:
            recipe = self._fastener_host_recipe(line)

            if recipe:
                recipes[line.id] = recipe

        changed = False

        # Anything pointing at a line that no longer takes it: a host that has
        # gone, a host that never was - which is what the cart-wide version
        # left behind - or a companion the host's recipe does not call for,
        # which is how a rule that changes cleans up after itself.
        orphans = self.order_line.filtered(
            lambda line: line.track_prep_role in self.FASTENER_ROLES
            and line.track_prep_role not in recipes.get(
                line.track_prep_parent_id.id, {}))

        if orphans:
            orphans.unlink()
            changed = True

        missing = []

        for host in self.order_line.browse(list(recipes)):
            for role, each in recipes[host.id].items():
                product = self._fastener_product(role)
                wanted = host.product_uom_qty * each
                line = host.aa_included_line_ids.filtered(
                    lambda l, role=role: l.track_prep_role == role)[:1]

                if not product:
                    # NAMED, NOT COUNTED. "A part is missing" sends somebody
                    # looking through a catalogue; the name can be searched
                    # for. Said once however many brackets are in the cart.
                    label = "%s (%s)" % (
                        self.FASTENER_LABELS[role], self.FASTENER_NAMES[role])


                    if label not in missing:
                        missing.append(label)

                    if line:
                        line.unlink()
                        changed = True

                    continue

                if line:
                    if line.product_uom_qty != wanted:
                        line.product_uom_qty = wanted
                        changed = True

                    continue

                self.env["sale.order.line"].create({
                    "order_id": self.id,
                    "product_id": product.id,
                    "product_uom_qty": wanted,
                    "track_prep_parent_id": host.id,
                    "track_prep_role": role,
                })
                changed = True

        if changed:
            self._fastener_count_in_the_header()

        if missing:
            return _(
                "We are missing a part that goes with something in your"
                " cart (%s), so it was not added. Please call us and we will"
                " send it with the rest.",
                ", ".join(missing),
            )

        return None
