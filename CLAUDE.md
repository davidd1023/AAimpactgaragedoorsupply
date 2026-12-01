# AA Impact Garage Door Supply — project facts

Standing decisions for this repository. These are the user's own statements about
how the business works, not inferences. **Read this before changing behaviour.**

## The spring calculator (`spring_engineering`)

### Only ONE Duplex spring ID is used: `3 3/4" inside 6"`

Stated by the owner, 2026-10-07: *"we are only using 3 3/4\" inside 6\" spring id,
please permanently remember that."*

This is why the dropdown offers that pair alone. Three others used to be listed and
**all three gave wrong answers**, because every one of the 8,464 reference readings
behind the model is for `3 3/4" inside 6"`:

| option | what the reference said | what we said |
|---|---|---|
| `2 5/8" inside 5 1/4"` | 0.2625/0.1875, 15" / 16" | 0.2625/0.1875, **17" / 18"** |
| `3 1/2" inside 5 1/2" (Raynor)` | **0.25/0.207**, 15" / 16" | 0.2625/0.1875, **17" / 18"** |
| `3 3/8" inside 5 7/8" (Overhead)` | never measured | aliased to 2 5/8 inside 5 1/4 |

Two inches of length and the wrong wire on the Raynor pair - and the aliases that
mapped Raynor and Overhead onto `2 5/8" inside 5 1/4"` were simply wrong, which the
reference showed by giving a different wire size for the same door.

**Do not re-add a pair to the dropdown without calibrating it first.** Calibrating
one took thousands of reference readings; see `spring_engineering/dev/README.md`.
Offering a size the model cannot compute is worse than not offering it.

### DUPLEX IS CALCULATED BUT NO LONGER SOLD (owner, 2026-10-28)

*"for duplex springs we will leave the option there for people who want to use
it, but customers will no longer be able to add duplex springs to the cart,
instead give them a message on the page that will say something like we do not
currently manufacture custom duplex springs. currently there is a message for
going under our available wire size, you can replace that with the duplex
message only for when duplex is selected."*

**THE CALCULATOR IS UNTOUCHED.** The option stays in the dropdown, the pair is
still worked out, the figures are still drawn - he asked for that in the same
breath, and somebody sizing a duplex they already own is exactly who the page
is for. What goes is the SALE.

**THE LOCK IS `UNBUILDABLE_ASSEMBLIES` IN `controllers/main.py`**, checked in
`quote_assembly` - not in the route, because the calculator's own Add to Cart
is not the only way in: the dealer Quick Order prices springs through the same
function, and a spring the shop cannot make it cannot make for a dealer
either. The dealer page shows it as a note against the line. It is a separate
tuple from `ASSEMBLIES`, which says what the code can WORK OUT, so turning
duplex back on is deleting one word.

The page's Contact Us button is the courtesy; the route is public and takes a
posted specification, so a hidden button stops nobody.

**THE MESSAGE REPLACES THE WIRE WARNING, it does not stack on it** - his
words. A duplex pair often lands on a wire we do not stock anyway, and two
reasons we cannot sell it is one more than anybody needs. `duplexNotMade`,
`showWireStockWarning` (which is `!duplexNotMade && unstockedWires.length`)
and `cannotBeSold` are the three getters; the template and the wire-stock
tests read those names.

**EVERY FIXTURE IN THE REPOSITORY QUOTED A DUPLEX**, because it was the
richest spec to write: `spring_engineering` test_add_to_cart (the default
`_spec()`), test_cart_cost, test_checkout_price, and `aa_shop_floor`
test_hardware_card. All now send a Single. Note `springs: 2` is TWO SPRINGS ON
THE DOOR - a left and a right - and `springsSpec` is the NEST; only the nest
is withdrawn.

**OLD DUPLEX ORDERS MUST STILL PRINT.** His database holds them and they are
still on the floor, so the Hardware card's outer/inner rows are still tested -
against an order built with the ban lifted by `patch.object`, which is now the
only way to make one.

**`test_bracket_fasteners` USED TO FAIL HERE AND NO LONGER DOES** - 5 failures
and 2 errors on a clean tree, for weeks, and it was never a fault in prepared
tracks at all. See *THE WHOLE REPOSITORY IS GREEN* below. `spring_engineering`
now runs **0 failed, 0 errors of 348**, so a red test in it means something.

### THE SHOP CARD AND THE PRODUCT PAGE SHOWED DIFFERENT PRICES (owner, 2026-10-28)

*"kit prices aren't matching, for example the aa-1200 hardware kit says 254.39
when you first see it on the shop page, but when you enter its product page it
says 293.97 on its default values."*

**ODOO'S OWN DOING, and two methods that were never asked the same question.**
The SHOP GRID calls `_get_sales_prices`, which prices the TEMPLATE -
`pricelist._compute_price_rule(template, 1)` - with NO COMBINATION, so not one
attribute extra is in it. The PRODUCT PAGE calls `_get_combination_info`,
which with no combination picks `_get_first_possible_combination()` and prices
THAT VARIANT. 293.97 - 254.39 = **39.58**, which is what his AA-1200's default
values add.

**IT IS NOT ONE KIT.** Since the merge of 2026-10-21 nearly every family here
is priced as "the product's price plus an extra per size", so the grid has
been under-stating hinges, shafts, brackets and the rest too. A kit only made
it visible by putting forty dollars between the two screens.

`spring_engineering/models/shop_grid_price.py` overrides `_get_sales_prices`
to ask `_get_combination_info` for the very answer the page will give.
**NOT BY ARITHMETIC**: the number Odoo worked out has already been through the
pricelist, the fiscal position and the tax display setting, and an extra is
none of those - on a tax-inclusive shop, adding it would land outside the tax.
It only runs where `_aa_has_priced_attributes()` is true, which is a field
read, so the rest of the catalogue pays nothing.

**THE PAGE IS THE ONE THAT IS RIGHT.** The card could have said "from $254.39"
instead, which is Odoo's reading of that number - but the first price the shop
shows should not be one the customer can never pay.

**`_get_sales_prices` CANNOT BE CALLED UNDER `MockRequest` either** - it reads
`request.pricelist` and immediately subscripts it, and the mock is not
subscriptable. Same trap as `_get_combination_info`. The tests FETCH both
pages, which is also where he read the two numbers.

**AND THE DEV DATABASE HAS A DEMO PRICELIST taking 10% off everything**, so no
absolute figure asserted there means anything. The fault is a DIFFERENCE
between two screens and that survives any pricelist, so the tests compare the
two rather than measuring either. Fixtures also need UNIQUE NAMES: the shop is
searched by name to get a grid of one card, and two fixtures called the same
thing put two cards there, the first answering for both.

### Only the three visible Single spring IDs are used

Stated earlier by the owner: *"we are not using all of the single spring id's only
the ones that are visible to the user"* - which is `2 5/8"`, `3 3/4"` and `5 1/4"`.
All three agree with the reference exactly on the case checked.

### 6" is priced as 5 1/4"

Stated by the owner: *"6\" is the same as 5 1/4\""* for cone pricing.

### THE CALCULATOR ON A SECOND PROJECT (`spring_calculator`, owner 2026-11-02)

*"i want to put the spring engineering custom module on another project"* -
another Odoo.sh project of his own, the CALCULATOR ONLY - and then the line
that decided the whole design: *"you can do what is neccesary, as long as it
doesnt affect the original spring engineering calculator in any way."*

**SO NOTHING WAS CARVED IN PLACE.** The obvious build - split the calculator
out of `spring_engineering` and have the old module depend on the new one -
would have moved `product_custom_spring`'s XML ID, which his live orders
point at and which `main.py` and `cart_cost.py` look up by name. That is a
migration on the page the business runs on, to no benefit for THIS project.
`tools/build_spring_calculator.py` READS the original and WRITES a second,
lighter module beside it. **`git status spring_engineering/` is empty**, which
is a promise a test can check rather than one somebody has to remember.

**IT IS GENERATED, NOT COPIED, AND THE REASON IS A COUNT**: 151 of the 288
commits to `spring_engineering` in the 90 days to 2026-11-02 touched the
engine (`spring_engineering.js`, `controllers/main.py`, `pricing.py`), the
most recent five days before. This is not finished code to fork and forget -
a hand copy is wrong within the fortnight and wrong SILENTLY. Same
arrangement as `tools/build_embed.py` and the door preview block, for the
same reason written down there.

**THE MODULE IS EIGHT FEATURES WEARING ONE NAME**, and only the first is the
calculator: catalogue merge (89 of HIS products, by name), track prep (nearly
all of `sale_order.py`), the wishlist heart, signup validation, reorder,
minimum order and quantity limits, the cart cost line, the grid price fix.
That is why the carved module can drop `website_sale_wishlist` and
`auth_signup` - neither was ever any part of the calculator.

**THEY MUST NEVER SHARE A DATABASE, AND THAT WAS MEASURED.** Both claim
`/spring-calculator` and `/custom-torsion-spring`, and with both installed on
this build the NEW one won - the page came back mounting
`spring_calculator.calculator`. So it was uninstalled again and the original
checked back (`spring_engineering.calculator`, HTTP 200, its products intact).
**It is deliberately left uninstalled here**; this repository is the SOURCE
for the second project, not a host for it. Everything else that would have
collided is renamed - Owl template, public component, client action, product
XML IDs - so the clash is one obvious thing rather than four subtle ones.

**THE CONFIG KEYS KEEP THE `spring_engineering.` PREFIX ON PURPOSE.** They
are internal identifiers nobody reads - the owner sees "Spring sell price per
pound" in Settings - and leaving them alone is what lets `pricing.py` and the
price-reading half of `main.py` copy across completely untouched. It also
means that if the two ever did share a database they would agree on the steel
rate instead of quietly quoting from two different ones.

**THE DRIFT ALARM IS `--check`, AND IT NEEDS NO DATABASE.**
`python3 tools/build_spring_calculator.py --check` exits 1 when the generated
module is stale; run it before pushing. The deeper proof is
`spring_calculator/tests/test_matches_the_original.py`, which runs eight
specifications through BOTH engines and compares the quotes - price,
description, turns, filler, and the refusals - and compares the 4,449-line
browser engine as TEXT after undoing the renames, because none of the Python
tests touch the JS where the sizing actually lives. Those tests SKIP where
`spring_engineering` is absent, which is the second project.

**A MODULE IS NOT INSTALLED BY MERGING** - the `aa_min_max` lesson applies
again and is in that module's README: Apps > Update Apps List > Install, once.

**THE BASELINE IS NOW ZERO**: `spring_engineering` runs **0 failed, 0 errors
of 348**. It was 5 failed and 2 errors when the carve was done, which is what
earlier entries quote as the proof the original is unharmed; that count is
history now and any failure is real.

#### WHAT IS PROVED, AND THE ONE THING THAT IS NOT

He asked straight out: *"so are you one hundred percent sure it will work on
the other project?"* - and the answer was no, so this is the list.

PROVED: the carved engine returns the IDENTICAL quote to the original over
eight specifications (both wire sizes, all three I.D.s, the 5 1/4" that adds
a filler, hi-lift, both cycle ratings, and the refusals); the 4,449-line
browser engine is byte-identical after undoing the renames; the module
installs clean; the four-name mount chain agrees and is present in the
**bundle the server actually serves**, not merely on disk; its two products
are self-contained, with no category, UoM or attribute to dangle; every
external reference in it resolves to `website.*`; all three dependencies are
stock Odoo. **AND IT MOUNTED IN A REAL BROWSER**, observed once before Chrome
stopped starting.

**NOT PROVED: AN INSTALL ON A DATABASE WITHOUT `spring_engineering`.** Every
test ran where the original was already installed, and this container is tied
to ONE database - a second cannot be created to try it on. The static sweep
above is what stands in for it, and it is strong, but it is not the same
thing. **The first install on the second project is the real test.**

**CHROME IS UNRELIABLE ON THIS HOST** - `RuntimeError: can't start new
thread` at load 21. `test_the_calculator_mounts_and_computes` SKIPS with that
reason rather than failing red, and it is worth running on the second project
where it will actually go: it drives the form (a weight and a drum, which is
what `resultsVisible` wants) and then asserts a figure appears.

**A BROWSER TEST THAT ASSERTED THE WRONG INITIAL STATE** is how that was
learnt: the first version waited for `.se-rowR-total` on page load, and the
calculator deliberately shows nothing until it has a drum and a weight,
because every result would otherwise read 0 or NaN. The test was wrong, not
the module - but it took a real browser to tell the difference.

**ODOO PARSES THE MODULE README THROUGH DOCUTILS** for the Apps description,
and a markdown table's `|---|---|` logs `Undefined substitution referenced:
"---"` on every single install. No tables in a module README.

## Pricing

### A 5 1/4" spring takes a plastic filler

Stated by the owner, 2026-10-08: one filler **per spring**, cut to that spring's
own length - *"a 4 foot spring would need 4 feet of filler"*. Quoted as $19.44 for
6 ft and $22.68 for 7 ft, which are both exactly **$3.24 a foot**, so the rate is
what is stored and the two quotes are the same price twice.

It is a separate product (`product_custom_filler`), **not published**, so it cannot
be bought on its own - it reaches a cart only when the calculator adds a spring
whose ID calls for one. The order line's quantity is FEET.

Charged at cost, with no markup, the same as the cones (owner, 2026-10-16).

### The steel rate is an ordinary setting

Editable in Website > Configuration > Settings like the markup and the labour
charge, but not secret - it is a commodity price. Default $1.46/lb, in
`spring_engineering/pricing.py`.

### How the pieces fit together (owner, 2026-10-16)

- The per-pound setting ("Spring sell price per pound", key
  `spring_engineering.steel_per_lb`) is the SALE price: the owner enters cost +
  labour (and his margin) per pound. It is NOT marked up.
- Cones and the plastic filler are added on top AT COST, with no markup.
  `_markup_factor()` returns 1; the "Cones & filler markup" setting was removed
  from Settings (the old `spring_engineering.markup_percent` row is ignored).
- There is no separate labour charge; `_labor_flat()` returns 0.
- No dealer margin on springs: `aa_dealer_orders` `_spring_factor()` returns None,
  so a spring costs every customer the same.
- Cone and filler COSTS live in `spring_engineering/pricing.py`, server side.

### Spring steel COSTS $0.81 a pound (owner, 2026-10-21)

A SECOND FIGURE, not a division of the sell rate. "Spring sell price per pound"
($1.46) has the winding labour and the margin inside it, so no arithmetic on it
can recover a cost. The cost is its own setting next to it in Website >
Configuration > Settings - "Spring steel cost per pound", key
`spring_engineering.steel_cost_per_lb`, default in `pricing.py` as
`STEEL_COST_PER_LB` - because steel moves and the owner changes it himself.

**Nothing a customer sees is priced from it.** Its only use is the staff-only
cost line on the cart (`sale.order._aa_cart_cost`), which costs a custom spring
the way the quote prices it: the same weights off the same stored
`spring_spec_json`, cones at the `pricing.py` cost, and this rate in place of
the sell rate. Left at nothing, a spring is reported as "no cost set" rather
than counted at the price of its cones alone - which would look like a costed
line and be out by a factor of ten.

### The cart's cost line is for employees only

`_aa_cart_cost()` returns None for anyone who is not an internal user, so a
customer renders the row as nothing at all. The `t-if` in
`views/cart_cost.xml` is the second lock, not the only one: that template is
reachable from the website editor and the cost of goods is not a number to
guard with an xpath. Keep the decision in Python.

### Hardware station

Each hardware kit line gets a "Pack hardware kit" MO (kit, color, panels, rollers,
drum, track, lift, door size, weight) and each prepared lift cable pair gets a
"Cut lift cables" MO (size, cut length = the pair's reel feet / 2, sleeve, thimble,
stop per cable). The station BoMs are NORMAL, template-level, with no components:
the delivery still explodes the kits' and cables' own phantom BoMs.

## Customer emails (`work_order_sheet`)

All four the customer can receive are in one file,
`work_order_sheet/data/customer_emails.xml` (owner, 2026-10-19: "review every
email the customer receives" should be one thing to read): the order
confirmation, the invoice, "ready to collect" and the cancellation. Two of the
four are **Odoo's own records re-written in place**, so they cannot be
abandoned - dropping the override brings Odoo's generic wall of table back
rather than silence. `_aa_own_customer_emails` clears the `noupdate` flag on
them, without which the bodies below do nothing at all.

### THE ORDER-CONFIRMED EMAIL IS NOT SENT FOR AN ORDER ALREADY PAID

Owner, 2026-10-27, having placed S00070: *"when making an order i got 2 emails
about the invoice ... i need you to make it so that email is no longer sent"* -
the invoice being the one to keep.

He is right that they duplicate. A website order is paid at checkout, so Odoo
confirms it and raises the invoice in the same breath, and the customer gets a
confirmation carrying the quotation PDF and an invoice carrying the invoice
PDF, moments apart.

**BUT IT IS NOT ONLY A WEBSITE EMAIL.** A dealer placing a Quick Order charged
to account gets it too, and that order raises NO invoice at the time - so for
a dealer it is the only acknowledgement until "ready to collect" days later.
Asked, the owner chose to stop it **only where the invoice follows**.

So `_send_order_confirmation_mail` in
`work_order_sheet/models/order_confirmation_email.py` asks **"has this order
already been paid"** - a transaction in `done` or `authorized` - and not "is
this the website". A dealer's on-account transaction sits at `pending` for
ever, and a back office order typed by hand has no transaction, so both keep
their confirmation. `super()` is still called, on a narrowed recordset, so
nothing else that hooks the method is lost.

### THE DEALER'S PO NUMBER IS ON THE WORK ORDER (owner, 2026-10-29)

*"in dealer quick order there is a po number that users can input, however
this number doesnt show up at all in the work order, can you fix that?"*

**NOTHING HAD TO BE CAPTURED.** The Quick Order already stores it in Odoo's
own `client_order_ref` on the sale order (`aa_dealer_orders/controllers.py`),
where it is **REQUIRED** - a dealer cannot submit without one. It was simply
never printed.

**THE SHEET IS A TRANSFER, NOT AN ORDER**, which is the whole reason it never
appeared: every field on the Work Order Sheet comes off `stock.picking`, and
the PO is two records away. `_work_order_po_number()` crosses that with
`_work_order_sale_order()`, which also finds the order of a transfer carrying
nothing but a Source Document - a route-made one has no `sale_id`.

It prints in THREE places: the cover, in the shop's own red because on a
counter full of paper it is the one number somebody is hunting for; **every
station page**, for the same reason the door's size is repeated, since the
sheet gets split up and handed out; and the **delivery confirmation**, which
is the form that goes back with the dealer and what he reconciles against.
One line each to remove.

An order with NO reference - a website order, or one typed in the back
office - prints nothing rather than an empty label, which would read as a
number somebody forgot to write down.

**`t-set` AT ARTICLE SCOPE, NOT INSIDE THE COVER.** The station pages are
SIBLINGS of the cover, so a `t-set` buried in one of them is in scope for the
others by luck rather than by rule; `po` is set beside `sections`, `door` and
`lines` where the template already sets the sheet-wide values.

**AND THEN ON THE SCREEN** - owner, an hour later: *"can you make the po
visible on the work order page"*.

`aa_po_number` on `stock.picking`, **STORED**, which is the whole point: a
method can SHOW a number but not FIND one, and finding is what this is for -
a dealer telephones about PO-44821 and nobody here knows which of ours that
is. It is on the FORM beside the Source Document (they are the same fact told
twice, his name for the order and ours), as a COLUMN on the Work Orders list,
and in the SEARCH box.

**THE COLUMN IS NOT `optional`**, the same call as the Dispatch pickup
column: `optional="show"` is shown only to somebody who has never touched
that list's column chooser, and he has touched this one - it already carries
Dispatched and the station badges.

**NO MIGRATION.** Odoo backfills a stored computed column when it adds it,
and that was PROVED rather than assumed: blank the column by hand, call
`env.add_to_compute(field, all_records)` - which is Odoo's own mechanism -
and the value comes back.

**ONE GAP, WRITTEN DOWN RATHER THAN PAPERED OVER**: a transfer carrying only
a Source Document is matched to its order BY NAME, and no `depends` can reach
back through a string, so changing the reference on such an order does not
follow until the transfer is touched. Every dealer order has a real
`sale_id`; this is the route-made case only.

#### AND TYPING IT IN THE SEARCH BOX FOUND NOTHING (owner, 2026-10-30)

*"when i try to seach a number by po number, it doesnt show the order in the
results of the search"* - with 1003 plainly in the PO Number column of one
screenshot and "No transfer found" in the next.

**PUTTING THE FIELD IN THE SEARCH VIEW WAS NOT ENOUGH, and that is the
lesson.** The box searches whatever its FIRST `<field>` is when you press
Enter, which here is Odoo's `name`, labelled *Transfer* - and `position=
"inside"` had put the PO LAST, below every filter. So "1003" went in as
`Transfer 1003`, matched nothing, and the option that would have worked sat
at the bottom of a dropdown nobody opens. **A field being searchABLE is not
the same as it being searchED.**

**SO THE PO JOINS THAT SAME FACET**, which is not a special case but the rule
Odoo already follows: that field searches `name` OR `origin`, because a
transfer is looked up by our number or by the order it came from. His PO is
the third name for the same thing - his name for it, and the one a dealer
says on the telephone. The label reads **Transfer / PO** so the facet
explains itself.

It is ALSO still its own field, now SECOND in the dropdown beside the W/O
number instead of last, for a PO that is just a number and could collide
with somebody else's Source Document.

**THE TESTS READ THE DOMAIN OUT OF THE RENDERED VIEW AND RUN IT**, rather
than asserting the field can be searched - which it always could, while the
box did nothing. One of them asserts `name` is still the first field, so the
day Odoo reorders its own search view this breaks loudly instead of quietly
going back to finding nothing.

### DISPATCHED FOR THE RECORD, WITHOUT USING ANY STOCK (owner, 2026-10-29)

He asked first whether it was possible - *"is there a way to mark an order as
sent without using up inventory?"* - and then for it, in the **Actions menu**
of the Dispatch list with thirty transfers ticked, carrying his own warning:
*"this is only for orders that used no actual inventory and is only to be
used for records or testing, not for real orders."*

**ODOO WILL NOT LET A TRANSFER BE DONE WHILE MOVING NOTHING**, and both
obvious ways round it were MEASURED before anything was written:

- **All quantities at nought** (with `skip_sanity_check`, which is a
  supported context key): `_action_done` CANCELS a zero-quantity move, so the
  transfer ends up **Cancelled**, not dispatched. Stock untouched, but it is
  not "sent".
- **Dispatching with an empty rack**: Odoo does not block at all - it takes
  the quant **negative** (-5 in the rehearsal). That is the opposite of what
  he asked for.

**SO EVERY LINE IS DELIVERED TO WHERE IT CAME FROM.** `line.location_dest_id
= line.location_id`, at the full quantity, through Odoo's own
`button_validate` - so the transfer is genuinely Done and the order genuinely
reads as delivered - and because the source and destination are the same
quant, the decrement and the increment are the same number. Measured: 45 on
hand before, 45 after, 50 in the building either way.

**THE CHATTER SAYS WHAT HAPPENED.** A transfer reading Done while the shelf
never moved is a lie unless somebody wrote it down, and whoever opens that
order in six months needs to know why its stock never went anywhere.

**STOCK MANAGERS ONLY** (`group_ids` on the server action). On a real order
this silently breaks the count of everything on it, which is what his own
warning says; the group makes the warning true.

**ONE AWKWARD TRANSFER DOES NOT ABANDON THE OTHER TWENTY-NINE** - he had
thirty selected. Each is tried on its own and the refusals are named back.

Two Odoo 19 details that each cost a load: **`ir.actions.server` has
`group_ids`, not `groups_id`** (the module would not install), and **a
`alert-heading` class inside an alert trips the view checker's accessibility
rule** - every `alert-*` class wants an alert role, which a heading cannot
carry.

### ONE CANCELLATION EMAIL PER ORDER, WHOEVER CANCELS IT

Owner, 2026-10-27: *"i need you to make it so the user gets an email when
their order is cancelled, specifically when it gets cancelled on
manufacturing, i dont want to send multiple emails if i also have to cancel it
again in the sales module or some other module that isn't manufacturing."*

So the rule is not "send from manufacturing" - it is **send once per order,
from whichever place gets there first**. `aa_cancel_email_sent` on sale.order
is the stamp, written the moment the mail goes, and every path asks the same
`_aa_send_cancellation_email()`. A flag rather than searching the chatter,
because a message that failed to send still leaves a message.

Three ways in, all in `work_order_sheet/models/order_cancelled_email.py`:
`sale.order._action_cancel` (Sales, and everything that is not a job), the
cancel-and-refund wizard, and `mrp.production.action_cancel` - which also
catches the Shop Floor, since cancelling a work order there settles its
station job through `action_cancel` too.

**AN ORDER IS NOT ONE JOB.** Confirming it raises a Springs job, a Pack
hardware kit job and a Cut lift cables job, and Odoo's route may add a
prepared track job. Asked whether the email should go on the first job
cancelled or the last, the owner chose **when nothing is left being made**. A
job already DONE does not count as nothing: something was built, so that case
stays quiet and is left to a Sales cancellation.

Jobs DELETED rather than cancelled send nothing - deletion is cleanup, and the
Shop-floor cleanup screen deletes jobs whose order has gone, where there is
nobody to email.

**THE WIZARD HOLDS THE EMAIL BACK.** It cancels the shop floor jobs FIRST and
refunds afterwards, so without `aa_hold_cancel_email` on its first three steps
the "$X refunded" email would go out before the refund had been attempted, and
be a promise if it then failed.

**Orders already cancelled were stamped by the 19.0.1.40.0 migration.** His
database has orders cancelled weeks ago whose jobs still stand open, and the
first use of the cleanup screen after this deployed would otherwise have told
a dozen customers that a September order is cancelled.

## Shop add-ons under a kit or a spring (`aa_shop_addons`)

Owner, 2026-10-27: *"On every kit and spring page, show the matching add-ons
(cones, cables, tracks, trims) below the product. Done when: each kit shows
its correct add-ons."*

**WHAT MAKES ONE CORRECT IS HIS CALL, NOT A RULE.** A kit knows its series and
its panel count and nothing else; what picks one cable out of twelve is the
door height and the drum, and what picks one track is the height, the track
size and the colour. Asked whether to guess, show the families, or choose
himself, he chose to choose - so the list is **Odoo's own Alternative
Products field** on each of the twelve kits. Right by definition.

**IT IS ON THE SALES TAB UNDER "UPSELL & CROSS-SELL"**, and it is hidden
entirely unless the product has `sale_ok` ticked. I first wrote "Sales tab >
eCommerce", which is not a section that exists, and he went looking for it on
Prod and could not find it. The field is ODOO'S OWN and has always been there -
nothing of ours has to be deployed before he can fill it in.

**ONE BOX IN THAT GROUP, NOT THREE** (owner, 2026-10-27: *"we only want the
alternative products choice, you can get rid of the other two, that being
optional products and accesory products"*). This first used Accessory
Products; Alternative is the better fit anyway, because Odoo's own help for it
says those products "show up on the product page", which is where these go -
Accessory feeds the CART and Optional feeds a QUOTATION. The other two are
HIDDEN, not deleted, by `views/product_views.xml`; whatever is in them still
works for anything that reads it. Alternative Products is also a Many2many of
TEMPLATES rather than variants, so one entry covers a track with all twenty
combinations behind it.

### THEN HE ASKED FOR IT WITHOUT THE TYPING (owner, 2026-10-27)

*"could you automate a system that will recommend additional products the same
way that the alternative product thing works. this way i wont have to
individually go into every products page to seach which products i should
recommend alongside it."*

**HE HAD ALREADY ANSWERED IT, AT THE COUNTER, ALL YEAR.** "Which cable should
go with this kit" is an engineering question nothing here can answer - that is
still true and is why there is no rule. But **"which cable do people who buy
this kit buy" is a COUNTING question**, and the answer is in `sale_order_line`.
So `aa.addon.suggestion` counts, every night, the products that appear on the
SAME orders as each kit and the spring. Nothing is guessed: it cannot
recommend something nobody has bought alongside, which is exactly why it can
be trusted with a page nobody has reviewed.

**THREE TIERS, IN THIS ORDER**: what HE picked (unchanged, still right by
definition), then what his ORDERS say, then the families. His pick is never
overruled by a count.

Four things the count refuses to be fooled by, each of which would otherwise
put a product on the website on the strength of nothing: a QUOTATION nobody
accepted (`sale` and `done` only), a CANCELLED order, TWO LINES of the same
product on one order (counted over DISTINCT orders, and over TEMPLATES, so two
lengths of one track count once - the common case since the merge), and a
DELIVERY CHARGE or down payment (services and anything unpublished are out,
which excludes the plastic filler by the rule that already makes it
unpublished).

### ONE POOL, NOT A HEADING PER FAMILY (owner, 2026-10-27)

*"i want the recommendations to be just one pool of products not multiple
categories, that way we dont show too many products in the recommendations."*

It was four headings with up to eight products under each, which on a kit page
is a second catalogue rather than a recommendation. Now it is ONE short row,
capped by the setting **"Add-ons to show"** (`aa_shop_addons.shown`, default 8
- two rows of four on a desktop), because "too many" is his judgement and not
a number for the code.

**THE FALLBACK POOL IS TAKEN IN TURNS ROUND THE FAMILIES**, and that is the
one place flattening four lists into one needs care: taken in sequence, a pool
of eight off his catalogue would be eight cones and nothing else, every cable
and track pushed off the end by whichever family happened to be listed first.

The families now do nothing but decide what is ELIGIBLE. A recommendation
fitting none of them is simply in the pool - his families were an answer about
cones, cables, tracks and trims, and his order book also knows about rollers
and hinges, which are the ones nobody would have gone looking for.

**THE CONES NOTE LOST ITS HEADING** and now sits under the section, shown only
when a cone is actually in the pool - asked by category OR BY NAME, because
his live catalogue has no Cones category at all and a warning that never
appears is worse than one that turns up beside a cone wrench.

**THE REVIEW SCREEN IS Website > Configuration > Recommended Add-ons**, every
pair with the number of his own orders behind it, grouped by product - one page
instead of twelve, which is the whole of what he asked for. "Orders before
recommending" is a SETTING (default 2, because one is an anecdote) with a
button beside it that counts again and opens the list, because a setting
nobody can try is a setting nobody touches.

Two things that cost a run each: **raw SQL must `flush_all()` first** (it reads
the database, not the ORM's pending writes - six tests failed on an order
confirmed a moment earlier), and **an unset `ir.config_parameter` reads as
`False`, where `int(False)` is a perfectly good 0** - which clamped to 1 and
made every coincidence a recommendation. The deploy's own log line said "at 1
orders or more".

The families are the LAST FALLBACK, found by website category name (`Cones`,
`Cables`, `Tracks`, `Trims`) with four settings under Website >
Configuration > Settings to point elsewhere. **The fallback is for an EMPTY
field, not an empty result**: a kit with one accessory set that happens to be
unpublished has still been got to, and falling back there would answer one
deliberate choice with every cable in the catalogue. A test holds that down,
because the first draft got it wrong.

**CONES ARE SHOWN ON THE SPRING PAGE WITH A WARNING.** The calculator prices
the cone set for the chosen I.D. into the spring itself, so a customer
configuring one is already buying cones. Asked whether to drop them: *"show
them but make it obvious that the cones are included so customers dont make
the mistake of buying when they dont need one."* So the spring carries the
note and a kit does not, where it would be a lie.

**THE WORDING IS HIS, WORD FOR WORD** (2026-10-28): *"Cones are already
included with your spring."* It is `CONES_INCLUDED` in
`models/product_template.py`; the tests compare against the constant rather
than quoting it, so changing the sentence again is one line and no test edit.

Templates are shown, not variants - a track is one product with twenty
combinations behind it since the merge, and twenty near-identical cards under
a kit is not a recommendation.

### HIS KITS ARE NOT `HK-` ANYTHING, AND THAT MADE IT ALL INVISIBLE

Owner, 2026-10-27: *"i dont see the recommended products under the kits, and
yes i did put the categories in the garage door add-ons in the settings."*

**His live catalogue has FOUR kits - `AA-1200`, `AA-1600`, `AA-1800` and
`AA-Custom` - in the WEBSITE category "Hardware Kits", and not one carries an
`HK-` part number.** This shipped looking for the twelve
`HK-<series>-<panels>P` products `garage_door_supply/hooks.py` creates, which
the shop does not sell. Nothing was read as a kit, every page drew nothing,
and no amount of setting the four family categories could have helped.

So a kit is now recognised by FOUR marks: the website category set in
Settings ("Hardware kits category", key
`aa_shop_addons.category_kits`), then the words *hardware kit* in the NAME, in
the product category or in any website category, then the `HK-` SKU last. **A
product that says "Hardware Kit" in its name is a hardware kit** - refusing to
read the name and demanding a part number was the mistake.

**THREE OF THE FOUR FAMILIES DO NOT EXIST ON HIS SITE.** The same crawl listed
his website categories: Drums, EBF, Hardware Kits, Hinges, Misc, Motors, Nuts
& Bolts, Rollers, Shafts, Springs, Tracks. Only *Tracks* matched - there is no
Cones, no Cables, no Trims. So the family lookup no longer insists on the
exact name: exact first, then the word (*Cables* finds *Lift Cables*), then
the singular (*Trims* finds *Trim Molding*), with the setting still the last
word. His cones and cables are presumably under Springs and Misc; tier 2 does
not care, because anything in no family goes under "Often bought with this".

**WEBSITE > CONFIGURATION > ADD-ONS CHECK answers "why do I not see them"** -
one line per product saying what its page will draw and where it came from.
It exists because answering that question once meant crawling the live site
with curl to find out what his products are actually called. **Read that
screen before theorising** about anything of this sort again - and remember
that his Prod catalogue is not what this repo's hooks create.

### SPRINGS SHOWED NOTHING, FOR TWO SEPARATE REASONS (owner, 2026-10-28)

*"recommended products only works with kits, springs doesnt currently show
anything in terms of recommendations, by the way this is specifically for
custom springs and the published items in the spring category."*

**ONE: THE CUSTOM SPRING IS NOT A SHOP PAGE.** It is configured on two
STANDALONE website pages - `/custom-torsion-spring` and `/spring-calculator`,
both calling `website.layout` directly - and the block was an inherit of
`website_sale.product`. No amount of recognising the product could have put a
block on a page that never renders the template carrying it. The block is now
a CALLABLE template, `aa_shop_addons.addons_block`, taking `aa_addons_product`,
and `views/spring_page_templates.xml` calls it into both pages. That is why
`aa_shop_addons` now depends on `spring_engineering`.

**AND THE CUSTOM SPRING PRODUCT IS NOT PUBLISHED**, deliberately, like the
plastic filler - so a VISITOR CANNOT READ IT and both pages answered **403**
the instant the block touched it. `_aa_custom_spring()` sudoes it once, and
the block sudoes what it calls. Only a test that FETCHES THE PAGE finds this;
the model-level tests all passed while the live pages were 403.

**TWO: A SPRING PAGE WAS ONE RECORD.** `_aa_addon_role()` returned "spring"
only for `product_custom_spring`, so the stock torsion spring pairs he
actually sells showed nothing. It is now the custom spring OR anything
published in the **Springs website category** (`aa_shop_addons.category_springs`,
default found by the name).

**BY CATEGORY AND NEVER BY NAME**, unlike kits: his catalogue carries a
"Spring Anchor Bracket" and a "3/8 x 1 1/2 Hex Tap Bolt (Spring Anchor Bolt)",
and a word match would have put spring add-ons on a bolt.

**HIS CONE SETS LIVE IN THE SPRINGS CATEGORY**, so they are spring pages too -
which is fine except for the cones note, and "already included with your
spring" under a cone set is untrue. `_aa_cones_note` therefore refuses to
fire on a product whose own name says cone.

**NOT IN `garage_door_supply`**, for the homepage reason below.

## The Custom Kit costs nothing, and must still be buyable (`aa_dealer_orders`)

Owner, 2026-10-27: *"there is a custom kit that should normally cost 0$ until
you start adding items, the problem is that the store doesnt detect that items
have been added to the kit so it still believes the price is zero, and when you
try to buy an item that costs 0$ it gives you a contact us button instead of an
add to cart button."*

**THE $0 IS DELIBERATE AND STAYS.** The parts carry the money, each on its own
line (owner, 2026-10-20), so the kit line is a HEADING - `custom_kit_data.xml`
says so - and a price on it would charge for the kit ON TOP of the parts.

What was wrong is ODOO'S ZERO-PRICE RULE. The website setting "Hide 'Add To
Cart' when price = 0" is a good rule and the shop keeps it; it just asks the
PRODUCT what it costs, and this product's honest answer is nothing.

**ODOO ENFORCES IT IN FIVE PLACES AND THEY SHARE NO HOOK**, all answered in
`custom_kit_zero_price.py`, keyed on the one `aa_custom_kit` boolean:
`_get_combination_info` (the Contact Us button), `_is_add_to_cart_allowed`
(the server's own refusal), `_website_show_quick_add` on BOTH the template and
the variant (the shop grid), `sale.order.line._check_validity` (raised while
adding) and **`sale.order._get_zero_priced_lines`, which blocks CHECKOUT**.
Finding four and missing the fifth would have been worse than finding none:
the customer gets further each time and still cannot pay.

Odoo's own exemption hook, `_get_product_types_allow_zero_price()`, is keyed on
`service_tracking` and only two of the five consult it, so it does not fit.

**`_get_combination_info` CANNOT BE CALLED UNDER `MockRequest`** - the mocked
pricelist comes back as a Mock and Odoo unpacks it two frames down
(`cannot unpack non-iterable Mock object`). Test it over HTTP instead, which
is the better test anyway. And **"Contact Us" appears in the site menu of
every page**, so a bare `assertNotIn` passes nothing: Odoo keeps both blocks
in the markup and hides one, so the assertion is `d-none` on
`#contact_us_wrapper`.

**The headline price follows the builder** (`showPrice` in `custom_kit.js`).
Display only - the cart is priced on the server from what the session
remembers - but a page saying $0.00 over a builder saying $236.91 is telling
the customer something untrue.

### AND AN EMPTY ONE CANNOT BE ADDED AT ALL (owner, 2026-10-28)

*"you shouldnt be able to add the custom kit to the cart when there is nothing
on it."*

**REFUSED IN THE CONTROLLER, BEFORE `super()`** - `add_to_cart` reads the
chosen parts (from the cart request, or the session where the page left them)
and raises if there are none, so Odoo never writes the line. Checking
afterwards would mean deleting a line the customer had just been told was
added. `_aa_custom_kit_picked()` is the single answer both the guard and the
packing read, because two readings of "empty" a moment apart is how a kit gets
in that the guard thought had parts.

**AND THE EXCUSE AT CHECKOUT IS NOW CONDITIONAL.** `_get_zero_priced_lines`
excuses a kit line only while `linked_line_ids` is non-empty - the whole
reason it may cost nothing is that the money is on the lines hanging off it,
so nothing hanging off it is a zero-priced line like any other. That also
catches what the controller cannot: a customer who DELETES every part out of
the cart and leaves the kit behind.

`_check_validity` stays permissive for the kit and must: it runs as the kit
line is written and the parts are hung off it a moment AFTER, so asking for
them there would refuse every kit, full ones included.

The button is disabled while the kit is empty, with the reason on it - a
courtesy, not the lock.

**A TEST ASSERTED THE OPPOSITE.** `test_an_empty_kit_adds_nothing_but_itself`
held that an empty kit still put its own line in the cart. That was never a
decision - only what the code happened to do, because the parts were added
after the line and an empty list added none. Rewritten, not deleted.

### THE X ON THE TAX-EXEMPT PAGE THREW A JAVASCRIPT ERROR (owner, 2026-10-28)

*"when trying to click the x on the top of the tax exempt dealer status page
i got this error ... Cannot read properties of null (reading
'defaultPrevented')"*

**`portal.portal_back_in_edit_mode` IS NOT A BANNER, IT IS THE CONTENTS OF
ONE** - a line of text plus a bare `btn-close` carrying
`data-bs-dismiss="alert"`. Called on its own, as `resale_templates.xml` did,
that button has no `.alert` above it: Bootstrap's `Alert.close()` looks for
the element it is meant to dismiss, finds null, and reads `defaultPrevented`
off it. **Every caller in Odoo's own code sets it as
`o_portal_fullwidth_alert`**, which the portal layout wraps in `alert
alert-info alert-dismissible` - that is the alert the X is for.

**AND IT WAS SHOWN TO EVERY PORTAL USER**, because ours carried no `groups`
while all of Odoo's do. A dealer reading their own certificate page was told
they were looking at a "preview of the customer portal" and offered a way
back into a back office they cannot open. It is `base.group_user` now.

The link went to GENERAL SETTINGS, which has nothing to do with the page; it
goes to the contact record, where the certificate is actually approved or
rejected. `/my/...` means the SIGNED-IN USER'S own partner - a member of
staff opening that page sees their own certificate page, not a dealer's.

A test asserts the shape the browser trips over: **any
`data-bs-dismiss="alert"` with no `.alert` ancestor**, read out of the
rendered page with lxml.

### SCAN THE QR TO DISPATCH (owner, 2026-10-28)

*"At pickup, the team scans the box sticker with a phone or tablet. Odoo opens
that order, checks every station is done and the invoice is paid, and marks it
Dispatched in one tap. the qr should be on one of the form that is printed out
at dispatch."*

**THE ACTION ALREADY EXISTED.** `action_aa_dispatched` has been the one button
since 2026-10-19. What is new is a way to reach it from a phone and two checks
worth making while somebody is holding the box.

Three things he decided when asked, each of which changed the build:

- **UNPAID BLOCKS, with no override** - the button is dead and says why.
  Checked again in the route, not only on the page that drew the button: a
  page can be open since this morning and a form can be posted to directly.
- **AN OPEN STATION ONLY WARNS** and can be gone past with a second tap,
  because a foreman can see the box is packed and the system is sometimes
  behind the shop.
- **A DEALER ON ACCOUNT PASSES THE PAYMENT CHECK**, saying ON ACCOUNT rather
  than UNPAID. A Quick Order raises no invoice at the time, so the rule would
  otherwise have blocked every dealer collection there is. Read through
  `_fields` because `aa_order_on_account` belongs to `aa_dealer_orders`.
- **THE QR GOES ON THE STICKER** - owner, 2026-10-28, correcting the form
  answer he gave an hour earlier: *"actually the qr code is supposed to be on
  the sticker."* The box sticker ALREADY had a QR and it already opened the
  "what is in this box" page, so **nothing new is printed on a 1 1/4 inch
  label**: that same page now also draws a Dispatch panel. ONE CODE, TWO
  AUDIENCES - a second QR would be two codes a phone has to choose between,
  and every sticker already on a shelf would be the wrong one.
  **THE PANEL IS NOT PUBLIC even though the page is**: it is drawn only for
  `stock.group_stock_user`, and `/box/<id>/<token>/dispatch` checks again
  rather than trusting that a button was ever shown. A fitter on a ladder
  scanning the same code still sees only the door's figures.
  A box belongs to a JOB and the button belongs to a TRANSFER, so
  `_aa_dispatch_picking()` joins them through the sale order and takes the
  OUTGOING one still to go out - a part-delivered order has a done transfer
  and a backorder, and the backorder is what somebody is standing there for.
- **THE QR IS ALSO ON BOTH PRINTED FORMS**, kept deliberately: a sticker only
  exists for a HARDWARE KIT job, so a spring-only order has no sticker at all
  and the Work Order Sheet is the only thing to scan. One line to remove from
  `report/dispatch_qr.xml` if he ever wants the forms bare.

**DOES IT DO WHAT HE ASKED? Checked clause by clause, 2026-10-28**, when he
asked exactly that - and two gaps came out of the asking, both the same
mistake as the 404:

- *"the team scans ... with a phone or tablet"* - A SHARED TABLET signs in
  once and keeps the panel; A PHONE OUT OF A POCKET never has, and drew the
  door's figures with NO SIGN THAT DISPATCH EXISTED. Nobody signs in for a
  button they have never seen. One discreet line now - "Staff: sign in to
  dispatch this order" - returning to that same sticker, shown to the PUBLIC
  only, because a dealer or fitter already signed in would not get the panel
  by signing in again.
- *"marks it Dispatched"* - A PACKED BOX WITH NO DELIVERY RAISED YET drew no
  Dispatch section at all, which looks identical to not being allowed one.
  **On `pick_ship` the outgoing delivery does not exist until the internal
  pick is validated**, so this is the likeliest thing to happen at the
  counter, not a corner. It now says so.
- *"Odoo opens that order"* - IT OPENS THE BOX, not the sale order form: the
  W/O number, the door, the kit and its figures, with Payment / Stations /
  Delivery under them. Deliberate - a phone at a counter wants the box, and
  the sale order form on a phone is unusable - but it is not literally what
  he wrote, and he has been told.
- *"checks every station is done"* - it checks every job on the order, and
  WARNS rather than blocks, which is his own earlier decision. Two taps then,
  not one.
- *"the invoice is paid"* - blocks, no override, re-checked in the route.

**IT IS NOT A PUBLIC LINK, unlike the box sticker.** `/box/...` only reads a
door's figures out loud; this one MARKS AN ORDER COLLECTED, and a public
version would let anybody who photographed a form empty the dispatch list. It
asks for a login and `stock.group_stock_user`. The token stays as well - a URL
that is only an id is a URL somebody edits.

**THE CHECKS READ WITH SUDO; THE DISPATCH DOES NOT.** A dispatch clerk has
stock rights and nothing else, so the first build answered **403** the instant
the page asked whether an invoice was paid. Being told "paid" is not the same
as being allowed to open the ledger. The dispatch itself is still done as the
person standing there, so `aa_dispatched_by` means something.

**HIS WAREHOUSE DELIVERS IN TWO STEPS (`pick_ship`)** - a fact worth keeping.
Confirming an order makes an INTERNAL pick and nothing else; the outgoing
delivery, which is the only kind `action_aa_dispatched` will touch, appears
once that pick is validated. Any fixture that wants a dispatchable transfer
has to validate the pick first.

**A STICKER THAT WILL NOT OPEN NOW SAYS WHY** - owner, 2026-10-28: *"when i
try scanning the qr code on the sticker it leads to a not found page."*

`/box/...` refuses for FOUR different reasons and said "Not Found" to all of
them, which at a counter is no help. It now carries the reason back and shows
it **to a signed-in member of staff only**.

**A PHONE AT THE COUNTER IS A STRANGER**, which is why that first fix changed
nothing for him: nobody is signed into Odoo on their own phone, so all four
reasons collapsed straight back into the bare 404 the reason page was written
to replace. A stranger now gets a page offering a **sign-in that returns to
the same link** - one tap to the reason instead of a dead end. It still names
none of the four: the page is IDENTICAL whichever it was, so it cannot be
used as an oracle for which box ids exist, and a test strips the one thing
that must differ (the echoed path) and asserts the rest is the same. All it
admits is that `/box/` is a route, which werkzeug's own 207 bytes already
admitted.

Two old tests asserted `404` on a public refusal and were REWRITTEN, not
patched around: the status code was never the decision - "the box does not
open" is.

**IT WAS THE HOST, AND IT WAS A MISSING `www`** - settled 2026-10-28 when he
sent the scanned link: `https://aaimpactgaragedoorsupply.com/box/131/571e5b68...`

That APEX DOMAIN IS NOT ODOO. It answers ten bytes of `text/plain` "Not
Found" to everything, `/web/login` included, and it does **not** redirect.
**His Odoo is at `www.aaimpactgaragedoorsupply.com`**, where that very link
returns the box page for W/O #234. So `web.base.url` on Prod is the apex and
every sticker ever printed points at a host that cannot serve it.

**NOTHING IN THE CODE WAS WRONG.** The job, the token, the route and the
sticker were all correct, and every test passed throughout - which is the
lesson: every test BUILT the link from `_aa_box_token()` and not one READ IT
OFF THE PRINTED STICKER. A test that constructs the URL it then fetches can
never notice that the label points somewhere else. `StickerHostCase` now
renders the report, digs the URL out of the QR's own `/report/barcode/`
query, and fetches it.

**HE PRINTED A SECOND STICKER AND IT WAS THE SAME** - owner, 2026-10-28:
*"im still getting not found on my phone, heres the link:
https://aaimpactgaragedoorsupply.com/box/132/bc5f7388a4bf525d6680b92e"*. Job
132, W/O #235, apex again: 404 there, 200 on `www`. Nothing had changed
because THE FAULT IS NOT IN THE CODE and the setting had not been touched -
and nothing of ours was on Prod either, main being unmerged. Worth
remembering that a code fix cannot answer a configuration fault, however many
times it is pushed.

**SO THE FIX IS A BUTTON NOW**: Manufacturing > Settings > Hardware Station >
"Sticker QR links" shows the host the stickers carry, warns when it is not
the address being read or is not frozen, and **"Use this site for sticker
links"** sets it from the ADDRESS BAR and freezes it in one click. Read,
never typed: the host somebody is looking at Odoo through is right by
definition, and a hostname anybody has to type is another week of this. It
refuses outside a browser rather than writing an empty host.

**AND IN THE END IT IS NO LONGER A SETTING AT ALL** - owner, 2026-10-28:
*"i dont see any technical option in the settings."* System Parameters sits
behind Settings > **Technical**, which does not appear unless developer mode
is on, so the fix I kept giving him was behind a door he could not open.

**A STICKER PRINTED FROM A BROWSER NOW CARRIES THAT BROWSER'S ADDRESS**
(`_aa_sticker_base_url`). Right by construction: somebody is looking at Odoo
through that host, so it serves Odoo, so the sticker opens. No setting to
find, nothing to type, nothing to get wrong - and it fixes itself on every
site, Prod, staging and dev alike.

**UNLESS THE BASE URL IS FROZEN, which is the line it does not cross.**
`web.base.url.freeze` is an administrator SAYING which host is right, and
being overruled by whoever last pressed Print would be worse than the fault.
Unfrozen, Odoo is already rewriting that parameter to whichever host an admin
last signed in from - so reading the request is the SAME POLICY applied per
label instead of per login, and strictly more accurate. A label printed in
the BACKGROUND has no request and still falls back to the parameter, which is
why it is still shown in Settings.

**WHAT THE APEX ACTUALLY DOES** - run down before any of this was written,
and not what "not a domain of his" first suggested: Odoo.sh redirects it to
`www` **for `/` only, dropping the path**. So `https://aaimpact...com/` 301s
to the www root and the domain looks perfectly healthy typed into a browser,
while `/web/login`, `/box/132/...` and every other deep path 404 - which is
all a sticker QR is. That is why nothing looked wrong with the domain.

**IT WAS NOT ONLY THE STICKERS.** Every page of the shop was declaring
`<link rel="canonical" href="https://aaimpactgaragedoorsupply.com/shop">`,
which 404s - Google being told the one true URL of each page is a dead one.
Same single cause. The canonical comes from the Website record's **Website
Domain** field (falling back to `web.base.url`), which is in Website >
Configuration > Settings and needs no developer mode.

**THE FIX BY HAND, if it is ever wanted**: set `web.base.url` to
`https://www.aaimpactgaragedoorsupply.com` AND `web.base.url.freeze` to
`True`, both in Settings > Technical > System Parameters.

**HOW TO TELL WHICH COMMIT PROD IS RUNNING, with no access to it**: probe a
behaviour only one version has. `/box/<id>/<bad token>` returning the
sign-in page with a `%2F`-quoted redirect is `343854e` and nothing earlier -
which is how it was established that he HAD merged, twenty minutes before
the commit he was looking for. Without the freeze
Odoo rewrites that host to whichever one an administrator last signed in
from, which is how it became the apex and how it will become something else
again - silently, because a QR code cannot be proof-read. The job form now
names the host beside the link and warns when it is not frozen. Stickers
already on boxes stay wrong until reprinted, unless the apex is made to
redirect to `www` at the DNS/registrar end, which fixes them all at once.

**HOW TO TELL ODOO FROM NOT-ODOO at a host you cannot log into**: fetch
`/web/login`. Odoo serves it; his apex 404s it.

**AND THE LINK IS NOW ON THE JOB** (Manufacturing > the kit job > Shop Floor
tab > "Box sticker link"). `aa_box_url` existed as a computed field and was
shown NOWHERE, so the only way to read what a sticker held was to point a
camera at it - which cannot tell a bad token from a bad host from a bad
camera. Clicking it opens exactly what the QR holds, from a browser already
signed in.

**WHAT THE ROUND TRIP IS NOT**: checked when the 404 persisted - the sticker
report, the token and the controller are `mrp.production` end to end
(`report/hardware_sticker.xml` has `model=mrp.production`, the token lives on
`MrpProduction`, and the route browses `mrp.production`). There is no
production/work-order id mix-up, and the 63 commits merged from Prod touch
nothing named `box_url`, `box_token`, `barcode_type` or `get_base_url`.

**HOW TO TELL A LIVE ROUTE FROM A MISSING ONE** without any access: fetch a
URL that route would refuse. The controller's own `request.not_found()` is a
BARE 207-byte werkzeug page; a path with no route at all gets Odoo's THEMED
website 404 of 32 KB. That is how the box route was proved to be live on his
Prod before anything was changed.

**`url_open(url, data={})` SENDS A GET.** An empty dict is falsy, so Odoo's
helper does not post - which reads as a 405 and looks like a routing fault for
half an hour. Post a real session csrf token instead; it belongs to the
session rather than to one form, so it can be taken off any page that has one.

## Pickup slots (`aa_pickup_slots`)

Owner, 2026-10-27: *"At checkout, the customer picks a pickup day and time
window, and it shows on the Work Order and in Dispatch ... Our lead time is 2
labor days, after those 2 days they choose when to pick up."*

Three answers he gave when asked, each of which changed what got built:

- **THE LEAD TIME STARTS THE NEXT WORKING DAY AND TAKES TWO WHOLE ONES.** An
  order placed **Monday** is collectable from **THURSDAY**; one placed Friday
  starts Monday and is collectable Wednesday. The day the order is placed
  never counts - an order placed at ten to five has had none of it.
- **ANY HALF HOUR FROM 7:00 AM TO 4:00 PM.** He first chose two-hour windows
  and revised it the same day - *"the customer should be able to choose
  anytime between 7 and 4, but dont make it a dropdown ... let them choose a
  larger range of time"* - so the time is stored as an HOUR OF THE DAY (7.0,
  7.5, 16.0) rather than one of four codes, and the open hours are a setting.
  The 19.0.2.0.0 pre-migration moves anything booked under the old windows to
  the START of the window it chose, which is what the customer was told.
- **PICKUP ORDERS ONLY, AND REQUIRED.** A delivery is never asked; a
  collection cannot be PAID FOR without a slot, so nothing reaches Dispatch
  blank for somebody to chase by telephone.

**A CHECKBOX SAYS WHICH DELIVERY METHODS ARE COLLECTIONS** - `aa_is_pickup`
on `delivery.carrier`, ticked once at install for anything that already reads
as one (`in_store`, or a name with *pickup* / *pick up* / *collect* in it) and
his after that. **No name matching at runtime**: a rule that cannot be turned
off is worse than a box somebody ticks, because the day "Pickup rate for
freight" is added it would start demanding slots with no way to refuse.

**THE CHECKOUT CONTROLS ARE A CALENDAR AND A GRID OF TIMES**, neither a
dropdown (owner, 2026-10-27). The calendar is drawn in the browser from the
days the SERVER says are allowed, sent down as `data-days`, so a square that
can be clicked is a day that will be accepted - one list, so they cannot
drift apart.

**`_check_cart_is_ready_to_be_paid` IS NOT THE GATE.** It is only reached on
the zero-total path in Odoo 19, so a pickup order with something to pay
walked straight past it - owner: *"currently they dont need to do either to
proceed."* The hook the payment page consults is
**`_get_shop_payment_errors`**, which is what `/shop/payment/validate` raises
on. Both are overridden. The checkout button is disabled too (both of them -
there is one for mobile and one for desktop), as a courtesy rather than the
lock.

**THE CART IS `request.cart` IN ODOO 19.** `website.sale_get_order()` is
gone, and the controller used it - so the route raised AttributeError the
instant a customer picked a date on the live site, with twenty-nine passing
tests behind it. THEY ALL TESTED MODELS AND NONE CALLED THE ROUTE. There are
now three that do, over HTTP, watching for a top-level JSON-RPC `error`,
which is exactly what a crash looks like and what a handled answer does not.
`request.cart` is already sudo'd, which is why Odoo's own delivery controller
names it `order_sudo`.

**THE TRANSFER STORES ITS OWN COPY of the day and time.** The Dispatch list is
a list of transfers and the first thing anybody wants is to SORT BY the pickup
time - who is coming this morning - and a related field through `sale_id`
cannot be ordered on in the database.

**IT IS KEPT IN STEP IN THREE PLACES, and writing it once was not enough**
(owner, 2026-10-27: *"i dont see the scheduled pickup date on the dispatch
screen, it showed up in manufacturing but not in dispatch"*). `_action_confirm`
puts it on; `sale.order.write` pushes a slot MOVED afterwards down, because
Dispatch reading Thursday while the order says Friday is worse than no column;
and `stock.picking.create` fills a BACKORDER from its order, because a
backorder is made by COPYING and these fields are `copy=False` - which is right
for a duplicated order and wrong for the half the customer comes back for.
Transfers already DONE or CANCELLED are never rewritten: what was on the
paperwork is a record. The 19.0.2.1.0 migration fills in the open ones.

### THE SLOT IS NOW THE SCHEDULED DATE (owner, 2026-10-29)

*"when the customer selects their order date it should be the scheduled date
in the work order, but currently the schedule date is the same as the time it
was ordered and the actual scheduled date is next to it"* - with a screenshot
of W/O #268 showing **Scheduled Date: Oct 29, 12:01 PM** and, in the field
beside it, **Mon 9 Nov, 1:30 PM**.

He is right that they were two things side by side. Odoo sets
`scheduled_date` when the order is CONFIRMED - the moment it was ordered -
and this module printed the real answer next to it in `aa_pickup_label`, so
the shop had to read the second and ignore the first. Now the slot IS the
scheduled date and the two agree.

**ONE PLACE, ON `stock.picking.write`.** The slot reaches a transfer by three
roads - confirmation, a slot moved afterwards, a backorder copying its order
- and keeping a stored copy in step across three of them is exactly what went
wrong with the Pickup column itself. All three end in a write of those two
fields, so the rule lives there and a fourth road cannot forget it. `create`
covers a transfer born with the slot already in its values.

**DONE AND CANCELLED ARE LEFT ALONE**, and it only moves when the SLOT moves -
somebody who sets a scheduled date by hand keeps it.

### THE MODULE HAD NO TIMEZONE, AND NOW IT NEEDS ONE

Every hour in `aa_pickup_slots` - the 7:00 to 4:00 he chose, the label, the
times offered at checkout - is SHOP LOCAL TIME, and nothing ever converted
because nothing ever left that world. `scheduled_date` is a naive **UTC**
datetime, so "1:30 PM" suddenly has to say which 1:30 PM it is.

**GUESSING WAS NOT GOOD ENOUGH, and the database was asked before deciding.**
Its candidates are a company calendar saying `UTC` (Odoo's default, not a
statement about the shop), a blank partner timezone, and the timezone of
whoever presses the button - which for a website customer could be anywhere.
So it is a SETTING, `aa_pickup_slots.timezone`, beside the opening hours it
belongs with, defaulting to **America/Toronto** - the fact already written
down here, that the shop works 7:00-4:00 Eastern. A mistyped zone falls back
rather than raising, the same call as the closed days.

**DST IS WHY THIS IS NOT ARITHMETIC**: 1:30 PM in July is 17:30 UTC and 1:30
PM in November is 18:30, and the shop says 1:30 PM both times. A test asserts
both.

**`stock.picking.state` IS A STORED COMPUTED FIELD.** The first version of
the "a finished transfer is left alone" test forced `state = 'done'` with raw
SQL; the next recompute put it back, so the test proved nothing while
appearing to fail. It validates the transfer for real now.

**The 19.0.2.2.0 migration** re-schedules every OPEN transfer that has a
slot, because W/O #268 and its fellows are already on his floor carrying the
date they were ordered.

**THE DISPATCH COLUMN IS NOT `optional`.** That was the whole of what he could
not see: an `optional="show"` column is shown only to somebody who has never
touched that list's column chooser, and anybody who has keeps the set they
saved - so a column added afterwards arrives HIDDEN behind the toggle at the
right-hand end. He has touched it; that list carries Dispatched and the
work-station badges. A column nobody can find is a column that is not there.
`Pickup Day`, the raw date, stays optional and exists for SORTING, because the
label reads "Fri 30 Oct" and sorts Friday before Monday.

Closed days (holidays) are a setting under Website > Configuration >
Settings; a mistyped date is ignored rather than raising, because a checkout
that 500s over a fat-fingered holiday is worse than a day staying open.

**A TEST THAT PASSED FOR THE WRONG REASON, and the lesson.** The one proving
payment is refused without a slot used a bare `assertRaises(ValidationError)`
and passed because ODOO'S OWN check - "the delivery method is not compatible
with your delivery address" - raised first, our code never running. It asserts
the message now, and the carrier in the fixture is `website_published` so
Odoo's checks pass and ours is actually reached. `super()` is called FIRST on
purpose: there is no point asking for a slot on a cart that is broken anyway.

## Station Time report (`aa_shop_floor`)

Owner, 2026-10-27: *"A dashboard from the timer history: average time per task
type, per worker, per day. Done when: you can see how long Michel takes per
spring order. (Only visible for admins)."*

**IT LIVES IN THE SHOP FLOOR, on the History dialog** - owner, 2026-10-27,
correcting where I first put it: *"it has to be in the shop floor module
itself, it would be best on the history option which is found when you click
the 3 bars on the top right."* A tablet bolted to a bench cannot reach a
Reporting menu in the back office. So it is a third tab, **Times**, beside By
day and Recent orders, with rows grouped Worker & task / Worker / Task / Day
and a 7 / 30 / 90 day period. **Worker & task is the default** because that is
the question - "Michel · Spring, 40 min, 12 jobs" answers it in one line.

A pivot also exists at Manufacturing > Reporting > Station Time for deeper
digging. He did not ask for it; it is one menuitem to delete if it is clutter.

**ADMINS ONLY, THREE TIMES OVER**: the tab is hidden unless
`aa_station_times_allowed()` says so, both server methods refuse a non-admin,
and the model's ACL is read-only to `base.group_system`. Hiding a button is
not a lock - what a man takes to do his work is not for the men beside him.

**IT READS THE TIMER LOG, NOT THE WORK ORDER**, and that is forced rather than
chosen. Shop Floor History lists `mrp.workorder` and shows `duration`, which
is the same clock - but a work order carries `employee_ids`, a MANY-TO-MANY,
and "how long does Michel take" cannot be grouped out of one. The log,
`mrp.workcenter.productivity`, carries `employee_id`, one per entry.

**ONE ROW PER WORKER PER JOB, summed from the entries.** A man who starts a
spring, breaks for lunch and finishes after leaves THREE entries; three rows
would make the average a third of the truth. So the average is over JOBS,
which is the question asked.

Deliberately excluded: **timers still running** (a duration still growing
averages in as however far into it somebody is) and **anything but productive
loss type** (Odoo logs a breakdown against the same work order, and counting
it would be a lie about Michel). A job with no `aa_station_kind` - a prepared
track from Odoo's own route - is kept as "Other" rather than dropped.

The day is the UTC date of the first entry. The shop works 7:00-4:00 Eastern,
which is 11:00-20:00 UTC, the same calendar day either way; a night shift
would need a timezone here.

Two things about Odoo 19 that cost a build each:

- **`mrp.workorder.product_id` IS NOT STORED**, so there is no column to
  select in the SQL view. The product comes off the production.
- **A search view's group-by `<group>` takes neither `expand` nor `string`**
  in 19. Both are rejected by the RELAX NG schema and the view will not load.

## Operator PINs on the Shop Floor (`aa_shop_floor`, owner, 2026-10-28)

*"as admin I should have the option to change Jorge's and Michel's work-station
PIN, and if I have the admin account I don't need to type the PIN to get into
their users, and I should be able to do on their work stations the same as
they do."*

**AN ADMIN (`base.group_system`) SIGNS IN AS ANY OPERATOR WITHOUT THE PIN.**
`hr.employee.login` / `logout` are overridden in `models/operator_pin.py` to
hand in the employee's own PIN for an admin, so Odoo carries on exactly as if
it had been typed: the operator is signed in, his timers run under his name,
and the admin can do everything at that station that he can.
**`pin_validation` is deliberately NOT overridden** - the Attendance kiosk and
anything else that asks for a PIN keeps asking.

**THIS ONLY WORKS IF THE WORKERS' DEVICES ARE NOT ON AN ADMIN LOGIN.** Owner,
same day: "admin will have his own device and michel and jorge another one
each". In staging the only internal logins were Administrator and Supply
Admin, BOTH admins - a worker tablet on either would skip every PIN for
whoever stands at it. The worker devices need a non-admin login.

**CHANGE PIN is in the Shop Floor's menu, beside History**, admins only
(hidden by `user.isSystem`, refused on the server too). Digits only, at least
4. The list never carries a PIN back to the browser, only whether one is set.

## Each worker sees only his own stations (`aa_shop_floor`, owner, 2026-11-26)

*"jorge nada mas q entre a shopfloor su vista sea lo pendiente de tracks por
hacer ... michel deve ver solamente las ordenes asignadas a hw y muelles, el
escoge cual quiere ver"*

**HIS STATIONS ARE THE WORK CENTERS' ALLOWED EMPLOYEES** - Track Prep allows
Jorge, Hardware and Springs allow Michel. `res.users._aa_shop_floor_stations`
(models/station_lock.py) reads them and `session_info` carries them to the
browser as `aa_shop_floor_stations`; `station_lock.js` writes them into the Shop
Floor's own localStorage key before `MrpDisplay.setup` runs and drops Overview
(0) and My WO (-1) from the tabs, blocks the work-center picker and refuses
`selectWorkcenter` for any other station.

**ONLY `group_shop_floor_only`, NEVER AN ADMIN**, and a member with no allowed
station keeps the normal Shop Floor rather than an empty one.

**IT IS THE SCREEN, NOT A RECORD RULE - deliberately.** Mark as Done reads the
order's other stations to decide whether it goes to Dispatch; a rule hiding
them from the worker would make every order look finished.

## Jorge's track card, straight to the point (`aa_shop_floor`, owner, 2026-11-26)

*"que sea mas simplificado y directo al grano ... que track deberia coger y a
cuanto lo debe cortar ... opcion de escoger otra medida ... dejar la cantidad
de jamb bracket que necesita por vertical"* and *"si es high lift debe salir, o
cualquier tipo de lift"*.

Each track job on a Track Prep card (the carrier and its merged partners) is
drawn by `aa_shop_floor.TrackCards` from `mrp.production.aa_track_card`
(models/track_card.py): RAW to take x pieces with on-hand (red when short) and
a Change button opening the existing longer-track dialog for THAT job; the cut
length (or "No cut" when the RAW is the exact length); pairs; the lift of the
door(s) it is for (kit lift via `_aa_door_split` + `_aa_card_lift`, red badge
when not Standard); jamb brackets per vertical = bracket qty / RAW pieces; and
any part prep note. Flag angles, lag screws and the parts checklist are no
longer drawn but are still consumed. The old rows remain the fallback for any
job without a card, and a card that raises is logged, never fatal.

## Lift cables by the AA calculator's formula (`aa_shop_floor`, owner, 2026-11-27)

*"haz ese cambio para que se calcule, se descuente y se cobren por esa formula"*.
The formula is the AA calculator's `calc()` (garage-door-calculator index.html):
FTSC = vertical + track offset (3-15R 17, 2-12R 13.125, 3-LHR 25, 2-LHR 19) +
EBP allowance (3.125; 4.875 on D575-120 / D800-120); cable = ceil(FTSC + drum
allowance (D400 8, D525-216 10, D525-54 66, D575-120 133, D800-120 137)), minus
the high lift on a high-lift door. `aa_calculator_ftsc_cable` in
models/box_sticker.py is the one copy.

A prepared pair stays the product; `sale.order.line._aa_cable_cut_calc()`
(models/cable_cut.py) gives the cut from the kit line it belongs to. PRICE
scales the pair's pricelist price by cost at that length / cost at the recipe's
length. STOCK: `stock.rule.run` explodes the pair itself and takes the reel at
2 x cut per pair. Shop floor Cut rows and the box sticker read the same figure.
A door that does not say enough (no height, 2" 15R, no drum) falls back to the
recipe, as before. High lift / LHR still have no prepared pair (AA cuts them).

### EVERY BOX THAT ASKS FOR CABLES GETS A CABLE LINE (owner, 2026-12-01)

*"revisa que todas las ordenes que llevan hw box llevan cable"* - an audit of
the 117 Prod orders with a box found two without one, both having asked for
cables: S00200 (W/O 993, 9' doors on D400-96 - no 1/8" pair for 9') and
S00190 (W/O 955, high lift). The Quick Order wrote "AA cuts it" and no line,
so the cable was never billed nor taken off the reel. Then *"si arreglalas"*.

**AND THE CALCULATOR CUT NEVER APPLIED ON PROD.** `_aa_cable_cut_calc` read
`kit.aa_door_height_in`, and the Quick Order never set it - **all 164 kit
lines on Prod had 0** - so every pair fell back to its recipe for cut, price
and reel. The tests set the field by hand, which is why they passed. Now the
Quick Order writes `aa_door_height_in` / `aa_door_width_in` on the kit line,
and the calc reads `H 99"` off the kit's note when the field is empty
(`KIT_HEIGHT`), as the box sticker already did.

`Catalog._cable_pair`: the exact (size, feet, radius) pair, else the nearest
pair of the same SIZE (next taller door first, then same radius) - for 9'
doors, high lift and LHR alike. The pair only carries the cable size; cut,
price and reel are the calculator's. `TRACK_OFFSET` has no `2-15R`, so a
2" 15R door still falls back to the recipe.

## The catalogue: ONE PRODUCT PER PART (owner, 2026-10-21)

*"ebp, hinges, rollers, shafts, angles, trims, and brackets should be one
product on the store, but in the individual product page people will be able to
then choose the other sizes or color"* - with the TYPE of part staying separate
(*"spring anchor bracket and top brackets will remain different products"*) and,
decided the same day, the hand on the product too: *"hands should be on the same
product, so another choice for rh or lh on the individual product"*.

89 products became 15, verified working by the owner on 2026-10-22. The table
that says which old product becomes which variant is
`spring_engineering/models/variant_families.py`; the engine is
`models/product_variant_merge.py`, which ran once from
`migrations/19.0.2.49.0/post-migration.py`.

**TO RUN IT AGAIN, USE THE SCREEN, NOT A DEPLOY.** Inventory > Configuration >
Catalogue Merge rehearses every family - performs them and rolls them back -
and shows the result with the reason under anything left alone; a "Merge for
real" button does it. THE MIGRATION WILL NOT RUN A SECOND TIME, because Odoo
only runs a migration for a version above the one the database holds and his is
long past 19.0.2.49.0. That screen is the only way in now, and it is why it
exists: the first real run merged one family of fifteen and the second thirteen,
and each round of fixes would otherwise have needed its own deploy.
`spring_engineering.variant_merge_hold` set to 1 makes a deploy rehearse only.

### What his own database taught this, and must not be undone

- **OPEN WORK FOLLOWS THE STOCK; IT DOES NOT BLOCK IT.** The first rehearsal
  refused THIRTEEN of fifteen families because W/O #204, #207, #208, #209 and
  AAM/MO/00072 held brackets and hinges. A working shop always has open work
  orders, so "validate or cancel them first" was a refusal that could never
  come right. An open move is unreserved, repointed and reserved again. Only a
  move somebody is part way through validating (`picked`) still refuses - that
  would throw away a count a person made at the rack.
- **A FAMILY NEED NOT BE SQUARE.** His hinges run #1-#9 and the Galvanized ones
  stop at #7, so nine sizes by three colours is 27 combinations over 25
  products. The two he has never stocked are ARCHIVED, which Odoo reads as
  "this combination does not exist" (`_is_combination_possible`). Refusing such
  a family - an earlier draft did - would have left four hinge sizes as
  separate products. To start selling a #8 Galvanized, un-archive that variant.
- **HINGE #8 AND #9 ARE ASSUMED TO BE THE SAME PART as #1-#7**, because the
  part numbers continue the same CH1411 series. They were not in the export the
  table was built from; the rehearsal named them as strays and they were added.
  Four lines to delete in `variant_families.py` if that is ever wrong.
- **A BARCODE IS MOVED, NOT COPIED.** It is unique per company and the old
  product is still active when the new variant is written, so copying one
  killed the Torsion Solid Shaft family with "Barcode CH-SH02-10FT6 already
  assigned".
- **VENDOR TAXES DIFFERING IS A NOTE; CUSTOMER TAXES DIFFERING IS A REFUSAL.**
  Both hinge families were refused because #8 and #9 carry a different purchase
  tax from #1-#7 - an accident of how they were entered, not a fact about
  hinges, and not worth leaving 43 products unmerged over. A customer tax, a
  unit or a product type differing still refuses: that would change what a
  customer is charged or re-measure the product.

Facts that came out of his export and should not be re-derived by guessing:

- **His internal references already group the families.** All four anchor
  brackets are `CH1119D`, all eight jamb brackets `CH1108`, all six EBPs
  `CH1128`. Part numbers are kept PER VARIANT, because hinges have one per size
  (`CH1411-1`..`-7`), and Cut Down Hinge is offset - #1 is CH1407 and #5 is
  CH1411, which collides with the Hinge family, so that one family cannot be
  grouped by SKU at all.
- **Colour never moves a price; size nearly always does.** The merge prices a
  variant as the product's price plus an extra per size, and refuses a family
  where two colours of one size disagree. Every variant's price is checked
  against its old product's before the family is committed.
- **Exactly one part is split by hand**: the spring anchor bracket. EBPs are
  sold "( Pair )", the Canimex drums are named by size.
- Tracks, drums, cables and cones are deliberately NOT folded in yet. Tracks are
  read by name all over the shop floor code and are their own job. 3" Lock IS
  folded in.

### Why this is NOT in garage_door_supply

That module owns `views/website_homepage.xml`, which replaces the whole of
`//div[@id='wrap']` and carries no `noupdate`, so EVERY update of it puts the
shipped hero back over whatever has been done in the website builder - the owner
restored a backup on 2026-10-19 and watched the page change back.
`aa_dealer_orders/__manifest__.py` refuses to depend on it for the same reason.
A merge needs a migration, a migration needs an update, and an update there
costs him his front page.

### The flag angle matches the TRACK'S SIZE (owner, 2026-10-22)

A **2" track takes the 5.9"**, a **3" track takes the 6-3/8"** - *"3\" do infact
use 6-3/8\", so could you make it so that 3\" tracks automatically use the
6-3/8\" and the 2\" tracks use 5.9\"."*

He first said every track takes the 5.9" and corrected it an hour later after
looking it up, so the earlier wording in this file was wrong for an hour. The
live site has been sending 5.9" to EVERY prepared track - not by rule, but
because the lookup ordered its matches by name and 5.9 sorts before 6-3/8. **So
3" prepared tracks already shipped carry the short angle and are wrong on the
job.**

`TRACK_PREP_FLAG_BY_TRACK_SIZE` in `spring_engineering/models/sale_order.py`
holds the pairing, and the track's size is read off its name or its part number
(`_track_prep_track_size_from_name` - the name leads with it, `CH-VT-3"` carries
it, and the length in the middle of the name is deliberately not read as a
size). Three tiers, in order: the angle stating this track's size wins; failing
that one that states NO size (the tolerance is for spellings - "Flag Angle -
Black"); and an angle stating the OTHER size is never substituted, because it
does not fit. A track that does not say what size it is gets no guess. The
setting `spring_engineering.track_prep_flag_product_id` is still the last word.

## The website door preview (`aa_door_preview`)

The 3D viewer on the product pages of aaimpactgaragedoor.com, which is
**WordPress on HostGator, not Odoo** - asked which site it should run on, the
owner chose the WordPress one (2026-10-26). So the deliverable is a plain
self-contained bundle, and `README.md` in that module has the embed snippet and
the file list for whoever has cPanel. **I write it; somebody else places it.**

It is in this repository anyway because the container is ephemeral, and
because Odoo serves the test page on a real origin at
`/aa_door_preview/static/src/preview.html`. The module has no models, no views
and no data - installing it changes nothing, and the manifest exists only so
the addons path serves the folder.

### ONE MODEL, THE COLOURS SWAPPED IN THE BROWSER

His Sirv account holds **one `.glb` per combination** of frame finish and
glass colour: all twenty, 8.84 MB each and 10.01 MB for the woodgrain ones,
about **180 MB**, and clicking a colour downloads a whole new door.

It does not need to. Every one of those files is the SAME single mesh - one
node, seven primitives, identical to within a few dozen bytes - differing only
in what its materials are set to, and the materials are named by role. So one
file is loaded, kept, and recoloured, which covers all twenty combinations.

**A CORRECTION, AND A LESSON.** I told him seven combinations answered 404 on
his live site and called it the strongest argument for the rewrite. IT WAS
WRONG. The file names are inconsistently cased - `White_Clear.glb` but
`White_green.glb`, `Wood_Grey.glb` but `Wood_white.glb` - and I had probed one
casing and read the 404s as missing files. All twenty exist; his viewer works.

A probe that assumes a naming convention is not evidence about what exists.
The real case for one model is 180 MB against 9 MB and instant switching, and
that needed no invented bug to stand up.

Facts read out of his own files on 2026-10-26, not to be re-derived by guessing:

- **glTF `baseColorFactor` is LINEAR.** Every colour goes in through
  `Color.fromArray`, never a hex string - a hex would come out roughly twice
  as bright. The full table of base colours, metalness, roughness and
  transmission is in that module's `README.md`.
- **`Frame_bronze` is dark in EVERY file**, the white and the woodgrain ones
  included (0.02 linear, near black), so it is a trim piece and not the frame.
  It is left alone; painting it would change a door he has already approved.
- **His Wood files put woodgrain on one frame piece and leave the other dark
  bronze.** The viewer makes the whole frame woodgrain, which is the
  consistent reading - **unconfirmed, and `FRAME_RE` is where to change it.**
- `Frane_Black` is a typo in his Black files. `FRAME_RE` matches `fra[mn]e`,
  so it is picked up either way.
- **`Blue_Circle` and `White_Circle` are the ROLLERS** - owner, 2026-10-27:
  *"the rollers are the circular objects on the side of the door ... all
  colors except white should have black rollers"*. So every finish but White
  sets them near-black (`BLACK_ROLLER`, 0.02 linear rather than 0, because a
  pure-black non-metal under a soft light is a silhouette with no shape in
  it); White restores what the file was built with, captured on load rather
  than typed in. Both materials were checked against the mesh first: they sit
  on the back face, at both side edges, up the height of the door.
- **THE "SMALL FLOATING SQUARES" ARE A PRIMITIVE, NOT A MATERIAL**, and
  reasoning from the material list alone got it wrong once. Owner,
  2026-10-27: *"there are some small floating squares on the front side of
  the door ... change the color of those squares to always be black, unless
  the door is white in which case they should be white, just like the
  rollers"* - and he OFFERED A PICTURE. I declined it and reasoned instead:
  of the six materials, three are already recoloured and `Frame_bronze` is
  the bottom seal, so `Silver` was the only one left and the only one whose
  colour never changed. Painting it turned every hinge, bracket and the track
  black - *"what you changed the color of was all the parts which is not what
  i wanted"* - and the square in the picture he then sent is WOODGRAIN. Frame
  material. **TAKE THE PICTURE WHEN IT IS OFFERED.**
  His mesh carries the frame material TWICE: one primitive of 8,083 vertices
  is the real frame, centred and 2.0 thick, and another of 3,791 is TEN
  BLOCKS AND NOTHING ELSE - five up the left edge, five up the right, one at
  each section joint - reaching out to 3.8 where the face is at 1.0. They
  stand a whole door-thickness proud of it, which is why they look detached.
  They are found BY SHAPE: the biggest frame mesh is the door, and any other
  frame mesh reaching well beyond it along the door's own thin axis is one of
  these (measured 0.106 past the face against a 0.038 threshold). No axis
  names and no primitive indices are written down, so a different model
  measures itself. **The material is CLONED first** - glTF shares one between
  the door and the squares, and three.js hands back the same object, so
  painting it in place paints the whole door. **The map is cleared too**, or
  a woodgrain door keeps woodgrain squares. **White is WRITTEN, not
  restored**, unlike the rollers: the point is to stop them taking the
  finish.
- **three.js r137.5 and its GLTFLoader are self-hosted** in `static/lib/` for
  the test pages, and come from a pinned jsDelivr URL in the pasted block -
  600 KB inline is a page editor's bad afternoon, and whether Sirv returns
  `application/javascript` for a `.js` file is not worth finding out on a live
  product page. The model itself comes from Sirv, which sends
  `access-control-allow-origin: *`.

### LITES ARE DRAWN, NOT MODELLED (owner, 2026-10-27)

*"make a test where i can see how it would look like choosing between 1-4
lites with 1 being the default"* - with four screenshots of his order form's
"Number of Lites". **Lites are panes ACROSS one section**, and the door is
always four sections tall.

**ONE IS WHAT HIS MODEL ALREADY IS.** Measured before any of it was written:
every opening in the `.glb` is clear - four sections, each a single unbroken
pane, no vertical divider anywhere. So 1 draws nothing and 2, 3 and 4 add
one, two and three bars per section. Had it been the other way about - a
centre stile to take OUT - it would have meant splitting his mesh apart,
which is a different job entirely.

**A BAR IS AS DEEP AS A RAIL, MEASURED ON ONE.** The first attempt sized it
from the frame's bounding box, which reaches around the whole door and takes
in the hinge lugs and the back seal: 0.182 deep and 0.053 off centre, where a
rail is 0.075 and dead centred. So the bars came out two and a half times too
deep and stood proud of the face - owner, 2026-10-27, *"the lites are jutting
out a bit on the front which looks a little ugly"* - and flush at the back,
because the error was all one way. A rail is the same member as a lite bar
turned the other way, so sampling one between the first two openings, away
from the ends, is exactly the right answer.

The bars are three.js boxes using the frame's own material, so they take the
finish and the woodgrain for free. **They are not his geometry**: dead on they
are indistinguishable, up close at an angle they are plainer than a real
stile. Fine for picturing a door, and if somebody is to ORDER from the
picture it wants a properly modelled `.glb` per layout - one file per layout,
not twenty, because the colours are swapped in the browser.

**THE AXES ARE WORKED OUT, NEVER NAMED.** His file is Blender's Z-up and the
node holding the mesh carries a quarter turn that swaps two axes on the way
in, so the door's height is the file's Z but the world's Y. Writing either
set of axis names into the code would be wrong half the time and silently so -
the bars would come out lying across the door like extra rails. So
`measureOpenings` identifies all three by what they look like: THROUGH the
door is the thinnest, UP is the one the sections stack along (more than one
pair of glass edges), ACROSS is the remaining one. Everything else - the
openings, the rail thickness that sets the bar width, the frame depth - is
measured off the model too, so a different door measures itself.

### SIRV IS BEING CANCELLED (owner, 2026-10-26)

*"we dont want to be using sirv, we want to unsubscribe from them to save
money so as long as this program you made works without them then we are
good."*

So **nothing may depend on Sirv.** The viewer needs exactly ONE of the
twenty models - the rest existed only because the old viewer wanted a file
per colour - so what moves is `White_Clear.glb` (8.8 MB) and `woodgrain.jpg`,
into a folder on HostGator, with the block's `data-model` and `data-wood`
pointed at them. `copy.html` has boxes for both and rewrites the block, so
nobody hand-edits 30 KB of pasted markup.

Paths must be **root-relative** (`/door-preview/White_Clear.glb`): a bare
relative path would resolve against `/products/series-1200/` and 404. The
content type does not matter - GLTFLoader reads an array buffer - so no MIME
configuration is needed, and same-origin means no CORS at all.

**THE BUILDER'S DEFAULTS ARE HIS SERVER, NOT SIRV, AND THAT MATTERS.**
`copy.html` pre-fills its boxes from the block's own defaults, so while those
defaults were Sirv URLs, re-copying the block to pick up a new feature sent
all three product pages silently back to Sirv - which is exactly what happened
on 2026-10-26, and would have taken the site down with the subscription. A
default must be the destination, never the thing being decommissioned. The
copy page now also states underneath the button where the block it just made
will load from.

A copy of `White_Clear.glb` is kept in `static/src/`. His server sends no CORS
headers, so the test pages cannot borrow the live files, and the alternative
was depending on the service being cancelled in order to test the thing that
removes the dependency on it. It is also a second copy of an asset he would
otherwise hold in one place.

**Download the files before the account is cancelled.** Afterwards they cannot
be fetched again, and the only copy of the texture in this repository is the
re-encoded JPEG.

three.js still comes from jsDelivr, which is free and not a subscription. It
can move to HostGator too via `data-three` / `data-gltf-loader`, with no code
change.

### The colour choices fold away (owner, 2026-10-26)

*"on mobile the choices block the visibility of the door so being able to hide
them to see the door fully would be better."* The arrow at the right of the
panel folds it to just itself in the corner. What is selected is still named
along the top of the frame, so hiding the chips loses nothing. It starts
OPEN - the choices are the point of the page, and a viewer that opens with
them hidden does not look like a configurator.

### ONE ELEMENTOR TEMPLATE SERVES ALL THREE SERIES PAGES

The viewer block lives in the Theme Builder template **"Product Single
Page"**, not in the three pages, so pasting it once reaches
`/products/series-1200/`, `-1600/` and `-1800/` together. The old Sirv
widgets were in that template too, which is why deleting them while editing
the 1200 took them off all three at once.

Expect that whenever a change seems to have applied to pages nobody touched -
it is the template, and it is correct. Anything genuinely per-series goes on
the page, or on the block as `data-frames` / `data-glasses`.

**Verified clean on 2026-10-26**, every page reachable from the homepage
crawled: no page requests Sirv. `scripts.sirv.com/sirvjs/v3/sirv.js` is
Sirv's public library and answers 200 without an account, so the leftover
widget would not have broken anything - it was 590 KB a visit for nothing.

### THE PRODUCT PAGES ARE ELEMENTOR, SO THE BLOCK CARRIES NO `<script src>`

An Elementor HTML widget does not have its markup parsed with the page: it is
set as `innerHTML`, and setting `innerHTML` **never executes an external
script**. The inline script is picked back out and re-run. So the first
attempt showed the viewer's own "could not load its renderer" message - its
code was running fine and three.js had simply never arrived (owner,
2026-10-26, with a screenshot of the Elementor editor).

`door_preview.js` therefore appends the library scripts itself, and leaves
`var THREE` null until they are in rather than reading it at parse time, when
there is nothing to read. **Putting script tags back in the snippet restores
the bug.** `static/src/elementor_test.html` reproduces that injection path on
purpose, so this never has to be diagnosed from a live page again.

The whole block is GENERATED by `tools/build_embed.py` from the stylesheet and
the script. Editing it by hand is how the website comes to differ from the
module, and then a fix made here stays broken there.

## Git

Never `git push`. Use `odoosh-push`.

### Commit and push without being asked (owner, 2026-10-21)

*"whenever you make a change you can commit and push automatically."* So finish
a piece of work by committing it and running `odoosh-push` - no asking first,
no leaving it uncommitted for the owner to remember. This container is
ephemeral: uncommitted work is lost on a rebuild, which is the whole reason for
the instruction.

TEST IT FIRST. "A change" means one that has been updated into the database and
had its tests run, not one that merely saves.

**WHEN THE HOST IS LOADED, RUN THE TESTS WITHOUT `-u`.** This container shares
a machine that has been seen at load 28, where `odoo-bin -u <module>
--test-enable` took FOURTEEN MINUTES to get through the module update and was
then killed by its own timeout, twice, before a single test ran. Once the
schema is current, `odoo-bin --test-tags /<module> --stop-after-init --no-http`
skips the update entirely and answers in under a minute. It found a NameError
in seconds that two abandoned runs never reached. A broken commit is worse than an
uncommitted one, because it reaches Prod the next time main is merged.

The push lands on this build's branch (`main`). Prod is still the owner's own
merge - never commit to or push the `Prod` branch directly.

## A minimum per part (`aa_min_max`)

Owner, 2026-10-29: *"make minimum and maximum of each item, same thing we did
for the spring in which we need to make a warning when an item is below its
minimum so that we can make a reorder of that product. I want you to show this
all in a new menu youll make in inventory, in the reporting tab, so that way we
can easily see the max and min of each item. the list doesn't currently show
the max so we can just worry about the minimum for now"* - with the filled-in
spreadsheet attached.

**HE FILLED IN 157 MINIMUMS AND LEFT 98 BLANK.** The blanks are his own rule,
written on the workbook's "How to fill" tab: *"Leave Min and Max blank for
parts you don't want to track."* They load as nothing at all and read as
**Untracked**, never as below - a blank taken for nought would put every nut
and bolt in the shop on the warning list. **Every maximum came back blank.**

**THE LEVELS LIVE IN ODOO'S OWN REORDERING RULES** (`stock.warehouse.orderpoint`),
not in two fields of ours. That is the design decision: a minimum stock level
is not a new idea, and putting his numbers there means the reorder he is
heading towards is **Odoo's Replenishment screen**, which counts incoming
purchase orders and applies the supplier's lead time. A field of our own would
have been a second truth to keep in step and would have had to be migrated
into reordering rules the day he wanted the purchase order.

**ODOO REFUSES A MAXIMUM BELOW THE MINIMUM** - "The minimum quantity must be
less than or equal to the maximum quantity" - so "minimum only" is not
directly storable. A blank maximum is written AS THE MINIMUM, which in Odoo's
terms means "order just enough to get back to the minimum". **The screen then
blanks a maximum equal to the minimum** (`NULLIF`), so the column stays empty
exactly where he left it empty instead of showing 157 rows of a figure he
never chose.

**THE RULES ARE WRITTEN `manual`, NEVER `auto`.** An `auto` rule is picked up
by Odoo's scheduler, which raises purchase orders by itself - and 97 of the
157 parts are ALREADY below their minimum, so installing this with `auto`
would have sent a wall of orders to four suppliers the same night.

### A PART NUMBER NO LONGER IDENTIFIES A PART

**THIRTY-TWO of the codes in his file are shared**, because of the catalogue
merge of 2026-10-21: `CH1108` is all EIGHT jamb brackets, `CH1119D` all four
spring anchor brackets, `CH1411-1` three colours of one hinge. Matching on the
code alone would have put one bracket's minimum on eight **and looked like it
worked**.

So the match is code first, then the variant's own name as Odoo prints it
(`Jamb Bracket (Black, #10)`) - the Product column of his file was generated
FROM his Odoo, so the names agree by construction. **THREE TIERS, STRICTEST
FIRST**: the full name, then ends-with, then contains. A loose match alone is
how `#1` swallows `#10` - `hingeblack1` is a substring of `hingeblack10`. His
hinges stop at #9 and his jamb brackets start at #10 so nothing collides
today; a test holds it for the day one does.

**NOTHING IS GUESSED.** A row matching no product, or still several after the
name, is REPORTED BY NAME and not loaded - "12 rows skipped" is not something
anybody can act on. A minimum silently on the wrong variant is worse than one
never loaded: the screen would call a part fine while the rack is empty.

**ODOO LEAVES A SINGLE-VALUE ATTRIBUTE OUT OF THE VARIANT NAME**, so a
one-colour fixture is named `Hinge (#1)` and tests nothing about
`(Black, #1)`. That cost a test run.

### ODOO DELETED THE MINIMUMS OF EVERY WELL-STOCKED PART (owner, 2026-10-29)

*"some items dont have a minimum set even though you had the information, for
example cut down hinges says no minimum set when on the excel it says the
minimum is 288 for some of them."*

**MY BUG, AND A NASTY ONE.** `stock.warehouse.orderpoint._unlink_processed_orderpoints`
is an `@api.autovacuum` whose entire test is:

```
create_uid == SUPERUSER_ID  AND  trigger == 'manual'  AND  qty_to_order <= 0
```

The loader wrote its rules with `sudo()` from the install hook - **superuser** -
and `manual` by deliberate choice, so Odoo's scheduler would not order
anything by itself. That is Odoo's own description of a throwaway rule, so the
moment a part was AT OR ABOVE its minimum and `qty_to_order` fell to nought,
Odoo binned it.

**THE HEALTHY PARTS LOST THEIR MINIMUMS AND THE SHORT ONES KEPT THEIRS**,
which is the worst possible half to lose: nobody looks at a part that is
fine, so it would have gone unnoticed until something ran out with no warning
at all. Cut Down Hinge is well stocked, which is exactly why it was one of
them.

**IT IS NOT ONLY THE NIGHTLY VACUUM**: `_get_orderpoint_action()` runs the
same cleanup, so merely OPENING Inventory > Operations > Replenishment does
it - which is the screen he was told to use.

**THE FIX IS ONE OF THE THREE CONDITIONS, and only one can be given up.**
`qty_to_order` is arithmetic; `trigger` must stay `manual` or 97 parts below
their minimum would send a wall of purchase orders out overnight. So the
rules are created BY A REAL USER (`levels_user()` - the current user if it is
not the superuser, then `base.user_admin`, then any active internal user).
Proved both ways on this build: superuser-owned rules vanish, admin-owned
ones survive.

**THE REPAIR IS A MIGRATION (19.0.1.1.0) IN TWO STEPS, AND THE ORDER
MATTERS.** First `repair_doomed_rules()` rebuilds the surviving rules under a
real user **keeping the numbers they hold**, because one may carry a minimum
he has changed by hand and the fault was who owned the rule, not what it
said. Then `load_levels(only_missing=True)` brings back the rules Odoo has
already deleted, **without writing over anything still standing**.

**THE REPAIR IS CONFINED TO THE PART NUMBERS IN HIS FILE.** Odoo makes
superuser-owned `manual` orderpoints of its own as scratch rows whenever
Replenishment is opened on a product whose forecast is negative, and deletes
them on purpose; repairing every rule of that shape would ADOPT them and fill
the screen with rules nobody asked for.

**A `str.replace(..., 1)` HIT THE WRONG FUNCTION.** The `with_user(owner)`
edit landed on the first `Orderpoint = ...` in the file, which was inside the
repair helper inserted moments earlier, and the module would not load
(`UnboundLocalError`). When a file has two identical lines, edit by line
number or by a unique anchor.

### "WHY HAS THIS ONE NO MINIMUM" IS NOW ON THE SCREEN (owner, 2026-10-29)

*"there are still some products missing, for example the flag angles."*

**THEY WERE NEVER IN THE FILE** - and the screen said "No Minimum Set", the
very same words it used for the ones Odoo had deleted an hour earlier. Two
completely different problems, one sentence, and no way for him to tell them
apart. Both times the only way to answer was for me to go and read the file.
That is the signal to build the screen, exactly as with Add-ons Check.

So every line of the file is now a record (`aa.minmax.level`, rewritten on
each load) with what became of it, and the report carries a **Why No
Minimum** column saying which of three things is true:

- *No figure was given for this part in the file* - nothing to fix but to
  type one;
- the row's own reason, in words, when it was given and could not be placed;
- *A minimum was loaded and has gone since* - which is what the superuser
  bug looked like.

**AND A PART NEED NOT HAVE A PART NUMBER.** The flag angles are why:
`spring_engineering` finds them with `name =ilike "Flag Angle %s"` and never
by a code, because they have not got one. The loader was keyed entirely on
part numbers, and worse, **the extraction that built the shipped file
REQUIRED a Code and dropped any row without one** - so a minimum he typed
against a flag angle never even reached the repository. A row with no number
is now matched by NAME: whole name, then ends-with, and never "contains" -
without a number narrowing the field to a handful of variants, a loose match
is being asked to pick one product out of the whole catalogue, and
"Flag Angle Black" would happily find "Flag Angle Black 6-3/8". Several
matches is a refusal, as always.

**WHERE A NUMBER NAMES EXACTLY ONE PRODUCT THE NAME IS IGNORED**, which is
deliberate and worth keeping: his file's names came out of a STAGING database
and a part may have been renamed since. The number is already unambiguous. A
test asserts it - the first draft of that test assumed the opposite and
failed.

### HE SENT THE FILE AND HIS PRODUCT LIST, AND IT WAS 36 MINIMUMS SHORT

**HIS FILE HOLDS 193 MINIMUMS. ONLY 157 WERE SHIPPED.** The 36 missing are
EXACTLY the rows with no part number, because the step that turned his
workbook into `minmax_levels.csv` required a Code and dropped anything
without one. All four flag angles, eighteen RAW track lengths, Cut Down Hinge
#6-#9, Hinge #8-#9, the hollow shaft and a drum. He found it by looking;
nothing in the code could have, because the rows never reached the
repository.

**84 OF HIS 112 PRODUCTS HAVE NO PART NUMBER**, and **161 of the 193
minimums can only be placed by name**. Name matching is the MAIN PATH here,
not a corner - which is the opposite of what the first build assumed.

**THREE ATTEMPTS AT MATCHING BY NAME, and his catalogue killed the first
two:**

1. `name ilike "<the whole row>"` - can never match a VARIANT, whose `name`
   is its template's (`Flag Angle`) while the row says
   `Flag Angle (Black, 5.9")`.
2. Cut the row at its first bracket to recover the template name - and
   `Bottom Bracket ( Pair )` and `End Bearing Plate ( Pair )` are template
   names WITH A BRACKET IN THEM, so the cut lands mid-name. Eight rows.
3. **Parse nothing.** Index every product's own `display_name` - exactly what
   Odoo prints - once, and look the row up in it. `name` is indexed too, for
   single-variant parts. Exact only, never "contains": without a part number
   narrowing the field to a handful of variants, a loose match is picking one
   product out of the whole catalogue.

**REHEARSED AGAINST HIS REAL CATALOGUE before shipping**, by rebuilding his
112 templates (and their variants, inferred from the bracketed suffixes in
his own rows) into 476 products and running the real loader: **193 of 193
placed, none unmatched.** That is the check worth repeating whenever this
file changes - an export of his products plus the workbook is enough to know
the answer before he merges.

A single-value attribute is left out of a variant's name by Odoo, so the
rehearsal skips any dimension with one value; a family that is genuinely
one-colour would need care.

### A NEW MODULE IS NOT INSTALLED BY MERGING (owner, 2026-10-29)

*"im not seeing it in reporting"* - with a screenshot of his Prod showing
Stock, Locations, Moves History and Moves Analysis, and no Min / Max Levels.

**MERGING A BRANCH ONLY UPDATES MODULES THAT ARE ALREADY INSTALLED.** A module
that did not exist before sits in Apps waiting for somebody to install it, and
nothing about a deploy says so. Every new module in this repository has needed
that step; this is the first time it was noticed, because every earlier one was
installed on a dev build first.

**`auto_install: True` DOES NOT FIX IT ON A LIVE DATABASE.** Proved here by
uninstalling the module and running both `-u aa_spring_stock` and `-u base`:
neither brought it back. The auto-install decision is the SQL in
`odoo/modules/db.py::initialize()`, and `load_modules` calls `initialize()`
only when the database **is not yet initialised** - so it fires on a fresh
build and never retro-installs. It is kept for new builds; it is not the
answer.

**SO THE MODULE IS AN APPLICATION**, which is: Odoo's Apps screen filters to
applications by default, so `application: False` makes a module invisible
there unless somebody knows to clear a filter. The one person who would have
to is the one who asked for the screen.

**A MANIFEST KEY WRITTEN TWICE IS SILENT.** The scaffold already carried
`'application': False` and the fix added `'application': True` above it; a
Python dict literal takes the LAST one, so the module installed and reported
`application=False` with both lines plainly visible in the file. Read what
Odoo loaded (`get_manifest`), not what the file appears to say.

To install on Prod: **Apps > Update Apps List**, search *Min / Max*, Install.
Once only - after that it updates with every other module.

### The screen

**Inventory > Reporting > Min / Max Levels**, where he asked for it. It opens
on **Below Minimum**, because "what needs ordering" is the question it exists
to answer; every part is one click away on the Status filters.

**"SHORT BY" IS THE COLUMN THAT MAKES IT USABLE.** Ninety-seven parts are
below their minimum on day one, since the minimums cover 180 doors. A screen
of 97 red rows in no particular order is 97 rows of undifferentiated alarm;
sorted by how far below, the top of it is what to ring the supplier about this
morning.

A report is a DATABASE VIEW and cannot be typed into, so each row has a button
opening its own reordering rule - the minimum he disagrees with is the one he
wants to change there and then. Loading is re-runnable from
`action_load_levels`; the first install does it from `post_init_hook` and sets
`aa_min_max.levels_loaded` so a later update never undoes his edits.

**HIS VENDOR COLUMN IS LOADED TOO** (Iowa Spring, CHI Hardware, Arrow
Tru-Line, Action Industries) onto any part that names NO vendor - Odoo cannot
raise a purchase order without one, and leaving it on the floor means asking
him for the same thing again. **It never overwrites**: a part that already
names a vendor is purchasing's own data, with prices and lead times behind it.

## Spring coil stock (`aa_spring_stock`)

Coils are COIL-<wire>-<I.D.>-<L/R>, in inches, one lot per piece, under
AAM/Stock/Rack (leftover pieces), /Floor (coils in use) and /Boxes (unopened).
A Springs MO reserves, when confirmed, the piece each spring is cut from and
consumes it when done. Order of preference (owner, 2026-10-19): a Rack piece
that is long enough, then the Floor, then the Boxes - the shortest piece that
fits in each. A coil taken from a Box is moved to the Floor once cut. A piece
left shorter than 16" is scrapped; 16" or more stays where it is. A spring
with no matching coil never blocks the order: it is logged as a problem cut.

### HOW LONG THE COIL WILL LAST (owner, 2026-10-28)

*"Spring Engineering already knows the inches every order cuts. I want it to
track the spring wire size and id inventory and send a warning somewhere that
at the current pace of orders being made we will likely run out of material in
x amount of days."*

**NOTHING NEW IS MEASURED.** Both halves were already recorded:
`aa.spring.cut` has logged every spring ever cut - dated, with its wire, its
I.D. and its inches - and the quants hold what is left. The feature is one
division, and all the work was in deciding what the two numbers mean. It is
three columns on `aa.spring.stock.summary` (Inventory > Springs > Spring
Inventory): **Days Left**, **Used / Day** and **Cuts** counted.

Asked where to put the warning he chose **the stock screens and NO EMAIL**
("lets not do emails for now"), and **14 days** as the line.

- **ON SPRING INVENTORY, NOT ON FLOOR / RACK / BOXES.** Days-left is a figure
  per wire and I.D. across every place; on a *Floor* row it would silently
  include Box stock and be a number that does not belong to the row it is on.
- **THE WORSE HAND DECIDES.** A spring takes a LH piece AND a RH piece, so a
  size with a mountain of LH and no RH has run out - the same reasoning as the
  pairs alert. `days_left` is the smaller of the two hands, and **Postgres
  `LEAST` returns the smallest NON-NULL**, which is what makes a hand nobody
  orders drop out of the comparison instead of dragging it to zero.
- **FREE INCHES, NOT INCHES**: `quantity - reserved_quantity`. A confirmed
  order has already reserved the piece each spring is cut from, and counting
  those inches would promise material that is spoken for. The reservation IS
  the planned cut, so this needs no join to the cut log.
- **NO PACE MEANS NO ANSWER.** A size nobody has cut in the window shows
  BLANK - not a warning, not "forever". He asked what happens at the CURRENT
  pace; a warning on a size that never moves is the noise that costs the real
  ones their credibility.
- **A CUT NOBODY COULD MAKE IS STILL DEMAND.** The pace counts `done` AND
  `short` - `short` being an order that wanted that size and found no piece
  long enough. Leaving those out understates the pace exactly when stock is
  tightest. They cannot double-count: a replan unlinks a cut that is not done
  before writing the new one. `planned` is excluded, because its inches are
  already off the free figure through the reservation.
- **JOINED BY PRODUCT, NEVER BY THE LABELS.** `aa.spring.cut` stores
  `inside_diameter` as the pretty label (`2 5/8"`) and `wire` as the code
  (`262`), while the summary groups by `2.625`. Matching those Char columns
  would line up nothing at all; the coil's `default_code` is the one spelling
  both sides already agree on.
- **UTC EXPLICITLY** in the window: `aa_spring_cut.date` is a naive timestamp
  holding UTC, and bare `now()` is a timestamptz that Postgres would cast
  using the SESSION's timezone, sliding the window by however many hours that
  is.

Both numbers are SETTINGS under **Inventory > Configuration > Settings** -
"Warn under (days left)" (`aa_spring_stock.runout_warn_days`, 14) and
"Measure the pace over (days)" (`aa_spring_stock.pace_days`, 30) - read LIVE
by the SQL view, so changing one changes the screen with no module update. A
mistyped value falls back to the default rather than taking the inventory
screen down, the same call as the pickup holidays. The xpath anchor is
`warehouse_setting_container`; **there is no `traceability_setting_container`
block** in Odoo 19's stock settings, which is one install failure.

`runout` lives in the DATABASE rather than in a Python compute, which is the
only reason "Running Out" can be a search filter and the column can be
sorted on.

**IT FOUND A BUG: EVERY SPRING ORDER WAS RESERVING ITS COIL TWICE.** Raising
`move.product_uom_qty` on a confirmed move makes Odoo assign it immediately,
off whichever quant it likes, and `_aa_plan_coil_cuts` then added its own
deliberate line ON TOP - 120" reserved against a 60" demand. **It never lost
material**: the right inches come off at `done`, which the consumption tests
prove. What it did was HIDE GOOD COIL - `_aa_coil_pieces` offers
`quantity - reserved_quantity`, so a piece with plenty left looked too short,
pushing the next order onto the Floor, then the Boxes, and eventually logging
"No piece is long enough" with a full coil on the rack. Odoo's guess at the
lot is now REPLACED rather than added to, since this code has already chosen
the piece by his order of preference.

### THAT "ADJUST PUTS THE COIL ON THE WRONG HAND" BUG DOES NOT EXIST (2026-11-10)

`test_adjust_changes_removes_and_adds_pieces` failed on a clean tree for
weeks - `(2, 0) != (1, 1)` - and this file recorded it as *"an RH coil added
there becomes an LH one ... worth fixing, it corrupts the very stock this
reports on."* **THAT WAS AN INFERENCE FROM A RED TEST AND IT WAS WRONG.**
Nothing was ever corrupted.

Instrumented rather than reasoned about, the quants after the adjustment are
exactly right:

```
COIL-262-2.625-L  lot=TEST-A-L   qty=25.0
COIL-262-2.625-L  lot=TEST-B-L   qty=0.0
COIL-262-2.625-R  lot=262-2.625-1-R  qty=84.0   <- the RH piece, correct
```

while the summary row read back `l_pcs=2 r_pcs=0 l_in=100.0` - which is
60 + 40, **the state BEFORE the adjustment**. `action_apply` and
`_coil_product` were right all along.

**THE FAULT IS THE TEST HELPER, AND `flush_all()` IS NOT ENOUGH.**
`aa.spring.place.summary` is a SQL view, so flushing is needed to get pending
writes where the view's query can see them - that was already there and is
right. But **a view row's ID is derived from what it groups**, so a second
search returns the SAME id and the ORM hands back the field values it read the
FIRST time. The test reads the row to open the dialog, adjusts, reads again,
and gets the stale figures. **Flushing writes OUT does not invalidate what was
cached IN.**

`self.env.invalidate_all()` beside the flush in `row()` fixes every test in
the file: `aa_spring_stock` now runs **0 failed, 0 errors of 30**.

**THE LESSON IS BIGGER THAN THE TEST.** A red test was read as a description
of a bug and written down here as fact, where it sat as a known hazard about
stock integrity that was never real. **Instrument before believing a failure's
story about itself** - the quants were one print statement away the whole
time. And anywhere a SQL-view row is read twice across a write, invalidate as
well as flush.

## THE DEALER'S NOTE REACHES THE JOB (`aa_shop_floor`, owner 2026-10-30)

*"when notes are made on the dealer quick order, i cant see the notes on the
manufacturing page for that order, could you fix that."*

**IT WAS NOWHERE DOWNSTREAM.** The Quick Order has always stored it, into
Odoo's own `sale.order.note` (`aa_dealer_orders/controllers.py`, trimmed to
2000 characters) - but **`mrp.production` has no note field of its own** and
nothing here ever reached back for it. The note sat on the order where only
the office looks. It is still not on the printed Work Order Sheet or the
bench card; he was told.

`aa_order_note` on `mrp.production`, **NOT STORED** - it is a paragraph a man
reads before he builds, with nothing to search or sort on, and an office that
corrects a note wants the correction on the bench's screen at once.

**THE JOB FINDS ITS ORDER TWO WAYS**, as everything here must:
`aa_sale_line_id`, then the Source Document by name - a prepared track job
from Odoo's own route carries nothing else.

**ABOVE THE NOTEBOOK, NOT IN THE SHOP FLOOR TAB.** That page is hidden unless
the job has a shop spec, and "cut the tracks two inches short" matters on
every job there is. A note behind a tab nobody opens is the fault being
fixed. `role="status"`, not `alert`: Odoo's view checker reserves the alert
roles for things that stop what you are doing.

**ITS LINE BREAKS WOULD HAVE BEEN LOST, SILENTLY - and the first fix for
that did not work.** `sale.order.note` is an HTML field, but what the Quick
Order writes into it is the raw contents of a textarea, and in HTML a newline
is whitespace: "cut 2 inches short\nblack track" renders as ONE RUN-ON LINE,
which is how a two-line instruction becomes one wrong one.

The obvious answer - run it through `plaintext2html` when it has no markup -
**fails, and a test found that rather than reasoning**: Odoo's Html field has
ALREADY wrapped the textarea's contents in `<p>...</p>` by the time anything
reads it, newlines and all. So "does this look like HTML" answers yes for
both kinds and tells you nothing.

So nothing is sniffed and nothing is rewritten: the note is wrapped in
`white-space: pre-wrap`, under which a literal newline is a line break and
real markup is still markup. Both kinds come out right.

### AND IT WAS ON THE WRONG SCREEN (owner, 2026-10-30)

*"i dont see the note, could you put it on this tab and on the work order
sheet as well"* - with a screenshot of **W/O #299**, open on its **Note** tab.

**HE SAID "THE MANUFACTURING PAGE" AND I DECIDED WHICH MODEL THAT WAS.** The
first build answered `mrp.production`, which is a defensible reading of the
words and the wrong one: the screenshot shows Check Availability, Validate,
Source and Destination Location, PO Number and Source Document - that is a
**`stock.picking`**, shown under Manufacturing > Work Orders, which is the
screen the shop actually works off. The note went on a record he never
opens, and every test passed. **The same mistake as the sticker's host: the
picture settles what the words cannot.**

So `aa_order_note` is on `stock.picking` too, and the rule is in ONE place -
`readable_note()` in `work_order_sheet/models/order_note.py`, which
`aa_shop_floor` imports (it already depends on this module). Two copies of
"how a dealer's note is made readable" is how one of them comes to lose its
line breaks again.

**ON THE NOTE TAB HE POINTED AT, ABOVE ODOO'S OWN `note`, AND NOT INTO IT.**
The transfer's own note stays the shop's to write in - *"Packed by Michel"* -
and copying the order's words into it would leave two of them, the one on the
transfer going stale the moment the office corrects the order. NOT STORED, for
the same reason as the job's.

**AND ON THE PRINTED SHEET**, which is the half he had to ask for twice: the
cover in the shop's own red under the PO, and a compact NOTE box on EVERY
station page, for the same reason the door's size and the PO are repeated -
the sheet is split up and handed out, and "cut the tracks two inches short"
is for whoever is cutting the tracks. `t-set` at ARTICLE scope beside `po`,
`sections` and `door`, never inside the cover: the station pages are its
siblings.

An order with no note prints no heading rather than an empty box.

### Spring boxes (owner, 2026-10-19)

Springs come in big supplier boxes and stay boxed until the floor has room; box
coils are used last. Each numbered box (`aa.spring.box`) is its own location
under Boxes (`AAM/Stock/Boxes/Box 3`) and can hold several wires / I.D.s. Coils
are added per line (I.D., wire, LH and RH count; one 84" lot each, named
`BOX<n>-<wire>-<I.D.>-<hand>-NN`), moved down to the floor a chosen number at a
time, and a box is removed only once it is empty. Floor, Rack and Boxes are
shown on ONE page, a fold-out group per place (owner, 2026-10-19: not separate
menus) - `aa.spring.place.summary`, menu "Floor / Rack / Boxes". Anything that asks "is this a
box coil" must use `place_of()`, never `location.name == "Boxes"`.

### "UNINSTALLABLE" IS A VERSION REFUSAL, AND IT NAMES NO REASON (owner, 2026-11-02)

*"i see the module in the app page but its not letting me install it ...
Status? Uninstallable"* - with the three dependencies showing *Not Installed*,
which is a red herring: that is simply what an uninstalled dependency says,
and Odoo would have pulled them in.

**THE SECOND PROJECT RUNS ODOO 20.** The carved module shipped with
`"version": "19.0.1.0.0"`, and `odoo/modules/module.py` does:

```
if manifest['installable'] and not check_version(version, should_raise=False):
    manifest['installable'] = False
```

`check_version` passes only when the version STARTS WITH the running series,
and `adapt_version` returns a FIVE-part version unchanged - so `19.0.1.0.0`
fails on `20.0` and the module is greyed out. **A THREE-part version is
PREFIXED with the running series** (`1.0.0` becomes `20.0.1.0.0`), which is
why `spring_calculator` now ships as `1.0.0`. Proved here: Odoo 19 recorded
it as `19.0.1.0.0` and installed it.

**THE TRADE IS WRITTEN DOWN IN THE README**: Odoo will no longer refuse the
module on a series it was not written for. That refusal was worth little -
it names no reason anywhere on the screen, which is exactly why this took a
round trip - and it is worth less than being able to install and read a real
traceback.

**WHAT IS NOT KNOWN, AND MUST NOT BE GUESSED AT: Odoo 20.** This container
holds the Odoo 19 source and nothing later, and the model's training predates
20's release. The module is Odoo 19 code. The three things most likely to
need attention are named in the README - `type="jsonrpc"` (new in 19),
`website._get_and_cache_current_cart()` / `._create_cart()` (new in 19,
replacing `sale_get_order`), and `is_storable` (18+). **Install on a
DEVELOPMENT branch and let the errors say what else.** Do not write
speculative Odoo 20 changes from this build; there is nothing here to check
them against.

**AND IT MEANS THE TWO PROJECTS ARE ON DIFFERENT SERIES**, which the "one
source" arrangement did not anticipate. For now the generated module is one
file set that installs on both; the day 19 and 20 genuinely need different
code, the generator grows a `--series` option rather than the folder being
forked by hand.

#### ODOO 20 REMOVED `get_param`, AND THAT IS THE ONLY BREAK (owner, 2026-11-02)

Installing on his Odoo 20 project died in the `<function>` call that seeds
the rates:

```
AttributeError: 'ir.config_parameter' object has no attribute 'get_param'
```

**Odoo 20 replaced the generic `get_param`/`set_param` with TYPED accessors** -
`get_str`, `get_float`, `get_int`, `get_bool` and matching setters. Read off
the Odoo 20 source on GitHub, not guessed: there is no Odoo 20 in this
container and the model's training predates its release, so **the way to
answer a question about a series you cannot run is to fetch its source.**

**THREE OTHER THINGS WERE CHECKED THE SAME WAY AND HAD NOT CHANGED**, which
is worth recording so nobody looks again: `type="jsonrpc"` is still a valid
route type in 20 (`JsonRPCDispatcher`), `website._get_and_cache_current_cart()`
and `._create_cart()` still exist, and `is_storable` is still on
`product.template`. Two of those were my own predictions in the previous
entry, and both were wrong - predicting what a version changed is not the
same as reading it.

**A SHIM, NOT A MIGRATION TO THE NEW API**, and the reason is testability:
the equivalence tests that prove the carve correct can only run beside the
original, which is Odoo 19. A module that installs only on 20 is a module
whose maths nothing checks. `spring_calculator/compat.py` is `config_rate()`
and `set_config_rate()`, keyed on `hasattr`.

**READ IT THE WAY IT IS WRITTEN.** Both parameters back **Float** fields, and
Odoo 20's own settings page writes them with `set_float`; reading a float row
back with `get_str` returns `INVALID_VALUE`, which becomes the default and is
INDISTINGUISHABLE FROM A DELETED PARAMETER - which the engine deliberately
turns into "call us". So the shim uses the float accessors on 20. A test
asserts the round trip, and another that a rate of ZERO still reads back as
zero rather than as absent.

**ODOO 20 ALSO FIXED THE ZERO BUG** the original works around: `set_float`
converts only `None` and `False` to None, and `0.0 is False` is False, so a
deliberate zero is stored. The workaround is kept for 19 and is harmless on
20.

#### AND THEN OWL 3, WHICH IS WHY PROJECT 2 IS ON ODOO 19 (owner, 2026-11-02)

With the module finally installed on his Odoo 20 build, the backend action
threw `TypeError: useState is not a function`.

**ODOO 20 SHIPS OWL 3**, a breaking rewrite of the UI framework. The Odoo 20
DOCUMENTATION still shows `useState` and is lagging; the SOURCE does not use
it - `addons/web/static/src/core/dropdown/dropdown.js` imports `signal`,
`useProps`, `immediateEffect` and `@web/owl2/utils`, and that last is Owl 3
utilities rather than an Owl 2 shim (it exports `render`, `onWillRender`,
`useLayoutEffect`, `useEnv`, `useSubEnv` and nothing like `useState`). **Read
the source, not the docs, when a version is new.**

Measured against the calculator rather than guessed at:

- `useState` x4 - removed, replaced by `proxy`
- `t-esc` x41 - removed, replaced by `t-out` (which also works in Owl 2)
- `useEffect` x1 - signature changed, no second argument
- **`t-model` x9 - now takes a SIGNAL**, not reactive state

**THE LAST ONE IS WHY IT IS A MIGRATION AND NOT A PATCH.** Those nine
bindings are the calculator's whole input surface - weight, drum, lift, wire,
spring I.D., cycles, pitch - and moving off `useState` changes how state is
read in every one of 4,449 lines. Owl 3 signals do not run on Owl 2, so doing
it would FORK the calculator permanently by series, and **this container can
only ever test the 19 half**: it would be a blind rewrite of the engine that
prices his springs, with him finding out what broke.

So he was given the choice and took the cheap one: **project 2 moves to Odoo
19**, which project 1 runs anyway. Odoo.sh puts it under the branch's
**Settings > Odoo version**. A brand-new project with no data is a rebuild,
not a migration.

**NOTHING OF THE ODOO 20 WORK IS WASTED OR REVERTED**: the series-less
manifest version and `compat.py` both stay, because both are harmless on 19
and both are blockers already cleared if Odoo 20 is ever revisited. What is
NOT cleared, and is written down above so nobody re-derives it, is Owl 3.

#### THE VERSION BELONGS TO THE BRANCH, NOT THE CODE (owner, 2026-11-02)

*"i cant change the odoo version on staging or release, wont that cause
problems when trying to merge into those branches?"* - and he is right, which
makes "put project 2 on Odoo 19" the wrong answer.

**Odoo.sh's "Odoo Version" is a DEVELOPMENT-BRANCH-ONLY setting** - its own
documentation: it "can be changed for each build, **but not for production**",
and exists to test upgraded code while production is still on the old series.
**"Merging a staging branch into production merges only the source code."**
So the version does not travel with a merge: put 19-targeted files into a 20
staging branch and staging rebuilds on **Odoo 20**, failing exactly as before.
A dev branch at 19 is a sandbox, not a route to production.

**PROJECT 2 IS AN ODOO 20 PROJECT AND CANNOT BE WALKED BACKWARDS.**

**AND THE MIGRATION WAS NOT AS BAD AS I SAID.** `t-model` is a convenience,
not a necessity: the same inputs bind explicitly with `t-att-value` and an
event handler, which is plain Owl and works in BOTH versions. That turns a
blind fork into four changes that can each be proved on Owl 2 here. Three are
now done, in the GENERATOR so they survive a re-sync:

- `t-esc` -> `t-out`, all 41. **Owl 2's compiler implements both** and Odoo
  19's own templates use `t-out` 98 times - checked, not assumed.
- `useState` -> `OWL2 ? owl.useState : owl.proxy`, a runtime feature test.
- `useEffect` -> the same test drops the second argument on Owl 3.

**THE NINE `t-model` BINDINGS ARE STILL OPEN**, and seven are on `<select>`,
where `t-att-value` sets an attribute and does NOT select an option - and the
state is written programmatically too (the engine recommends a wire), so the
selection must follow state rather than only drive it. That answer cannot be
checked from a container that has only Owl 2.

**CHROME IS TOO UNRELIABLE HERE TO VERIFY ANY OF IT.** At load 25-30 the
server itself fails with `RuntimeError: can't start new thread` in
`server.py`, the page returns `net::ERR_EMPTY_RESPONSE`, and the browser test
reports "the calculator never mounted" - which is INDISTINGUISHABLE from a
real failure. What was verified instead: the module installs, 24 tests pass,
and the SERVED bundle carries the feature test, the `proxy` fallback, the
component registration and the compiled `t-out` template.

**SO THE WORK BELONGS ON PROJECT 2'S OWN CONTAINER** - owner's idea, and a
better one than mine: *"if i use claude on the other project would it be able
to fix it there?"* An agent there has the **Odoo 20 source on disk and a real
Odoo 20 database**, so it can read and TEST what this build can only fetch
off GitHub. `spring_calculator/README.md` now carries the brief, including
the one rule that matters: **the module is GENERATED, so a fix made only in
project 2's repository is undone by the next re-sync** - it has to come back
as a diff and be folded into the generator.

### DUPLEX ACCURACY: THE TABLE IS DERIVED, NOT WRITTEN (owner, 2026-11-09)

*"we need to improve the accuracy of duplex springs even if they give
warnings that wouldnt make them purchasable"* - with a screenshot of a door
we got wrong: 12' x 14', 1067 lb, 2 springs, D525-216, r15, 10,000 cycles.
Reference 32.25" / 33.25"; we said 31.00" / 32.00", **1.25" short on both**.

**THE CALIBRATION TABLE IS COMPUTED FROM THE READINGS, NOT MAINTAINED BY
HAND.** `dev/derive.mjs` fits it from `dev/corpus.json` plus any
`dev/pulled*.json`; `sh dev/apply.sh` derives and installs it. Its own
header says so: *"a new pull improves the table by re-running this rather
than by editing JavaScript."* **Never hand-edit the rungs.**

**THE FIRST THING TO CHECK IS WHETHER THE INSTALLED TABLE IS STALE**, and on
2026-11-09 it was not: `apply.sh` changed **zero lines**. So 10,776/11,049
(97.53%) was the model's ceiling on the data then held, not neglect.

**SO THE FIX WAS DATA, NOT CODE.** His reading went into the corpus, the
table was re-derived, and his door now returns 33.25"/32.25" exactly. Score
10,777/11,050 - the same 273 failures, one more reading covered. One
reference reading fixes one door and does not move the percentage.

**A PLAUSIBLE RULE THE DATA KILLED, and the reason to always check.** 203 of
the 273 failures are LENGTH with the wire already right, and five of the
two-spring ones landed on a whole inch where the reference wanted a quarter.
`duplexSnapToGrid` already lifts whole inches to the quarter above - but only
at 3+ springs - so extending it to 2 looked obvious. **The corpus refutes
it**: at 2 springs the reference uses 4,816 whole inches AND 2,296 quarters.
At 3 and 4 it is 6 and 2 whole inches against 4,262 and 3,090. The rule is
real at 3+ and false at 2; shipping it would have broken thousands of
readings to fix five.

**WHERE THE REMAINING ERROR LIVES.** The bonus is keyed on (spring count,
floor of active length, frac). On the worst rung, `0.2625/0.2253`, there are
**11 readings where the same (count, floor, frac) carries a different
reference answer** - so no refit in those three variables can ever reach
100%. `derive.mjs` names the weak groups itself: `0.2625/0.2253` is
non-monotonic in frac at 2 and 4 springs, and `0.3625/0.295 at 2 springs` -
the owner's rung - cross-validates at only **90.6%** over 32 readings, which
is why roughly one door in ten there is wrong.

**WHAT WOULD ACTUALLY MOVE THE NUMBER**: more reference readings on those
rungs, which only the owner can pull. `derive.mjs` prints the groups and even
says where to sweep ("in steps of 6 lb or less").

**THE DRIFT ALARM WORKED.** Changing the engine made
`tools/build_spring_calculator.py --check` fail at once, naming the stale
file. Regenerating is part of any engine change.

#### PULLING FROM SERVICE SPRING, AND WHAT A CAMPAIGN NOW YIELDS (2026-11-09)

Owner: *"why dont you just use my ssc account to obtain the data yourself"* -
and the tooling for it was already written. `dev/pull.mjs` reads credentials
from **`~/.ssc-credentials` only** (never the command line, the environment or
the repo), goes one request a second, caps at 400, and prints neither value.
`dev/rung-target-sample.mjs` aims a draw at the starved rungs and
`dev/rung-campaign.sh` runs generate/pull/import batch by batch under a lock.

**THE CONTAINER IS EPHEMERAL, SO THE CREDENTIALS AND `dev/sweeps*.json` ARE
GONE AFTER EVERY REBUILD** - both are gitignored, which is right. The
`garageDoorLineId` the API requires (`5a06c4b3-c798-459e-bba2-a6c857eebb0b`)
went with them, and was recovered from `dev/biased-soft-weightonly.json`,
which is a committed pull output and carries its own `input`. Look there
first rather than crawling the site - the SPA does not expose it.

**THE PIPELINE WAS PROVED ON ONE REQUEST BEFORE ANY VOLUME**: the owner's own
1067 lb door, which came back 0.295"/32.25" and 0.3625"/33.25" - exactly his
screenshot, confirming the credentials, the endpoint, the parsing and my
reading of his screenshot in one go.

**BATCH V13: 400 REQUESTS, 21 NEW READINGS, ACCURACY UNCHANGED.** 379 were
rejected by the importer as *"already in corpus (same inputs)"*. Score went
10,776/11,049 to 10,797/11,071 - **97.53% both times**.

**I CONCLUDED FROM THAT THAT THE CORPUS WAS SATURATED. IT WAS NOT, AND IT WAS
NOT THE DEDUPE EITHER.** Both readings were wrong and the real cause is
below. The lesson is in the shape of the mistake: two sets that look like
they disagree, where one of them is a *message* rather than a measurement.

##### THE SAMPLER'S RANDOM GENERATOR HAD COLLAPSED (2026-11-09)

Five tools carried this line by copy-paste:

```
seed = (seed * 1103515245 + 12345) & 0x7fffffff;
```

**IT IS NOT AN LCG.** `seed * 1103515245` reaches 2.4e18 and a double is
exact only to 9.0e15, so the low bits are discarded on **every step** - the
state itself is up to 2^31, so this is not about a large starting seed. The
sequence falls into whatever short cycle the rounding lands in, and the
cycle length depends on the seed unpredictably. Distinct values in 30,000
draws, over the 28 seeds this repository has used:

```
seed 20261009      17,690      seed 61006         10,547
seed 202610081006  13,039      seed 202610081014  10,936
seed 202610081013     *318*
```

`rung-campaign.sh` builds its seed as `2026100810$I`. **V13 drew the one
seed in the set that collapses**, so 30,000 sampled geometries became a few
hundred and its 400 cases held **21 distinct doors**. The other 379 were
repeats of other rows *in the same file*. Had the batch been numbered 12 or
14 this would still be undiagnosed.

**AND THE IMPORTER'S WORDING IS WHAT MISLED THE DIAGNOSIS.** It kept ONE
`have` set, seeded from the corpus and added to as rows were taken, so a row
duplicated *within the pull* was reported as *"already in corpus"* - a
sentence about the corpus being full. It now counts and names the two apart,
because they are different faults with different fixes: one means stop
pulling, the other means the sampler is broken and the requests were wasted.

**THE YARDSTICKS ARE UNHARMED, CHECKED AND NOT ASSUMED**: the
`eval-validation` draws are 380/380, 380/380 and 400/400 distinct. They are
saved DATA and never re-generated, so every accuracy figure ever quoted off
them stands. V13 is the only spoiled batch.

**THE FIX IS `Math.imul`** (exact int32, wrapping - the arithmetic these
constants were chosen for), in **ONE** copy at `dev/rnd.mjs`, imported by all
five samplers. The same 28 seeds then give 30,000 distinct out of 30,000,
worst case. **The ref-state.mjs lesson a second time**: a thing five tools
each keep their own copy of is wrong in all five at once, where no single
tool's tests can see it.

**THE DIVISOR IS `2**31`, NOT `2**31 - 1`.** Dividing by `0x7fffffff` returns
exactly 1.0 at the top of the range, so `pick()` read one past the end of its
array and returned `undefined` - a case with no drum in it. One chance in
2^31 per call: a bug waiting for a campaign big enough to find it.

**THREE GUARDS SO IT CANNOT RECUR QUIETLY.** The sampler keeps a `drawn` set
*separate from* `held` (`held` answers "do we own this reading"; nothing
answered "have I already put this one in the basket"); it **REFUSES TO WRITE
a sweep whose cases are not distinct**, before a single request is paid for,
asserting the sweep rather than the generator so it would have caught V13
whatever the cause; and the importer names the two duplicate kinds apart.

##### BATCH V14: 400 REQUESTS, 400 READINGS (2026-11-09)

The first campaign after the fix, and what V13 should have been:

```
V13 (collapsed)   400 requests ->  21 readings -> 97.53%
V14 (fixed)       400 requests -> 400 readings -> 97.63%
```

Nothing rejected. **The refit predicted all 400 new doors correctly AND
fixed two old ones** - failures went 274 to 272 while the corpus grew by 400,
so coverage was not bought with old accuracy. Score 10,797/11,071 to
**11,199/11,471**. Golden unmoved (725 byte-identical), 18 invariants pass.

Seven starved rungs fed: `0.4062/0.331` 172 -> 277 with its two-spring split
rebuilt (`from` 26 -> 59), `0.3437/0.283` 231 -> 320, `0.331/0.273` 251 ->
319, `0.3938/0.3125` 276 -> 319, `0.295/0.2437` 266 -> 320, `0.295/0.2343`
299 -> 320.

**AND IT GAVE THE OWNER'S OWN RUNG NOTHING, WHICH IS THE FINDING.** His
1067 lb door is on `0.3625/0.295`, which still holds **120 readings**. The
allocator ranks by traffic/need - how often a real door lands on a rung over
how short it is - and his rung has **traffic 4 of 31**, second lowest in the
validation sets. Needing 200 readings it scores 0.02, sorts dead last, and is
reached only once every common rung is full. **It never will be.**

That rule is right on its own terms: it is why `0.2625/0.2253` holds 1,199
readings on traffic 122, and why the rung beside his (`0.3625/0.283`) holds
322. His is the hole in the table - and it is exactly the 90.6%
cross-validation over 32 readings recorded above, explained rather than
merely measured.

**SO THE NEXT BATCH AIMS ALL 400 AT `0.3625/0.295` AND IGNORES TRAFFIC.**
Same cost, pointed at the door he actually sent a screenshot of. The
allocator needs an override; traffic weighting cannot get there.

##### BATCH V15 AIMED AT HIS OWN RUNG, AND IT GRADUATED (2026-11-09)

`RUNGS=0.3625/0.295` is the override written for this: candidates come from
the NAMED rungs rather than the ones the validation sets visit, ordered by how
starved each is. The default traffic ranking is untouched - it is right for
raising the average and cannot ever fix one man's door.

It cost **200 requests, not 400** (exactly what the rung needed to reach the
same target of 320), 200 of 200 accepted, zero warnings, and **the wire was
right on all 200** - the error here was only ever length.

    rung 0.3625/0.295:  n 120 -> 316,  two-spring fit 32 -> 97 readings

**IT IS GONE FROM EVERY WEAK LIST.** `derive.mjs` named it before at 90.6%
cross-validation over 32 readings; it now appears **zero** times in those
diagnostics. His door still returns the reference exactly (0.295"/32.25",
0.3625"/33.25") through a full refit, which is the point - the earlier match
was one reading propping up one door.

Global 11,199/11,471 -> 11,393/11,671 (97.63% -> 97.62%) with **old failures
unchanged at 272**: nothing regressed, and the dip is 200 deliberately hard
doors joining the denominator. **This batch bought coverage, not a headline.**

##### THE HEAVY HALF OF THE TABLE IS UNFITTED, AND THE SAMPLER CAUSED IT

Measured over the 278 remaining failures rather than guessed: **268 are
LENGTH with the wire already right**, and **209 sit on wire >= 0.4687 across
49 groups, nearly all failing 100%** - every `0.625/*` group fails every
reading it has, on 2 to 27 readings each.

**THE CAUSE IS STRUCTURAL AND IT IS THE OWNER'S OWN SENTENCE.** A door heavy
enough to need 0.4615" wire ALWAYS trips *"wire size exceeds 0.4375 maximum
for the outer spring inside diameter, Service Spring will not make it"* - so
`rung-target-sample.mjs` discarded every one, its filter being *any* non-info
warning. That is a note about what the shop can SELL. He asked for accuracy
*"even if they give warnings that wouldnt make them purchasable"*.

Doubly unreachable, in fact: the hi-lift drums carry **no DRUM_LIMITS entry**,
so the `?? 750` fallback capped them below where heavy wire even begins. And
their traffic is **0**, so the default allocator could not have chosen them
either.

**`SOFT=1` KEEPS NON-PURCHASABLE DOORS AND STILL EXCLUDES TWO THINGS**, each
for its own reason: **red** (here "assembly too long for the door", which is
a different door rather than a different spring), and **the drum-weight
warning**, because the engine CLAMPS weight to the drum's rating - so the
request would ask the reference about a heavier door than we computed. That
is a corrupt reading, not an unsellable one. Soft mode samples to a generous
ceiling and lets that warning set the real limit, so no number is invented.

**EXPECT A LOWER YIELD AND DO NOT BE SURPRISED BY IT**: 57% of heavy corpus
readings are answered cleanly by the reference against 90% for ordinary
doors, and a flagged reading teaches the wire but not the length. 57% of
something beats 100% of nothing, which is what these rungs get today.

##### BATCH V16 PULLED THEM, AND THE ANSWER WAS NOT WHAT EITHER OF US EXPECTED

337 requests on the seven heavy rungs, SOFT mode. **ZERO came back clean** -
not 57%, zero. I had estimated 57% from the heavy readings already in the
corpus, which arrived through differently-built sweeps and were the wrong
population to generalise from. **Ten requests would have said the same thing
as 337. Probe before spending.**

**THE REFERENCE DISCLAIMS ITS OWN ANSWER ON THESE DOORS**, in its own words:

```
897x  "Only spring lengths between 0 and 96" are recommended"
337x  "Wire size exceeds 0.4375 maximum for the outer spring inner diameter"
312x  "Wire size exceeds 0.4062 maximum for the inner spring inner diameter"
166x  "Only spring lengths between 0 and 120" are supported"
```

229 of the 337 complaints mention LENGTH. Most of these doors want two
springs each over 96". So **the "209 heavy failures at 100%" were never a
data shortage** - we were scoring the model against numbers Service Spring
will not stand behind. There is no data to buy there, and no further heavy
pull should be run for LENGTH.

**BUT I WAS WRONG THAT THE BATCH BOUGHT NOTHING, AND THE MEASUREMENT SAID SO.**
Failures went **278 to 262** and the score 97.62% to **97.82%** - the largest
single-batch gain of the session. All 337 new readings reproduce AND **16 OLD
failures were fixed**, because a flagged reading's WIRE and CYCLE figures are
sound even where its length is not, which is exactly what `import.mjs` says
in its own comment and what I talked myself out of. Golden unmoved (725
byte-identical), 20 invariants pass.

**THE REAL PRIZE IS A HONEST WAY TO STATE THE ACCURACY**, because "97.8%"
averages in doors nobody can get a trustworthy answer for:

```
group                                 readings   exact   wire-right
CLEAN (reference stands behind it)      10172    98.3%       99.5%
flagged, under 96"                       1218    94.7%       97.5%
flagged, 96-120"                          384    91.4%       98.4%
flagged, over 120"                        234    43.2%       97.9%
```

**INSIDE THE SUPPORTED ENVELOPE THE CALCULATOR IS 98.3% EXACT AND PICKS THE
RIGHT WIRE 99.5% OF THE TIME.** Nearly the whole shortfall is the 234 readings
past 120", where the reference has already given up. **Quote the clean
figure**, and note that the WIRE is right 97.9-99.5% everywhere, in the
envelope and out of it - only LENGTH degrades, and only where the reference
disclaims it. `/home/odoo/logs/envelope.mjs` in this session computed that
split; it is worth rebuilding as a committed tool if the question returns.

Of what remains, 311 are "wire right, length wrong" and 97 are "wire wrong"
(a stricter count than replay's 262 - it asserts both lengths on every
reading, including those past 120" that replay leaves alone).

**SO THE DUPLEX ACCURACY WORK IS DONE UNTIL SOMETHING CHANGES.** What is left
is doors the reference refuses to answer, plus `0.2625/0.2253` where it gives
different answers for identical inputs - both already documented as
unfixable with more data.

##### HOW ACCURATE IS THE SPRING HE ACTUALLY SELLS? (owner asked, 2026-11-10)

*"are standard springs 100% accurate? how accurate are duplex springs?"*

**THE 725-CASE GOLDEN SNAPSHOT DOES NOT ANSWER THAT, AND IT HAD BEEN QUOTED AS
IF IT DID.** It proves nothing MOVED; it says nothing about being RIGHT.
`dev/single-external.mjs` says so in its own header. Measured against the
reference instead, on CLEAN readings only:

```
                            n    wire    length   weight
the three IDs SOLD        216   99.5%    100.0%   100.0%
all clean Single          275   99.6%    100.0%   100.0%
```

**LENGTH AND WEIGHT ARE PERFECT. ONE reading of 275 takes the wrong wire** -
and over all 557 Single readings it reads 98.6%, which is the same envelope
distortion as duplex: the flagged ones drag it.

**THE ONE MISS IS A CORNER OF THE DRUM**: 5 1/4", D400-144, 3 springs, r15,
**750 lb at 144"** - which is EXACTLY that drum's maximum weight AND exactly
its maximum height, both at once. Reference 0.3065", ours 0.295" - one step
**LIGHTER**, which is the under-sprung direction. **Not acted on**: one
reading is what the duplex snap-to-grid lesson above was about.

**DUPLEX, IN THE ENVELOPE: 10,172 readings, 178 failing = 98.25%**, of which
55 are wire and 123 length-only.

**AND THE THING HE SELLS IS THE LESS MEASURED OF THE TWO** - 275 clean Single
readings against 10,172 duplex. That is the imbalance worth fixing, not the
percentages.

###### A FINDER THAT INVENTED ITS OWN FIELD NAMES

My first attempt to locate that miss reported **0 clean readings** where
`single-breakdown.mjs` reported 275. It used `i.springId` and
`c.singleWireSize`, neither of which exists - the real names are
**`i.innerDiameter`** (through `ID_TEXT`) and **`c.recommendedWire`**, and the
reference's spring is `d.outerSpring || d.innerSpring`. Copying the working
tool's extraction made the two agree. **The ref-state.mjs rule again: a tool
that measures what another tool already reports must be checked against it
before its findings are believed.**

###### THE SINGLE GAP BATCH: 249 REQUESTS, 67 CLEAN, 100% ON ALL OF THEM

`dev/single-gap-sample.mjs` aims at the slices nobody had measured and stamps
every case `eval: true`, so **derive.mjs can never fit them** - a yardstick,
not training data. `dev/eval-single-gap-seed20261110.json`.

**67 clean readings, and the model is 100% on wire, length AND weight across
every slice of them** - all three sold IDs, all five drums including
`525-54HL` and `D800-120` which had **never been drawn for Single at all**,
hi-lift to 119", doors to 20 ft, one to four springs, every cycle target.
That is an independent confirmation on data the fitter has never seen, and it
takes Single's clean evidence base from 275 to 342.

**ONLY 67 OF 249 CAME BACK CLEAN, AND THE REASON IS THE SAME ENVELOPE**:

```
147x  "Torsion assembly will be too long for a 216 " wide door!"
 82x  "Only spring lengths between 0 and 120" are supported"
 42x  "Only spring lengths between 0 and 96" are recommended"
```

216" is ALREADY the widest door the box allows, chosen in that sampler for
exactly this reason - and tall heavy multi-spring doors still overrun it. **So
the Single "gaps" are thin because the reference cannot answer them, not
because nobody asked.** The same conclusion as the heavy duplex rungs, reached
independently. Expect roughly a quarter of any future tall/hi-lift Single draw
to be usable.

**NOTE `pull.mjs` PRINTS `error` FOR ANY NON-SUCCESS STATUS**, which looked
like 148 transport failures mid-run and was nothing of the kind: all 249 got
real answers and the output carried **zero** `error` fields. Read the output
file, not the progress line.

##### MORE BONUS LEVELS STILL DO NOT PAY, RE-MEASURED ON 4x THE DATA

`LINE_LEVELS` defaults to 2 and the comment above it records the experiment
being rejected twice - but **last measured 2026-10-05 on 3,181 readings**,
where the corpus now holds 12,008. Extra capacity overfits less as data grows,
so that conclusion was stale rather than wrong, and it costs only CPU to
re-ask. On the never-tuned validation sets:

```
LINE_LEVELS=2  (installed)   520/531 = 97.93%
LINE_LEVELS=3                507/531 = 95.48%
```

**Worse by 2.45 points** - a bigger loss than when first rejected. Table
reverted. The question is now settled on four times the data; do not re-ask it
without a new reason.

**AND THE BIGGEST REMAINING DUPLEX CLUSTER IS NOT A DATA PROBLEM.** 32 of the
178 in-envelope failures sit on `0.295/0.2437 at 2 springs`.
`dev/group-shape.mjs` on it shows why:

```
levels: -1:2   0:84   0.25:2   1:26   1.25:62
```

**FIVE bonus levels where the fitter allows at most three**, and at floor 12,
frac 0.96 the reference gives bonus **-1 AND +1 for the same inputs**. Model
capacity plus reference noise - which is why V14's 54 readings on that rung
changed nothing, and why no further pull should be aimed there.

##### "ARE YOU SURE YOU CANNOT IMPROVE ACCURACY ANYMORE?" - NO (owner, 2026-11-10)

He pushed back on being told the duplex work was finished, and he was right
to. **I had over-claimed twice**, and the measurement that settles it is this
split of the 177 in-envelope failures:

```
wire wrong                             54
length wrong, key CONTRADICTS itself   18   <- genuinely unfixable
length wrong, key is UNAMBIGUOUS      105   <- WINNABLE
```

**ONLY 18 ARE REFERENCE NOISE.** The entry above implies most of the
remainder is - it is not. For **105** readings the reference gives ONE answer
for those exact inputs and the model still gets it wrong, which is the FITTER
leaving them, not the data. `/home/odoo/logs/winnable.mjs` computed it; worth
rebuilding as a committed tool.

**THE CONTRADICTIONS WERE COUNTED RATHER THAN ASSUMED**: of 9,188 distinct
(rung, springs, floor, frac) keys, **16** carry more than one reference
answer, over 35 readings. And no single input explains them - inside those 16
groups the height varies in 15, the weight in 14, cycles in 13, drum and
radius in 11 - so there is no obvious missing fourth variable, which is the
thing the previous entry said was needed and never went looking for.

Where the 105 sit: **28 on `0.295/0.2437 2spr`**, 11 + 4 + 4 on
`0.2625/0.2253`, 9 on `0.289/0.2343 2spr`, 6 on `0.3625/0.295 2spr`, and 39
spread over groups of one or two.

###### AND THE CAPACITY EXPERIMENT, ASKED PROPERLY THIS TIME

The `LINE_LEVELS` verdict above was reached by raising capacity for EVERY
group, which most groups do not want - they take two levels and extra freedom
only lets them chase noise. The groups carrying the error are the opposite
case, and **"raise it everywhere" and "raise it only where the fitter has
given up" are different experiments.** Only the first had ever been run.

So `LINE_LEVELS_MAX` tries 2 first - any group that fits today is fitted byte
for byte as before - and reaches higher only where 2 returns nothing. The
ordering search's hard cap of 3 was lifted with it, since above 3 a group fell
to `fitLineAnyLevels`, which insists on BONUS order, and the five-level group
runs 0 -> 1.25 -> 1 in frac: it failed on both paths and memorised bands.

```
baseline (2 levels)        520/531 = 97.93%
per-group fallback to 5    509/531 = 95.86%
```

**IT LOSES BY 2.07 POINTS**, moving 18 rung lines. So the original verdict
stands and the reasoning behind it is now sound. A perfect fit is an
IN-SAMPLE criterion; with four or five free levels one is easy to find and
generalises worse than the bands it replaces, and on a group that size the
cross-validation gate has little left to validate against.

**THE 105 REMAIN WINNABLE, BUT NOT BY MORE LEVELS.** That would take a
different functional form rather than more freedom in this one. The flag is
kept off by default so the measurement is one word to reproduce. **Do not
re-run either capacity experiment without a new idea about the form.**

##### THE 54 WIRE MISSES ARE A THRESHOLD, NOT A MODEL (2026-11-10)

Every accuracy session so far has been about LENGTH. The 54 in-envelope WIRE
misses had never been looked at, and they turn out to have a single clean
mechanism.

**THEY ARE ALL EXACTLY ONE STEP ON THE LADDER, AND SYMMETRICALLY SO**: 27
softer than the reference, 27 stiffer. A symmetric error is not a rule facing
the wrong way - it is a boundary being crossed in both directions, so no shift
of the threshold can win. Shifting it trades 27 for 27.

**THE PHYSICS IS SOUND, AND THIS IS THE MEASUREMENT THAT SHOWS IT.** On a wire
miss our cycle figure describes OUR pair and the reference's describes ITS
pair, so comparing them compares two different springs - 21.65% median, which
is an EFFECT of the miss and was nearly reported as its cause. The
non-circular test is to run OUR cycle model on THE REFERENCE'S OWN pair:

```
                                 median abs err   within 1%   within 5%
where we picked the same pair          1.85%         28.0%       85.5%
where we picked a DIFFERENT pair       1.02%         50.0%      100.0%
```

**OUR CYCLE MODEL IS MORE ACCURATE ON THE MISSES THAN ON THE HITS**, and the
reference's pair is a candidate we considered in **all 54** cases. So nothing
is wrong with the cycle maths or the ladder - only with which candidate the
rule selects.

**AND THE MISSES ARE THE MARGINAL DOORS**, which is the mechanism:

```
                     |margin| from the target        within 2%
                   p10      median      p90         of threshold
wire correct       1.7%      12.7%     61.8%           11.2%
wire MISSED        0.0%       6.4%     47.9%           50.0%
```

Selection takes the softest candidate whose life reaches the target. **Half
the misses sit within 2% of that threshold against 11% of the hits**, and our
estimate of that quantity carries about 1% error - which is enough to flip a
candidate sitting on the line, in whichever direction the error happens to
fall.

**SO THESE 54 ARE IRREDUCIBLE WITHOUT A MORE ACCURATE CYCLE MODEL.** Not a
rule to fix and not data to buy: a threshold decision taken on a quantity
known to 1% will always mis-sort the doors within 1% of it. 0.5% of
in-envelope readings, half of them one step SOFTER - and that is the
under-sprung direction, so it is the half worth knowing about.

`/home/odoo/logs/` held `wiremiss.mjs`, `cyclefair.mjs` and `margin.mjs` for
this; all three are worth rebuilding as committed tools if the question
returns.

**AND `duplexCycles` RETURNS A FORMATTED STRING** (`"48,000"`), so `dc > 0` is
silently false and a diagnostic reading it numerically reports ZERO rows. That
is the THIRD invented-field-name mistake of the session - after `i.springId`
and `c.singleWireSize`. **Read the getter, do not guess the shape of what it
returns.**

##### WHAT THE WEB SAID ABOUT THE LENGTH RULE (2026-11-10)

Asked to look outside the repository for a lead on the 105 winnable length
failures. It found no new lever, but it CLOSED two hypotheses by measurement
and confirmed two decisions, which is worth writing down so nobody re-derives
them.

**THE COIL-ROUNDING HYPOTHESIS IS NOT DEAD - THE TEST BELOW COULD NOT SEE
IT** (corrected 2026-11-11, see *THE VENDOR STATES THE LENGTH RULE* further
down). The industry formula is
`IPPT = (E x d^4) / (10.8 x D x N)` with `N = length / wire`, because torsion
coils are wound CLOSED and touching. That suggests the reference might solve
for the coil count and ROUND IT - which would put length on a grid spaced by
the WIRE DIAMETER, different per rung, and would neatly explain a per-rung
bonus that a fixed quarter-inch grid can never quite fit. **Measured over
20,344 in-envelope lengths: only 8% sit near a whole coil and
`frac(length/wire)` is spread almost uniformly.** The reference is not
rounding coils.

**AND THE LENGTH GRID IS ALREADY RIGHT, WHICH IS WHY THAT WAS WORTH ASKING:**

```
frac(reference length)   .00  59.7%   .25  40.3%   .50  0.0%   .75  0.0% (6)
```

The reference returns ONLY whole inches and quarter inches - never a half,
never three quarters, in 20,344 readings. **Our model never emits one either**
(checked: zero violations), so there is no free correction there.

**THE VENDOR'S OWN SELL SHEET CONFIRMS THE ONE DESIGN DECISION THIS ALL RESTS
ON.** `resources.sscorp.com` is Service Spring Corp - the reference itself -
and its Toledo commercial sheet lists *"Cones available for these standard
sizes: Duplex: 6" outer spring x 3 3/4" inner spring"*. That is the ONLY
duplex pair they stock, and it is exactly the pair the owner said to use and
the only one the model is calibrated for. Independent confirmation of the
dropdown holding one option.

**A MODEST SIGNAL, NOT A LEVER**: the same sheet says commercial spring wire
runs **.295 to .625**, and several weak rungs sit below it - including
`0.2625/0.2253`, the contradictory one. Failure rates split:

```
outer wire BELOW .295    2,391 readings   62 failing   2.59%
outer wire within range  7,781 readings  116 failing   1.49%
```

1.7x worse below the range they say they make, which fits the idea that those
answers are the calculator extrapolating rather than describing a product. But
**116 of the 178 failures are inside the range**, so this explains a lean, not
the problem.

**ONE DISCREPANCY WORTH THE OWNER'S EYE**: the sell sheet says *"the spring
filler is cut one inch shorter than the specified spring length"*, where he
said a 4 foot spring takes 4 feet of filler. At $3.24 a foot that is about
27 cents a spring, and HIS rule governs - but the vendor's sheet disagrees
with it and he may not know.

##### BATCH S2 SETTLES IT: VOLUME IS NOT THE LEVER, EVEN ON A STARVED RUNG

*"are you sure more runs wont help on accuracy even if its only by a
decimal"* - a fair question, because the session's own numbers argued against
me: V14 gave +0.10, V16 gave +0.20, and **V16 was the batch I had predicted
would buy nothing.** So the claim was tested rather than repeated.

**THE TARGETING WAS SOUND AND THE RESULT WAS NOTHING.** 223 requests at the
two mid-range rungs carrying the most failures while still short of the 320
that fixed the owner's rung. 223 of 223 accepted, **215 of 216 clean** on the
way (these sit inside the reference's envelope, unlike the heavy batch):

```
0.3938/0.3195   124 -> 320 readings    failures 6 -> 6
0.3125/0.2625    18 ->  44 readings    failures 5 -> 5
in-envelope failures          178 -> 179
never-tuned yardstick       97.93% -> 97.93%
global           11,746/12,008 -> 11,968/12,231
```

**FILLING A RUNG 2.6x CHANGED ITS FAILURE COUNT BY ZERO.** `0.3938/0.3195`
got exactly the treatment that made `0.3625/0.295` graduate - 124 to 320,
the same target - and not one of its six failures moved. 222 of the 223 new
readings are reproduced, so the batch was absorbed cleanly; it simply fixed
nothing.

**SO THE "SHORT OF 320" HEURISTIC DOES NOT PREDICT WHETHER DATA HELPS**, and
that is the finding. The split this session drew between *"rungs still short -
data may help"* and *"at target - fit-bound"* is not a real distinction: a
short rung can be fit-bound too. What V15 bought on the owner's rung was
ROBUSTNESS - it left every weak list and its cross-validation came right -
rather than a lower failure count, and that was visible at the time (it still
carries 6 failures at 316 readings).

**A SECOND LIMIT WORTH KNOWING: SOME RUNGS CANNOT BE FILLED AT ALL.**
`0.3125/0.2625` needs 302 readings and 60,000 sampled geometries contained
only **27** that land on it. It went 18 -> 44 and the sampler cannot reach
further. A rare rung is rare in the door space, not merely unvisited.

**WHAT IS LEFT IS FIT-BOUND, AND NOW THAT IS MEASURED RATHER THAN ASSERTED.**
Three levers have each been tried and lost: more data (this batch), more
model capacity globally and per-group (both lose 2+ points on never-tuned
data), and a different functional form from the published engineering formula
(the coil-rounding hypothesis, refuted on 20,344 lengths). **Do not spend
further requests on duplex length without a new idea about the FORM of the
rule.**

The readings are kept - they are 223 more genuine reference answers and they
cost nothing to hold - and the table is refitted around them. Golden unmoved
(725 byte-identical), 20 invariants pass.

##### THE VENDOR STATES THE LENGTH RULE, AND MY REFUTATION WAS INVALID (2026-11-11)

Asked to search further rather than accept "nothing more can be done", and
this came back from **Service Spring's own ordering guide** - the reference's
own words:

> *"for a distorted or broken spring, count total coils and multiply by wire
> size - e.g., 120 coils x .250 wire = 30\""*

**LENGTH = TOTAL COILS x WIRE SIZE.** Which is the coil hypothesis the entry
above records as refuted - and **that refutation was invalid.** The test was
"is `length / wire` near an integer", measured over 20,344 readings, and it
found a near-uniform spread. But the reference reports length rounded to a
QUARTER INCH, and a quarter inch is **0.95 of a coil on 0.2625 wire**. The
rounding destroys integrality by construction, so the test could not have
detected the rule even if it were exactly true. **A test that cannot fail the
hypothesis cannot refute it either.**

**THE TEST ONLY DISCRIMINATES ON THICK WIRE**, where a quarter inch is a small
fraction of a coil. On clean readings:

```
wire     readings   within 1/8"   by chance   verdict
0.5           153       86.3%        50.0%    supports
0.625          10       60.0%        40.0%    supports (n too small)
0.4615        118       39.0%        54.2%    AGAINST
0.5625         13       23.1%        44.4%    AGAINST (n too small)
   ...most rungs: cannot tell
```

**THAT TEST WAS INCONCLUSIVE AND ITSELF CONFOUNDED** - for a wire dividing
evenly into quarters the multiples of `d` land on the same grid the reference
rounds to - so a better one was built, and it SETTLES IT.

###### AND THEN THE RULE WAS TESTED PROPERLY, AND IT LOSES (2026-11-11)

The vendor's rule makes a sharp prediction. If `duplexActiveLength` is active
coils x wire, then `length = activeLength + (dead coils x wire)`, and the
fitted "bonus" is really a small INTEGER number of dead coils - which would
explain at a stroke why the bonus differs per rung. Tested over the 10,338
clean, wire-correct readings, snapping to the `{n, n+0.25}` set the reference
actually uses:

```
snap(activeLength + k x wire)     k=0  40.25%   k=1  32.13%   k=2  21.82%
                                  best k chosen PER RUNG      40.88%
the bonus table as it stands                                  98.81%
```

**A TEST THAT COULD HAVE CONFIRMED IT, AND DID NOT.** Had the rule held, some
`k` would score near 99%; the best is 41%. And the residual settles it beyond
argument - `(reference length - active length) / wire`, fractional part:

```
bins of 0.1:  10  11   9  10  10  10  10  11  10  10
within 0.1 of a whole coil: 19.6%   (20.0% if purely flat)
```

**PERFECTLY FLAT.** The gap between the reference's length and the active
length is not coil-quantised in any degree. So *"count total coils and
multiply by wire size"* is how SSC tell you to MEASURE a spring you are
holding - it is not how their calculator CHOOSES one. Those are different
questions and the sentence answers only the first.

**SO THE COIL IDEA IS NOW GENUINELY CLOSED**, by a test with the power to
confirm it, rather than by the earlier one which had no power at all. The
bonus table stays. No code was changed to find this out - the experiment was
three diagnostics and the installed table was never touched.

**WHAT IT WOULD TAKE TO SETTLE IT**: implement the form - solve for the coil
count from the required IPPT, multiply by the wire, round to a quarter - and
score it against the never-tuned sets. That is a REWRITE of the length model
rather than a tweak, and it risks the 98.25% that works today. It is the first
genuinely new idea about the FORM since this work began, and it comes from the
vendor rather than from guessing.

**ALSO WORTH KNOWING, from the same search**: commercial 3 3/4" springs are
sold at lengths like **45.5"** (American Garage Door Supply publish IPPT per
SKU), so the reference is NOT picking from a stock list - it never returns a
half inch. And SSC's **Spring Engineering app** is their rate book as
software, with Conversions, Engineering, Spring IPPT, Springs by IPPT and a
Weight Calculator - the same engine behind the web calculator, should anyone
want a second way to probe it.

##### THE CALCULATOR'S OWN JAVASCRIPT HOLDS NO MATHS (checked, 2026-11-11)

*"are you sure that none of the scripts that are publically viewable on the
ssc website arent helpful"* - and I was not sure, because I had ASSUMED the
sizing was server-side from the fact that we POST to an endpoint, without ever
looking. Now looked at.

The shop is a Vite build and `build/manifest.json` is public (63 entries). The
calculator lives in the shared chunk `common-components-*.js`, 685 KB, which
does carry the vocabulary - `wireSize` 73 times, `springLength` 36, `duplex`
23, plus drum and cycle. **But it holds no arithmetic:**

```
"/spring-engineering/engineer-torsion-spring"   <- the endpoint we already use
physics constants (28,500,000 / 10.8 / 0.0796)  <- NONE
every springLength occurrence                   <- form state, request payload,
                                                   or reading a stock part
```

**IT IS A FORM THAT POSTS TO THE SERVER.** There is nothing in the public
JavaScript to learn the length rule from, and no further reason to look there.

**BUT IT NAMED FOUR ENDPOINTS, AND ONE ANSWERS A DIFFERENT OPEN QUESTION:**

```
/spring-engineering/engineer-torsion-spring   (the one dev/pull.mjs uses)
/spring-engineering/drum-recommendation       <- HOW THE DRUM IS PICKED
/spring-engineering/drum-list
/spring-engineering/drum
```

`drum-recommendation` is a **GET** taking `doorHeight`, `doorWeightPounds` and
`hiLift`, returning `{drumName}` - and *"how the drum is picked"* is a
standing unanswered question that blocks the second project's quoting
automation. It has never been asked; `dev/pull.mjs` only ever calls the
engineering endpoint. **One request would answer what nobody here can derive**,
and a small sweep would give the whole rule.

##### HOW THE DRUM IS PICKED - ANSWERED (2026-11-11)

A standing unanswered question, recorded for over a week as blocking the
second project's quoting automation and as something only the owner could
settle. **The reference answers it, and reading their public bundle is what
found the door.**

```
GET /spring-engineering/drum-recommendation
    ?liftType=Standard&doorHeightInches=168&doorWeightPounds=1067
```

**THE RULE, SWEPT OVER 8 HEIGHTS x 9 WEIGHTS AND REPRODUCED EXACTLY:**

> Take the FIRST drum, in the order `D400-96` -> `D400-144` -> `D525-216`,
> whose **maxHeight >= door height** AND **maxWeight >= door weight**.

All 72 cells of the sweep are reproduced by that rule using the
`DRUM_LIMITS` this module already holds - 96/530, 144/750, 231/1500. **The
table was already right; only the selection rule was missing**, and it is two
comparisons.

**THREE THINGS THAT COST A REQUEST EACH TO LEARN, so nobody pays twice:**

- **`X-Requested-With: XMLHttpRequest` IS NOT OPTIONAL.** Without it the route
  redirects to `/account` and answers **200 with HTML** - which is exactly
  what an expired session looks like, and is why the first attempt read as a
  login failure. `dev/pull.mjs`'s own endpoint does not need it, so this is
  per-route.
- **THE FIELD NAMES COME FROM THE SERVER, NOT THE BUNDLE.** The minified
  JavaScript shows `doorHeight`; the server wants `doorHeightInches`. With
  the XHR header a bad request answers **422 naming every field it wants** -
  far better than reading minified code.
- **`drum-list` RETURNS NAMES ONLY** - `{"Drums":["AMBASSADOR D-101", ...]}`,
  about sixty across many brands - not records. The full record comes back
  from the RECOMMENDATION, and it is rich: `maximumHeight`, `maximumWeight`,
  **`maximumDiameter` (the maximum CABLE diameter)**, `highMomentArm`,
  `flatMomentArm`, `circumference`, `cableLength` and a `compatible` list.
  D525-216 returns `maximumHeight 231` and `maximumWeight 1500`, confirming
  both figures this repository had to derive by hand.

**SO `maximumDiameter` ALSO ANSWERS "DOES D800-120 RUN 1/4\" OR 3/16\" CABLE"**
- another standing question - for one request against a hi-lift door.
`dev/drum-probe.mjs` is the tool; it defaults to a SINGLE request and the
sweep is opt-in, which is the V16 lesson built in.

##### THE REFERENCE VOLUNTEERS THREE FIGURES WE THREW AWAY (2026-11-11)

Asked whether there were other ways to get at what the length rule needs. The
first one cost nothing, because the answer was already on disk: **every
response carries more than the importer keeps.**

```
data: turnsOnSprings, totalInchPoundPerTurn, multiplier, cycles,
      innerSpring{wireSize, innerDiameter, springLength, springWeight},
      outerSpring{...}
```

`import.mjs` kept `cycles` and the two springs. **`totalInchPoundPerTurn`,
`turnsOnSprings` and `multiplier` were discarded on every pull ever made** -
they survive only in the committed `dev/pulled-*.json`, never in the corpus.
It keeps all three now.

**IPPT IS THE QUANTITY THE SPRING DERIVES FROM**, so it allows a check against
the reference's own ARITHMETIC rather than its outputs. Solving

```
IPPT = (E d^5) / (10.8 D L)      per spring, summed over the nested pair,
                                 times the door's spring count
```

over 1,212 clean readings gives **E = 32.63 million psi, p90/p10 spread
1.0396x, 99.3% within 5%**. The relation HOLDS. That is the first independent
confirmation of this engine's physics that does not come from fitting lengths
- and it is the textbook formula from the earlier web search, now checked
against the reference itself rather than against a calculator website.

**DEAD COILS DO NOT EXPLAIN THE RESIDUAL 4%**: refitting with `L - k d` for k
from 0 to 5 in half-coil steps moves the spread by 0.002x and never below
1.0374x. The residual is most likely the length quantisation itself - the grid
the reference snaps to, `{n, n+0.25}`, leaves gaps of up to 0.75", which on a
30" spring is well over a per cent.

**WHAT THAT OPENS, AND WHY IT IS NOT FINISHED.** If the continuous length is
`L = (E d^5) / (10.8 D x IPPT_per_spring)` and the reported one is that
snapped, then the bonus table is reproducing a SNAP rather than a physical
quantity - one constant `E` in place of fifty fitted rungs. Closing it needs
the REQUIRED IPPT (what the door demands), not the reference's reported total,
which is an output of its own choice and makes any test circular. That is a
real modelling exercise and it is not done.

**THE LESSON IS CHEAPER THAN THE PHYSICS: READ THE WHOLE RESPONSE.** Twelve
thousand readings were pulled, at a second apiece, while three of the fields
each one returned went in the bin.

###### THE IPPT INVERSION WAS TESTABLE AFTER ALL, AND IT LOSES (2026-11-11)

The entry above records this as blocked: *"closing it needs the REQUIRED
IPPT, not the reference's reported total, which is an output of its own
choice and makes any test circular."* **That was right about the reference's
figure and WRONG that we have no other.** The engine computes
`duplexTipptExact` from weight x rEff / turns - all DOOR inputs, nothing the
reference said. It is a required IPPT, and it was there the whole time.

**AND IT AGREES WITH THE REFERENCE TO 0.014%**, which is the find worth
keeping out of all this:

```
our REQUIRED ippt vs their REPORTED ippt   2,587 clean readings
    median error 0.014%      within 1%: 100.0%      within 5%: 100.0%
    turns:       0.301%      within 1%: 100.0%
```

**THAT IS AN INDEPENDENT CONFIRMATION OF THE TORQUE MODEL** - rEff, the
multiplier surface, the turns - against the reference's own arithmetic rather
than its outputs, on a quantity the whole engine rests on. Nothing else here
has ever checked it that way.

**BUT INVERTING IT FOR THE LENGTH SCORES 19.26% WHERE THE TABLE SCORES
98.81%:**

```
L = (E d^5) / (10.8 D x ippt), snapped to {n, n+0.25}, 2,575 readings
    EXACT 19.26%    within 1/4" 47.11%    within 1" 84.16%    median 0.75"
```

**AND IT CANNOT BE RESCUED BY FITTING E BETTER, which is the decisive part.**
E is not a constant across the rungs - it runs **31.54M to 34.09M psi**, 8%,
rising steadily as the wire gets thinner (0.3938 lowest, 0.2625 highest). So
a per-rung E would be the bonus table wearing different clothes. Worse, the
scatter WITHIN a single rung is p90/p10 **1.6% to 4.7%**, while a quarter inch
on a 30" spring is **0.83%**. **The formula's own noise is two to six times
the grid it has to land on**, so no fit of E - global, per rung, or per
anything - can resolve a length to the quarter inch. The relation is real
(it reproduced E to a few per cent) and it is simply too coarse to be the
selection rule.

`dev/ippt-length.mjs` is the test, committed. It needs no requests and no
database.

**SO FOUR LEVERS HAVE NOW BEEN TRIED AND LOST**, not three: more data, more
capacity (globally and per group), coil-count quantisation, and the IPPT
inversion. The last was the only idea that came from outside this repository.
**Duplex length is closed unless a genuinely new form appears** - and the
three remaining open items are not about accuracy at all, but are listed
below.

##### D800-120 RUNS 1/4" CABLE, AND THE REST OF THE ENDPOINTS SURVEYED (2026-11-11)

**`GET /spring-engineering/drum?drumName=CANIMEX/TF D800-120`** - one request,
and a standing question is closed:

```
maximumDiameter      0.25        <- the MAXIMUM CABLE DIAMETER: 1/4", not 3/16"
maximumHeight        384         maximumWeight         2200
maximumHighLift      120         flatMomentArm         4.125
circumference        25.92       rateOfRise            0.313
cableLength          137         maximumCapacityFlat   264
isHighLift true      isStandard false      compatible null
```

None of that was held anywhere in this repository. `DRUM_LIMITS` carries no
entry for the hi-lift drums at all, which is what made
`rung-target-sample.mjs` fall back to `?? 750` and put the heavy rungs out of
reach - **those figures can now be filled in from the source** rather than
guessed or left out.

**AND THE REST OF THE API SURFACE, SURVEYED SO NOBODY LOOKS AGAIN.** Every
quoted route in the shop bundle:

```
ENGINEERING   /spring-engineering/engineer-torsion-spring   (pull.mjs uses it)
              /spring-engineering/drum-recommendation       (the drum rule)
              /spring-engineering/drum-list                 (names only)
              /spring-engineering/drum                      (one full record)

COMMERCE      /custom/duplex  /custom/torsion  /custom/torsion-preview
              /custom/door    /custom/extension   /cart/*  /product/*
```

**THE `/custom/*` ROUTES ARE COMMERCE, NOT ENGINEERING.** `torsion-preview`
returns `{springParts, canConvert, totalPrice}` - it takes a spring you have
ALREADY specified and prices it, or converts it to stock parts. Useful if
pricing or stock-conversion is ever wanted; it says nothing about how a length
is chosen.

**AND THERE IS NO "SPRINGS BY IPPT" ON THE WEB.** That module exists in their
mobile and desktop app but has no web route - `ippt` appears in the entire
bundle twice, both as a variable name. So the web cannot be asked to invert
IPPT into a spring, which was the one remaining cheap route to the length
rule. **The four engineering endpoints above are the whole surface.**

###### THE DESKTOP APP: FOUND, DELIBERATELY NOT OPENED

`resources.sscorp.com/springengineering/SSCSpringEngineering.msi` (75.7 MB)
and `.dmg` (81.2 MB) download without a login, and a 2020 Windows build of a
calculation tool would very likely decompile to readable source.

**NOT DONE, AND THE FIRST REASON IS TECHNICAL**: both were last modified
**September 2020**, while the mobile app is at v2.1.5 (January 2026) and the
web calculator is live. Every figure this repository holds is calibrated
against the LIVE service, so a 2020 rule could not be told apart from a stale
one - a discovery there might make the model quietly worse.

The second reason is that decompiling a supplier's software to replicate a
tool they give the trade free is the owner's exposure, not the agent's, and
105 readings of duplex accuracy on a product he does not sell is not worth
putting on the table. **He agreed; it stays undownloaded.**

###### THE MOBILE APPS: ASKED AGAIN, DECLINED AGAIN (owner, 2026-11-11)

*"could you download and access the code from this app"* - the iOS and
Android **SSC Spring Engineering** apps, after the desktop one was declined.

**ONE OF THE TWO REASONS FOR DECLINING THE DESKTOP APP IS GONE, AND THAT WAS
SAID PLAINLY.** That build was September 2020 and a stale rule could not be
told from a correct one. The mobile apps are **v2.1.5, January 2026** -
current. The technical objection does not apply here.

**WHAT REMAINS IS HIS EXPOSURE, NOT THE AGENT'S.** Service Spring is his
SUPPLIER, in a live commercial relationship. The iOS route also crosses a
harder line than the desktop one did: App Store binaries are FairPlay
encrypted, so reaching the code means stripping DRM - circumvention rather
than reverse engineering - and the Android route needs an unauthorised copy
from a mirror.

**AND IT ALMOST CERTAINLY HOLDS NO MATHS.** The web bundle was checked and
carries no physics constants at all - it is a form that posts to the server.
The app is the same product on the same backend, so the likeliest outcome is
the four endpoints already surveyed above.

**THE DECIDING POINT IS WHAT IT WOULD BUY: DUPLEX, WHICH HE DOES NOT SELL.**
Single measures 99.9% on wire, length and weight over 1,187 readings; duplex
is 98.06% inside the reference's own envelope. Risking a supplier
relationship for a decimal on a product withdrawn from sale on 2026-10-28 is
the wrong trade, and saying so is the job.

**THE LEGITIMATE ROUTE IS BETTER AND FREE: ASK THEM.** He is a customer.
"How does your calculator choose the spring length" is a question a rep
answers in one call, on the record, with no exposure - and it would settle
in five minutes what four measured experiments could not. Offered to draft
the email.

###### THE ENGINE'S DRUM TABLES ARE EXACTLY RIGHT. THE DEV TOOLING'S WERE NOT

`node dev/drum-probe.mjs ours` fetched all six drums this module offers and
compared them against `DRUM_LIMITS` and `HILIFT_DRUMS`:

```
D400-144  144/750    D400-96  96/530     D525-216  231/1500
D800-120  384/2200   575-120  264/1000   525-54HL  234/1000
```

**ALL SIX MATCH THE REFERENCE'S OWN RECORDS.** Nothing that ships was wrong,
which is worth writing down because the drum figures were measured rather
than sourced and had never been checked against the vendor.

**THE WRONG COPIES WERE BOTH IN `dev/`, AND THEY WERE WRONG BECAUSE THEY WERE
COPIES.** `rung-target-sample.mjs` read `DRUM_LIMITS` alone - which holds the
standard drums only - so every hi-lift drum missed and fell to a `?? 750`
fallback nobody chose; `single-gap-sample.mjs` hand-typed the table and had
`575-120` at **192"** where the drum reaches **264"**. Between them, a third
of `525-54HL`'s range and a quarter of `575-120`'s were unreachable by any
draw. Both now read the engine's tables (`limitsFor()` tries `HILIFT_DRUMS`
first), and a 40-case rehearsal that previously could not pass 750 lb drew
`525-54HL` at 998 lb / 205" and `D800-120` at 1229 lb.

**A FOURTH COPY OF A FACT IS A FOURTH CHANCE TO BE WRONG IN ONE PLACE ONLY** -
the `rnd.mjs` lesson a second time, and the `ref-state.mjs` lesson a third.
Neither sampler's own output looked wrong; the ceiling simply never appeared
in a draw, because a ceiling that is too low produces no error at all.

###### WHAT IS ACTUALLY LEFT, AND NONE OF IT IS ACCURACY (2026-11-11)

Asked *"so is there nothing left?"*. On duplex length, no - see above. But
the week's digging turned up three things that are NOT done and are worth
more than another decimal:

- **THE DRUM RULE IS KNOWN AND NOT IMPLEMENTED.** "How is the drum picked"
  was recorded for over a week as blocking the second project's quoting
  automation, and it is now two comparisons against `DRUM_LIMITS` (above).
  Nothing in this repository uses it yet.
- **THE VENDOR DISAGREES WITH HIM ABOUT THE FILLER.** SSC's own sell sheet:
  *"the spring filler is cut one inch shorter than the specified spring
  length"*, where he said a 4 foot spring takes 4 feet. **His rule governs** -
  it is his shop - but he may not know the vendor says otherwise, and at
  $3.24 a foot it is about 27 cents a spring. He has not been asked.
- **SINGLE IS THE THING HE SELLS AND THE LESS MEASURED OF THE TWO**: 342
  clean reference readings against 10,172 for duplex. The percentages are
  perfect so far (100% on length and weight) - on a twenty-ninth of the
  evidence. That imbalance is the real gap, not the 98.25%.

###### A MILLION PULLS: THE ARITHMETIC, AND WHAT DATA CONVERGES TO (owner, 2026-11-11)

*"lets do one million pulls. this should give us all of the info we could
ever need about the calculations."*

**IT DOES NOT FIT, AND THAT IS BEFORE ANY ARGUMENT ABOUT WHETHER IT WOULD
HELP:**

```
corpus.json at 1,155 bytes a reading   1.08 GB
the raw pull files at 818 bytes          0.76 GB
                                       --------
                                         1.84 GB   on a 1.0 GB partition
time at the one-request-a-second rate   11.6 DAYS continuous
```

The container is ephemeral and the dev server has already died under host
load 28. Eleven days of uninterrupted anything is not available here, and
the disk limit is a hard constraint in this environment.

**BUT THE IDEA INSIDE IT WAS NEW AND WORTH MEASURING.** Batch S2 proved more
data does not help THE FITTER. "A million readings" is a different and better
thought: with enough coverage you do not NEED a fitter - you look the answer
up. That is a genuinely new FORM, which is exactly what every previous entry
says is required. So it was measured rather than dismissed.

`dev/data-ceiling.mjs` builds the learning curve of a pure lookup - key on
(rung, springs, floor of active length), take the bonus of the nearest frac
seen in training, test on a fifth held out and never trained on:

```
 train      n    key seen   exact (all)   exact (where seen)
    2%     194      7.6%        3.87%            50.81%
   10%     970     28.3%       17.15%            60.64%
   35%    3397     56.0%       38.99%            69.66%
   70%    6794     73.3%       54.66%            74.54%
  100%    9707     80.0%       62.12%            77.68%

 THE INSTALLED TABLE on the same held-out readings:        97.40%
```

**MORE DATA CONVERGES TO SOMETHING WORSE.** Read the last column - that is
the lookup's ceiling where coverage is not the limit, and it is **77.68%**,
climbing about a point per doubling. A lookup is what infinite data converges
to, so no quantity of readings reaches the 97.40% the fitted table already
gives. **The model is doing work that data cannot replace**: it generalises
ACROSS keys, and the lookup cannot.

**AND THE KEY SPACE IS NOWHERE NEAR DENSE**: 4,494 distinct keys from 12,133
readings, **47.3% seen exactly once**. By Good-Turing that puts roughly 17%
of the next reading's probability on a key never seen - which matches the 80%
coverage measured. Filling it would take well over 100,000 readings, to reach
an answer worse than today's.

**20 KEYS CONTRADICT THEMSELVES at the same frac**, so even a perfect lookup
has a ceiling below 100%.

**SO: NO FURTHER DUPLEX PULLING, AND NOW FOR A FIFTH REASON** - the fit beats
the limit of what data alone can do.

###### WHAT THE SAME BUDGET BOUGHT INSTEAD: THE TRADE SINGLE BATCH

The imbalance named in the previous entry is the real gap, so the campaign
was pointed there instead. **`dev/single-trade-sample.mjs` draws the Single
doors the shop actually SELLS** - 8x7 residential to 18x12 light commercial -
where `single-gap-sample.mjs` deliberately aims at hi-lift and 12 ft and up
and yields 27% clean.

**FOUR THINGS KEEP THE YIELD UP, each from a documented failure**: the drum
is picked by **the reference's own rule learned this session**, weight comes
from the door's AREA at a real lb/sqft rather than a flat range, the width is
a real door width the assembly has to fit across, and only the three SOLD
I.D.s are drawn.

**PROBED WITH 40 BEFORE SPENDING** - the V16 lesson, applied:

```
CLEAN 35/40 = 88%        (the gap sampler gets 27%)
and the model on those 35:  wire 100%  length 100%  weight 100%
```

**`pull.mjs` REFUSED THE FIRST OUTPUT NAME AND WAS RIGHT**: cases stamped
`eval: true` may only be written to a file whose name contains *eval*, so the
fitter can never be handed its own yardstick. That guard fired on this batch.

**THE FULL CAMPAIGN: 1,200 REQUESTS, 869 CLEAN, AND THE WIRE IS RIGHT ON
EVERY ONE.**

```
1,200 answered, ZERO transport errors, 869 clean (75%)

                        n     wire    length   weight
every slice pooled     869   100.0%   99.9%    99.9%
2 5/8"  (sold)         302   100.0%  100.0%   100.0%
3 3/4"  (sold)         315   100.0%  100.0%   100.0%
5 1/4"  (sold)         252   100.0%   99.6%    99.6%
1 / 2 / 4 springs    206/587/76  100%  100/99.8/100%
10k..50k cycles                 100%   100.0%
100,000 cycles          75   100.0%   98.7%    98.7%
```

**SINGLE'S CLEAN EVIDENCE BASE GOES 342 -> 1,211**, three and a half times,
on exactly the doors the business sells - and the model picks **the right
wire 869 times out of 869**, which is the figure that matters, because wire
is the only thing Single has ever got wrong (1 of 275 before this).

**THE ONE LENGTH MISS is a 5 1/4" at 100,000 cycles**, the rarest corner
drawn: 100k is 75 readings of 869 and 5 1/4" is the ID that adds a filler.
Not acted on - one reading is what the snap-to-grid lesson was about.

Committed as `dev/eval-trade-single-seed20261111.json` with
`garageDoorLineId` **stripped**, which `.gitignore` requires of any committed
eval set. The cases are not committed: the sampler plus the seed reproduces
them exactly, and a seed is a better record than a file.

##### WHERE ACCURACY STANDS, 2026-11-11 (two committed tools, no requests)

Asked *"so whats accuracy at right now?"*. Measured fresh rather than quoted
from the entries above, which were taken at different points and under
different definitions. **Both tools are committed and need no database and no
pulls**, so this is one command each from now on:

```
node dev/single-breakdown.mjs dev/eval-single*.json dev/eval-trade-single*.json
node dev/envelope.mjs
```

**SINGLE - what the business actually sells:**

```
                       n     wire    length   weight
the three sold IDs   1187   99.9%    99.9%    99.9%
all clean Single     1246   99.9%    99.9%    99.9%
  2 5/8"              422  100.0%   100.0%   100.0%
  3 3/4"              422  100.0%   100.0%   100.0%
  5 1/4"              343   99.7%    99.7%    99.7%
```

**ONE MISS IN 1,187, and it is on 5 1/4"** - every 2 5/8" and 3 3/4" reading
ever taken is exact on wire, length and weight. The evidence base is 1,246
clean readings against 275 a day earlier.

**DUPLEX - calculated but not sold**, split by whether the reference stands
behind its own answer:

```
band                          n     exact    wire right
inside 96"  (recommended)   11564   98.06%     99.25%
96-120"     (supported)       399   91.73%     98.50%
over 120"   (DISCLAIMED)      268   43.28%     98.13%
ALL DUPLEX                  12231   96.66%     99.20%
```

**QUOTE 98.06%, NOT 96.66%.** The pooled figure averages in 268 doors whose
own author says *"only spring lengths between 0 and 120" are supported"*.

**THE WIRE IS 98-99% EVERYWHERE, IN THE ENVELOPE AND OUT OF IT.** Only LENGTH
degrades, and only where the reference has given up: of 311 duplex failures
with the wire already right, **147 are past 120"**.

**THIS IS THE STRICT COUNT.** `envelope.mjs` asserts BOTH lengths of the pair
on every reading including those past 120", where `replay.mjs` leaves some
alone - so it reads a little below figures quoted elsewhere in this file.
Prefer it: it is the pessimistic one and it is reproducible.

**CLASSIFIED BY THE REFERENCE'S OWN RETURNED LENGTH, not by the `flagged`
bit**, because that bit was only added to `import.mjs` partway through and
earlier batches carry none - a split on it would silently call thousands of
old readings clean.

##### "MAKE SINGLE 100%, AND IMPROVE DUPLEX PAST 120"" (owner, 2026-11-11)

Two questions, and they got different answers. **Duplex past 120" is now
better and shipped; Single cannot be made 100% today and the reason is
measured rather than asserted.**

###### DUPLEX PAST 120": DONE. 43.28% -> 61.57%

```
band                          n     exact BEFORE    exact AFTER
inside 96"  (recommended)   11564      98.06%         98.06%   <- untouched
96-120"     (supported)       399      91.73%         91.98%
over 120"   (DISCLAIMED)      268      43.28%         61.57%
ALL DUPLEX                  12231      96.66%         97.06%
```

Golden **725 byte-identical**, **20 invariants pass**, `spring_engineering`
**0 failed 0 errors of 348**, `spring_calculator` regenerated.

**THE ERROR THERE IS ONE-SIDED AND GROWS**, which is what made it worth
chasing where nothing else was: 143 readings long against 4 short, 78.7%
exact just over the line falling to **0.0%** more than 100" past it. Three
tests were named in advance as what would count - a systematic bias,
clamping, or drift with distance - and it is the first and third.

**THE OVERSHOOT IS NOT IN THE BONUS, WHICH IS THE WHOLE DESIGN ARGUMENT.**
Every rung's bonus is clamped to two levels (`lo`/`hi`), at most about an
inch, so it cannot make a 2" drift. It is in `duplexActiveLength` - the
stiffness model - and **correcting that would move all 11,564 in-envelope
readings that are right today.** A correction gated above 120" cannot touch
one of them. Here the ugly local fix is the SAFE one and the principled one
is not; that is the reverse of the usual rule and worth remembering.

**THE SIMPLER FORM WON, AGAIN.** Split-half, fit on one half and score on
the other, both ways round:

```
baseline (no correction)        116 / 264   43.9%
per-rung LINEAR    (~64 params) 137 / 264   52.1%
per-rung CONSTANT  (~32 params) 150 / 264   56.8%   <- shipped
A GLOBAL linear drift            +0          nothing
```

Twice the freedom, worse out of sample - the third time this project has
measured that (`LINE_LEVELS`, the per-group capacity experiment, now this).

**NINE OF THE TEN OFFSETS ARE EXACTLY ONE INCH AND ALL TEN ARE ON HEAVY WIRE
(0.4531 and up).** That is why it reads as structure rather than a curve
fitted to 264 points. A rung with under two readings carries no entry; the
guard itself was chosen by split-half rather than picked.

**DERIVED, NEVER HAND-EDITED**, like the rung table: `node
dev/derive-over120.mjs` refits it and rewrites `dev/over120-offsets.json`.
`dev/over120.mjs` and `dev/over120-fit.mjs` are the diagnostics.

**QUOTE 56.8%, NOT 61.57%** - the first is out of sample, the second is the
shipped table scored on data it was fitted to.

**AND `replay.mjs` BARELY SEES THIS**, which is worth knowing: it does not
assert length past 120" (269 readings "not asserted - only the wire"), so it
moved 11,968 -> 11,969. `dev/envelope.mjs` is the tool that measures this
band. A guard that does not look at what you changed cannot approve it.

###### SINGLE: NO, AND IT IS 2 WRONG IN 1,246

`dev/single-misses.mjs` names them rather than printing a percentage, because
"is it 100%" cannot be answered by one. **Both are 5 1/4" on D400-144:**

```
3spr r15  10,000cyc  18x12  750lb   wire 0.295 vs 0.3065   (length, weight ok)
2spr r12 100,000cyc  18x10  474lb   length 63.25 vs 63     (wire ok)
```

The second is a quarter inch - the grid's own granularity, one reading.

**THE FIRST IS A REAL FINDING AND IS NOT CLOSED.** It sits at EXACTLY the
D400-144's 750 lb rating, and an 8-request probe shows the reference stepping
up a wire between 735 and 750 lb **at two different heights**, so it is the
WEIGHT, not the height. Its own reported cycle counts say why:

```
144in  735lb  0.295  -> 11,000 cycles     (target 10,000)
144in  750lb  0.3065 -> 16,000
```

At 735 the reference has ~10% margin left on 0.295, so 2% more load takes it
under the target and it steps up. **Our model gives 0.295 at 750 lb 16,459
cycles** - no margin problem at all, so we stay soft.

**BUT THE CYCLE MODEL IS NOT BROKEN**, measured on 1,245 clean readings where
the wire agrees (`dev/single-cycles.mjs`):

```
OUR cycle life / THEIRS    median 1.000   p10 0.979   p90 1.023   100% within 10%
```

So a ~2% model against a decision taken on margins this thin: **18.2% of
readings leave the reference under 10% margin over the target**, and that is
the population a 2% error can flip. Same mechanism as the 54 duplex wire
misses - a threshold decision on a quantity known to a few per cent.

####### RESOLVED, AND THE "ANOMALY" WAS MY OWN DIAGNOSTIC (2026-11-12)

The entry above recorded a *"~50% gap at one corner"* as an open thread and
named the one command that would settle it. Run, it settled it immediately:
at that very corner our cycle model agrees with the reference to **median
0.999** over the six probe readings where the wire matches. There was no gap.

**THE 16,459 WAS OUR LIFE FOR 0.3065, NOT FOR 0.295.**
`dev/single-misses.mjs` read `c.cycleLife` AFTER setting
`c.state.wireSize` to the REFERENCE's wire - so the getter reported the
right figure for the wrong spring, and I compared it against the
reference's 0.295 figure at a different weight. Our 16,459 against their
16,000 for 0.3065 is 3%, entirely consistent.

**THE REAL NUMBERS, computed per candidate and printing both:**

```
weight    our 0.295   our 0.3065   reference
   700       13,802       22,716
   720       12,100       19,915
   735       10,989       18,087   0.295  -> 11,000    agreement to 0.1%
   750       10,000       16,459   0.3065 -> 16,000
```

**OUR MODEL AGREES TO 0.1% AT 735 lb, AND AT 750 lb IT LANDS EXACTLY ON THE
10,000 TARGET.** `dev/single-misses.mjs` now prints the margin and it reads
**1.000**. The rule takes the softest candidate whose life REACHES the
target, `10,000 >= 10,000` admits it, and the reference's own figure falls a
hair under and steps up.

**SO IT IS A TIE AT THE THRESHOLD, AND IT IS IRREDUCIBLE.** Two models that
agree to a tenth of a per cent straddling a line by a hundredth of one
cannot be sorted by any rule. Requiring strictly-greater-than would match
this reading by luck and be wrong in the other direction for the next door
that lands at 10,000.4 where the reference says 10,001. **Not acted on.**

**SO SINGLE IS 99.84%, AND BOTH REMAINING MISSES ARE CORNERS WITH NO FIX:**

```
5 1/4" D400-144 3spr 750lb   wire one step soft   MARGIN 1.000
5 1/4" D400-144 2spr 474lb   length 63.25 vs 63   quarter inch, one reading
```

**THE LESSON IS THE FOURTH OF ITS FAMILY AND THE WORST.** After
`i.springId`, `c.singleWireSize` and `duplexCycles` returning `"48,000"`,
this one was a getter read AFTER ITS OWN INPUTS WERE CHANGED UNDERNEATH IT -
no invented name, no wrong type, just a correct number about a different
question. **Capture before mutating, and name the input you asked about.**

And it is the second time this file has carried an inference from a
diagnostic as a fact about the world - the first being the `aa_spring_stock`
"corrupt coil" that never existed. Both times the measurement was one command
away and the write-up came first. **The tool is fixed so it cannot say this
again**, which is the only durable part of the fix.

##### CONCENTRATED PULLS: WHERE DATA STILL PAYS, MEASURED (owner, 2026-11-12)

*"could you do any more things to improve the accuracy, like more runs
concentrated at the problematic areas"* - asked a fourth time, and the
previous answers had tested the WRONG UNIT.

**THE FITTER'S UNIT IS (rung, spring count), NOT THE RUNG.** `lineByCount`
holds a separate line per spring count, so a rung can hold 320 readings while
the 2-spring group inside it holds 9. `rung-target-sample.mjs` fills RUNGS, so
"the rung is at target" never meant "the group that is failing has any data".
Batch S2 and every earlier answer tested rungs.

**`dev/group-density.mjs` SETTLES IT - THE CURVE HAS AN ELBOW AT 25:**

```
group size    groups   readings   failures   failure rate
1-9              46        187         28    14.97%
10-24            20        332          9     2.71%
25-49            31       1159         19     1.64%
50-99            30       2160         42     1.94%
100-249          44       6249        121     1.94%
250+              4       1876         37     1.97%
```

**FLAT FROM 25 UPWARD** over 11,444 readings and four bands. So **S2 bought
nothing because 124 readings was already deep inside the flat zone** - that
is now explained rather than merely observed. And "concentrate on the worst
groups" cannot work: `0.295/0.2437 2spr` fails at 17% on 176 readings, which
is a hard group, not a thin one.

**BELOW 10 READINGS DATA PAYS 8x**, and 22 thin groups carried 28 failures.
`dev/group-target-sample.mjs` aims at those, targeting **25** rather than 320.
Reachability was checked first: 15 of 22 take >=20 draws in 60,000; one got
zero in 120,000. A rare group is rare in the door space.

###### AND I SHOULD HAVE PREDICTED THE YIELD FROM MY OWN NOTES

**28 CLEAN OF 376 = 7.4%.** The thin groups are thin BECAUSE they are heavy
wire - 0.4531 to 0.625 - and this file already records that every door needing
outer wire past 0.4375 trips *"wire size exceeds 0.4375 maximum"*, and that
the V16 heavy batch came back **zero** clean. The density curve cannot see
which rungs it is pointing at. **Check what a target IS, not only how thin.**

**BUT IT HELPED ANYWAY, AND FOR THE V16 REASON**: a flagged reading's WIRE and
cycle figures are sound even where its length is not. On the never-tuned
validation sets, CLEAN readings:

```
seed 61006       wire 99.4% -> 100.0%    length 97.7% -> 98.9%
seed 20261007    wire 98.9% -> 98.9%     length 96.6% -> 96.6%
seed 20261009    wire 99.5% -> 99.5%     length 97.3% -> 97.3%
   all three FLAGGED bands improved: 84.5->86.6, 87.0->89.2, 88.0->89.6
```

```
band                          n     before    after
inside 96"  (recommended)   11839    98.06%   98.20%
96-120"     (supported)       489    91.98%   93.66%
over 120"   (DISCLAIMED)      268    61.57%   61.57%
ALL DUPLEX                  12596    97.06%   97.25%
```

Golden **725 byte-identical**, **20 invariants pass**, **0 failed 0 errors of
348**, `spring_calculator` regenerated. ORDERABLE - what a customer can
actually buy - unchanged at 99.6% wire / 97.8% length.

###### THE NEAR-MISS: A DERIVED CORRECTION FITTED ON TOP OF ITSELF

After the refit I re-ran `derive-over120.mjs` and it reported **"0 rungs carry
an offset, baseline 61.5%"** - which reads as *the correction is no longer
needed, the real data has fixed it properly*. I wrote that conclusion down and
installed an empty table.

**`envelope.mjs` CAUGHT IT.** With the table empty the band fell straight back
to **43.28%** - the offsets had been working all along. The deriver gates on
`c.duplexInnerLength`, which is the engine's output **after the offsets are
applied**, so it was fitting a correction on top of itself and correctly
finding nothing more to add.

**THE SAME FAMILY AS THE `cycleLife` MISS THE DAY BEFORE** - a correct
measurement of the wrong thing. Fifth of that family. **A derived correction
must be fitted against output that does not already contain it.**

Refitted properly (table emptied first) it returns **12 rungs worth +42
readings out of sample**, better than the 10 rungs and +34 of 2026-11-11 -
because the new heavy-rung readings sharpened it.

**`sh dev/apply-over120.sh` NOW DOES EMPTY -> DERIVE -> INSTALL** so the order
cannot be got wrong, and the deriver's header says why in full.

###### SO: IS THERE MORE TO BUY?

- **Duplex, thin groups: spent.** 21 of 22 fed; the yield is 7% and what it
  buys is wire, not length. A second pass would cost 400 requests for
  perhaps another 0.1 point.
- **Duplex, groups over 25 readings: provably nothing.** The curve is flat.
- **Single: nothing.** Both remaining misses are irreducible corners - a
  threshold tie at margin 1.000 and a quarter inch on one reading.
- **What is left is the FORM**, as it has been since 2026-11-10.

##### THE TWELFTH FORM WON, AND IT WAS THE FIRST ONE MEASURED RATHER THAN INVENTED (2026-11-12)

*"alright, so is there no avenues left to explore to find how to increase
duplex accuracy"* - asked after being told the work was finished. **It was not
finished, and the answer was a form, which is what every entry above said was
required.**

```
band                          n     exact BEFORE    exact AFTER
inside 96"  (recommended)   11839      98.20%         98.20%   <- UNCHANGED
96-120"     (supported)       490      93.66%         94.08%
over 120"   (DISCLAIMED)      608      61.57%         67.93%
```

Golden **725 byte-identical**, **20 invariants pass**, `spring_engineering`
**0 failed 0 errors of 348**, `spring_calculator` regenerated.

**THE MEASUREMENT CAME FIRST, AND THAT IS THE WHOLE DIFFERENCE.** Eleven forms
had been tried for this band and eleven lost to the per-rung constant, every
one of them a shape somebody thought of. The twelfth came from looking at what
the band's implied bonus actually LOOKS like past the gate:

```
0.5312/0.4218 1spr   n=20   levels: -1:3   0:17
0.5625/0.4531 1spr   n=17   levels: -1:3   0:14
0.625/0.49    1spr   n=24   levels: -2:3   -1:10   0:10
0.2625/0.2253 4spr   n=21   levels: 0.25:14   1.25:7
```

**EXACTLY TWO LEVELS, ONE INCH APART, IN EVERY SINGLE GROUP** - never a
spread. A constant per rung can only pick the majority level and must lose the
other, which is precisely the 53% it was scoring. **The residual had been
telling us its own shape all along**; the earlier entry even names "a pile at
+1 and +2" as the thing to look for and then reasons past it.

**AND THE SEPARATOR IS THE FLOOR OF THE ACTIVE LENGTH.** Frac, door height,
weight and cycle count were all tried; floor is the only one that generalises,
and frac actively loses. That is the SAME variable `splitByCount` splits on
in-envelope - where the fitter has never produced a split above floor 59.

**WHY THE FORM IS RIGHT RATHER THAN LUCKY, STRUCTURALLY.** In-envelope the
bonus is a line in floor CLAMPED to two levels (`lo`/`hi`). Past 120" that
line saturates, so the second level it wants is unreachable by construction -
and this table is exactly the mechanism that supplies it. The constant was the
saturated level; the two-level entry is both of them.

**FIVE SHUFFLES, FIVE WINS**, because 606 readings against ~75 parameters is
enough freedom for one lucky split:

```
seed        none    const (shipped)   two levels on floor
20261112   46.4%        54.3%              59.6%   WINS
61006      46.4%        51.7%              60.1%   WINS
20261007   46.4%        53.5%              57.6%   WINS
20261009   46.4%        53.3%              60.4%   WINS
777001     46.4%        53.3%              59.1%   WINS
POOLED     46.37%       53.20%             59.34%   +6.14 points
```

**QUOTE 59.3%, NOT 67.93%** - the first is out of sample over 3,030 scorings,
the second is the shipped table measured on data it was fitted to. The
deriver's own guard ladder settles on **min 8 readings per rung** and reads
62.4% against a 46.6% baseline.

**NEARLY EVERY ENTRY IS `lo: 0, hi: 1`**, which is what makes it readable
rather than a curve: below a per-rung threshold on the active length no
correction is needed at all, and above it exactly one inch. **The overshoot
has a point where it STARTS**, and the table now says where, per rung.

**SIMPLER IS USUALLY BETTER IN THIS PROJECT AND THIS IS THE ONE PLACE IT WAS
NOT.** `LINE_LEVELS`, the per-group capacity experiment and the per-rung line
all lost to the simpler option. Here three parameters per rung beat one - and
the reason is that the extra freedom was MEASURED to be needed (two levels are
visibly there) rather than hoped to be.

###### AND THE CIRCULARITY TRAP BIT A SECOND TIME, IN THE DIAGNOSTIC

The first split-half run of this reported **baseline 57.6%, shipped constant
52.3%** - no correction beating the correction, which is impossible and read
as "the table is now harmful".

**`DUPLEX_LONG_OFFSET` IS NOT EXPORTED OFF THE HARNESS**, so
`mod.DUPLEX_LONG_OFFSET?.[rung] ?? 0` silently resolved to zero and the
un-correction did nothing. "No correction at all" was therefore the SHIPPED
TABLE's own score, and every candidate form was being fitted on top of it.
Reading the table from `dev/over120-offsets.json` instead put the baseline
back to 46.4% and the real answer appeared.

**SIXTH OF THE FAMILY** - after `i.springId`, `c.singleWireSize`,
`duplexCycles` returning `"48,000"`, `cycleLife` read after its inputs
changed, and the deriver fitting on corrected output. Five of the six are the
same mistake in two flavours: **an invented or absent field read as a default,
and a correct measurement of the wrong thing.** The tell both times was a
number that could not be true - a baseline beating a fit, a correction
reporting itself unnecessary.

**AN OPTIONAL CHAIN IS NOT A SAFE WAY TO READ A TABLE THAT MUST BE THERE.**
`?? 0` turned a missing export into a plausible zero. Where the value is
required, read it from its source of truth and let it throw.

##### PAST 120": FIVE MORE FORMS TRIED, AND THE HEADLINE GOT WORSE ON PURPOSE (owner, 2026-11-12)

*"we really need to fix those duplex springs that are over 120", what can we
do for those?"*

**READ THE NUMBER CHANGE FIRST, BECAUSE IT LOOKS LIKE A REGRESSION AND IS
NOT:**

```
band                        before            after
over 120"       268 readings  61.57%    608 readings  56.25%
exact COUNT              165               ->   342
```

The percentage fell because **340 of the hardest doors that exist joined the
denominator**. Nothing regressed: the three never-tuned validation sets read
*identically* before and after, golden is 725 byte-identical, inside-96" is
unchanged at 98.20%, and 96-120" improved to 94.08%. Same shape as batch V15 -
coverage, not a headline.

**AND THE NEW FIGURE IS THE HONEST ONE.** Out of sample on 603 readings the
correction is worth **+7.6 points (46.6% -> 54.2%)**, where the same split-half
on 266 readings read **+13.9**. The old number was flattering because the band
was small and easy. Quote 54.2%.

###### THE RESIDUAL AFTER THE CORRECTION - NOBODY HAD LOOKED

Every earlier measurement of this band was taken BEFORE any correction
existed. `dev/over120-residual.mjs` looks after it, and it must MEASURE
corrected output where `derive-over120.mjs` must FIT uncorrected output -
same engine, opposite requirement, which is why that near-miss happened.

**THE BIAS IS GONE**: 44 short against 53 long, median 0.00, where before the
correction it was 143 long against 4 short. So no further constant can win -
that is settled rather than assumed.

**AND THE FAILURE IS NOT EVENLY SPREAD, WHICH IS THE USEFUL PART:**

```
past 120"     n    exact     short  long
0-10"        47   76.6%        9      2
10-25"       54   59.3%       17      5
25-50"       60   73.3%       10      6
50-100"      48   66.7%        7      9
100-+"       53   39.6%        1     31     <- springs over 220"
```

**Just over the line we are at 76.6%.** The catastrophic bucket is springs
past **220 inches** - over eighteen feet - where the reference's own answer is
nearly twice the length it says it supports. That is where the 56% comes
from, and it is not a number anybody can act on.

###### FIVE FORMS, ALL MEASURED, ALL LOST

```
form                                       out of sample
no correction                                     43.6%
per-rung CONSTANT (shipped)                       57.5%
a global second term (per-inch or flat)      no gain even IN-sample
keyed on (rung, SPRING COUNT)                     51.5%
frac-banded per rung                              51.1%
one global frac rule on top of the constant       +0
```

**THE SPRING-COUNT KEY LOSING IS WORTH KEEPING.** The main bonus table keys
per spring count via `lineByCount`, so copying that here looked obviously
right - and it costs six points, because it halves the readings per key. The
density curve again: freedom that is not paid for in generalisation is
freedom that chases noise.

**AND FRAC CARRIES REAL SIGNAL THAT CANNOT BE USED**, which is the subtlest
result of the day:

```
residual -1"   median frac 0.547
residual  0    median frac 0.440
residual +1"   median frac 0.200
```

Monotone, and in the direction you would predict. But the distributions
overlap (p10-p90 of 0.16-0.91 against 0.01-0.72), so a per-rung cut on five
readings cannot find the threshold, and **one global rule fitted freely chose
+0 on BOTH sides in BOTH halves**. A signal being real is not the same as its
being exploitable.

###### BATCH L1: THE BAND HAD NEVER BEEN FED DIRECTLY

`dev/group-target-sample.mjs` EXCLUDED it by construction - its filter was
`duplexOuterLength <= 120` because it was chasing in-envelope groups - and
V16 only reached it by accident. So the offsets were fitted on about **eight
readings a rung**, squarely inside the regime where `group-density.mjs` says
data pays eight times over.

`dev/over120-target-sample.mjs` aims there. **360 requests, 340 usable, ZERO
clean** - and the zero does not matter here, which is the distinction worth
recording: `derive.mjs` drops a flagged reading's LENGTH from the rung fit,
but `derive-over120.mjs` fits the length error directly against whatever the
reference returned, so **flagged readings feed this table and not that one**.

The refit then chose a **stricter** guard - min 8 readings a rung rather than
min 3 - kept 10 rungs rather than 12, and came out **better**: +46 out of
sample against +42. More data per rung lets the fit afford to be choosier.

###### SO WHAT IS LEFT FOR THIS BAND

- **The form is spent.** Seven variants now, counting the per-rung line and
  global drift from 2026-11-11. The per-rung constant is the ceiling.
- **Data still pays a little**, but it buys a better-founded table rather than
  a better percentage, and each batch makes the headline look worse because
  the doors it adds are harder than the ones already held.
- **The honest product answer has not been built**: a duplex pair past 120" is
  an extrapolation past what Service Spring supports, and the page prints the
  figure without saying so. One getter and one line. **NOT DONE, because the
  owner's standing rule is that the duplex message REPLACES the wire warning
  rather than stacking** - so where a third note goes is his call, not mine.

##### MAX DOOR HEIGHT IS 220", AND THAT RE-CUTS THE WHOLE BAND (owner, 2026-11-12)

*"our max height for doors is 220" so it is a possibility that we will need
to make springs for doors of that height, so keep looking for answers in any
way that you can"*

**I HAD DISMISSED THE BAND AS ABSURD DOORS AND THAT WAS WRONG.** The entry
above reads "springs over 220 inches - over eighteen feet - where the
reference's own answer is nearly twice the length it says it supports", and
calls it "not a number anybody can act on". Every earlier cut of this band was
by SPRING length, which is a derived quantity nobody orders.
`dev/by-door-height.mjs` cuts it by the thing a customer actually asks for:

```
by DOOR height                   n    exact   wire right
0-96" tall                    5129   97.06%    99.45%
96-144" tall                  5295   96.22%    99.11%
144-180" tall                 1446   95.16%    98.89%
180-220" tall                  813   93.48%    99.38%
220"+ tall (outside envelope)  254   86.61%    99.21%

DOORS HE CAN BUILD (<=220")  12683   96.26%    99.24%
```

**SO THE ANSWER TO HIS BUSINESS QUESTION IS 96.26%, AND 93.48% AT THE 220"
LIMIT** - not 56%. And the WIRE at 180-220" is **99.38%**, better than the
overall, which is the figure that decides whether a door is sprung safely.

**AND THE PAST-120" FAILURES ARE HEAVY DOORS, NOT TALL ONES:**

```
past-120" band, by door height    n    exact
0-144" tall                     348   49.43%   <- the WORST, and they are SHORT
144-180" tall                    85   62.35%
180-220" tall                   113   67.26%
220"+ tall                       62   66.13%
```

Only **62 of 608** are doors taller than 220". The rest are ordinary heights
needing long springs because they are heavy, and every one is orderable. The
"absurd doors" framing was exactly backwards.

###### THE REFERENCE IS PERFECTLY DETERMINISTIC PAST 120"

All 12,937 readings assume it is and nobody had checked. Fifty doors re-asked
- **30 we FAIL and 20 we PASS as a control**, so the result could not be read
as "hard doors are noisy":

```
SAME answer as before: 50      DIFFERENT: 0
```

**SO THE 55% IS OUR ERROR AND THE TARGET IS CLEAN.** That also kills a
reading I had written down an hour earlier: the flat mechanism search below
looked like "noise in the target", and it is not. The band is winnable in
principle.

###### NO MECHANISM, IN ANY VARIABLE (`dev/over120-mechanism.mjs`)

Flat everywhere, which is why the search is recorded rather than repeated:

```
weight against the drum's rating   54.5 / 55.3 / 61.3 / 51.4%   (0 clamp cases)
spring count 1/2/3/4               61.4 / 55.5 / 54.5 / 50.0%
lb per spring (5 bands)            70.8 / 49.6 / 48.0 / 66.2 / 57.9%   non-monotone
cycle target (5 bands)             flat 48-58%
the four crossed cells             50-63%
```

###### TEN CORRECTION SHAPES, AND THE CONSTANT STILL WINS

```
no correction                                   46.4%
per-rung CONSTANT                               54.8%   <- shipped
two levels per rung + ONE global frac cut       55.3%   best of 26 configs = noise
per-rung LINEAR (2 params)                      52.1%
keyed on (rung, spring count)                   51.5%
frac-banded per rung (3 params)                 51.1%
per-rung SCALE (raw * k)                        49.3%
per-rung EXCESS scale                           48.0%
a global second term on top          no gain even IN-sample
one global frac rule on top                     +0
```

**AND NOW THERE IS A REASON THE CONSTANT IS RIGHT RATHER THAN LUCKY.** Each
rung's bonus is a line in floor(active length) CLAMPED to two levels, so past
120" the line saturates at `hi`. A per-rung constant is exactly the saturated
level the clamp cannot reach - **it is not a bolt-on, it is the long-regime
bonus the existing form cannot express.** What it cannot do is supply TWO
levels, which is what the residual pile at -1" and +1" is asking for, and
every attempt to supply two has lost or tied.

**THE +3 READINGS AT cut 0.55 ARE NOT A FINDING.** Thirteen cuts by two
minimums is 26 configurations, the best of them beat the baseline by three
readings of 606, and the cut was chosen by looking at the holdout. That is a
selection on the test set, not an out-of-sample gain.

###### SO WHERE THE ERROR ACTUALLY IS, AND WHAT IT WOULD COST

A clean deterministic target, ten output transforms exhausted, seven
explanatory variables flat. **The information is already lost by the time the
output exists** - which puts the error inside `duplexActiveLength`, the
stiffness model, in the long regime.

Fixing that means a long-regime term INSIDE `derive.mjs` - refitting sMult/K
or letting the bonus line fit a separate band for floor > 119 - rather than
correcting its output. **That is the first thing all session that could move
this number, and it is also the one thing that risks the 98.20% in-envelope.**
Not attempted; it needs its own session with the never-tuned sets, the golden
snapshot and `envelope.mjs` all watched, and a revert ready.

###### BATCH L1 AND THE TOOLS

`dev/over120-target-sample.mjs` fed the band directly for the first time -
360 requests, 340 usable, **zero clean**, which does not matter because
`derive-over120.mjs` fits against whatever length the reference returned where
`derive.mjs` drops flagged lengths. Corpus 12,596 -> 12,937.

The refit chose a **stricter** guard (min 8 rather than 3), kept 10 rungs
rather than 12, and came out better: +46 out of sample against +42.

##### THE FITTER'S OWN GATES: SWEPT, CONFIRMED, AND REJECTED (2026-11-12/13)

*"is there anythng left that can be done t improve the accuracy"* - and there
was a real gap: **only `LINE_LEVELS` had ever been swept.** Three knobs gate
the fit itself and were left at whatever they were first set to:

```
SPLIT_MIN_SIDE  readings needed either side of a floor split   (8)
LEVEL_SUPPORT   share of a group a bonus level must carry      (0.06)
LINE_SLACK      misses a line fit may tolerate                 (0.18)
```

**NOTHING SHIPPED. The answer is no**, and the way it came out is worth more
than the answer.

**WHY IT WAS WORTH ASKING - the twelfth-form method pointed in-envelope.**
`dev/inenv-shape.mjs` shows the two biggest failing groups are TWO-level with
500+ readings each:

```
0.2625/0.2253 4spr   558 readings  13 fails   levels 0.25:405  1.25:153
0.2625/0.2253 3spr   473 readings   7 fails   levels 0.25:347  1.25:126
```

The form ALLOWS two levels, so those failures are neither capacity nor data.
**53 of the 128 in-envelope failures sit in groups of that shape**; 46 sit in
4+-level groups, which is the capacity experiment already run twice and lost.
That reasoning still stands - it simply is not the GATES that hold them.

**THE SCREEN (fold 0, 2,587 held-out readings) LOOKED PROMISING:**

```
baseline (installed)   2413      SPLIT_MIN_SIDE=4    2413   <- IDENTICAL
LEVEL_SUPPORT=0.03     2417      SPLIT_MIN_SIDE=16   2413   <- IDENTICAL
LEVEL_SUPPORT=0.12     2405      LINE_SLACK=0.10     2423   <- best, +10
                                 LINE_SLACK=0.26     2414
```

**AND THE CONFIRMATION ON FOUR UNSEEN FOLDS KILLED IT:**

```
fold   baseline   LINE_SLACK=0.10   delta
  1      2409          2408           -1
  2      2395          2408          +13
  3      2394          2407          +13
  4      2407          2399           -8
TOTAL    9605          9622          +17   over 10,351 readings  (+0.16 pts)

per-fold delta: mean +4.25  sd 10.50  se 5.25
t = 0.81 on 3 df (needs 3.18)     95% CI  -12.5 to +21.0
2 wins, 2 losses
```

**THE CONFIDENCE INTERVAL STRADDLES ZERO AND THE WIN COUNT IS A COIN TOSS.**
Not shipped.

###### THE REAL FINDING: THE SCREEN COULD NEVER HAVE WORKED

**THE PER-FOLD STANDARD DEVIATION IS 10.5 READINGS**, so a single fold cannot
resolve anything smaller than about **+/-21**. Every result in that fold-0
screen - `LEVEL_SUPPORT` +4, `LINE_SLACK` +10 - was **inside the noise
floor**. The screen was not a weak test of those knobs; it was incapable of
testing them at all, and I read its ordering as signal. The "monotone in both
directions" argument for `LEVEL_SUPPORT` (+4 / baseline / -8) was three
numbers drawn from a distribution with sd 10.

**SO: MEASURE THE NOISE FLOOR BEFORE TRUSTING A SCREEN.** One baseline run on
two different folds would have cost twelve minutes and shown the spread
immediately. This is the same family as the "+3 readings at cut 0.55" result
past 120" - a small difference taken as a finding - except there it was
selection across configs and here it was a screen with no resolving power.
**Both failures are "I did not ask how big an effect this test can see."**

**ONE NEGATIVE IS SOLID, AND IT IS SOLID FOR A DIFFERENT REASON.**
`SPLIT_MIN_SIDE` at 4 and at 16 returned **exactly 2413**, the same number as
the baseline, because the fitted table was byte-identical - not a small
difference but NO difference. That is not subject to the noise floor at all,
and it kills a lead recorded the same day: the floor-split gate is NOT what
stops `splitByCount` reaching the long regime. **Do not chase that again.**

**THE TOOLING IS COMMITTED** - `dev/knob-sweep.sh` (screen and confirm) and
`dev/inenv-shape.mjs`, both carrying these numbers in their headers, because
they lived in `/home/odoo/logs` and that is how this repository has lost
tooling before.

**EVERY FOLD INSTALLS A THROWAWAY TABLE INTO THE ENGINE FILE.** The script's
trap restores it, but **never commit while a holdout run is going** - that
would ship a one-fifth-of-the-corpus table as the product. `git status` and
`grep -c "lo:"` before any commit that follows this work.

**`pkill -f confirm.sh` KILLED MY OWN SHELL** (exit 144) before the heredoc
had written the script, so the relaunch failed with "cannot open" and the
engine file was left holding a fold's table. Kill background jobs BY PID from
`ps`, never by a pattern a tool call's own shell matches.

###### SO THE LIST OF SPENT LEVERS IS NOW SIX

More data; more capacity globally; more capacity per group; coil-count
quantisation; the IPPT inversion; and now the fit's own gates. What remains
for in-envelope duplex is unchanged and is named above: **a long-regime term
INSIDE `derive.mjs`** rather than a correction to its output - the one thing
that risks the 98.20%, and which needs its own session with the never-tuned
sets, the golden snapshot and `envelope.mjs` all watched and a revert ready.

##### THE IN-ENVELOPE FAILURES ARE THRESHOLD STRADDLERS (2026-11-13)

*"ok anything else you can try?"* - after six levers had been spent. Yes, one,
and it was a METHOD rather than a knob: **nobody had ever looked at a single
in-envelope failure.** Every measurement before this was an aggregate - group
shapes, knob sweeps, form ladders, fold scores - while the only two things
that ever worked in this project came from printing one concrete case.

`dev/miss-margin.mjs` computes, for every failure in a plain two-level group,
its distance from the threshold that decided it:

```
bonus  = frac > (a + b * floor) ? hi : lo
margin = frac - (a + b * floor)
```

**THE FAILURES HUG THE BOUNDARY, 18x OVER:**

```
|margin|     failures        all readings
0-0.01       28  40.0%       203   2.2%
0-0.025      44  62.9%       554   5.9%
median       0.0133          0.2490          <- 19x closer
```

**AND THEY STRADDLE IT, WHICH IS WHAT CLOSES THE QUESTION:**

```
we said HI, reference wanted LO:  30
we said LO, reference wanted HI:  33
neither level was right:           7   <- outside the form entirely

sliding every boundary IN-SAMPLE, knowing the answers: recovers 5 of 70
and ZERO on the two biggest groups (0.2625/0.2253 4spr, 0.289/0.2343 2spr)
```

**MOVING THE LINE FIXES 30 AND BREAKS 33.** Even granted perfect hindsight
and a free parameter per group, the best a differently-placed threshold can
do is five readings - and that is the CEILING, before cross-validation takes
most of it back. The boundary is not misplaced; the readings are ambiguous at
the resolution we can compute them to.

**THIS IS THE THIRD INSTANCE OF ONE MECHANISM, AND THAT IS THE FINDING.**

```
54 duplex WIRE misses      27 softer / 27 stiffer    symmetric
 1 Single WIRE miss        margin exactly 1.000      a tie
63 duplex LENGTH misses    30 one way / 33 the other  straddling
```

All three are **a threshold decision taken on a quantity known to about a per
cent**, and all three are irreducible for the same reason: no placement of a
boundary can sort readings whose true position is uncertain by more than the
distance they sit from it.

**SO THE 53-IN-TWO-LEVEL-GROUPS OBSERVATION IS NOW EXPLAINED.** The earlier
entry is right that those failures are neither capacity nor data nor the
gates - and the reason is that they are not a property of the BONUS TABLE at
all. They are the precision of `duplexActiveLength` showing through it.

**WHICH NAMES THE TARGET IN A NUMBER FOR THE FIRST TIME: 0.0133.** That is
the median failing margin, in fractional inches of active length. An active
length accurate to about one hundredth of an inch better than today's would
halve these failures, and nothing else will touch them. That is the SAME item
already standing as the one remaining lever - the stiffness model inside
`derive.mjs` - except the evidence now covers the whole range rather than
only past 120", and it comes with a precision target instead of a hope.

**SEVEN READINGS WANTED NEITHER LEVEL**, so even a perfect active length
leaves those: the two-level form genuinely cannot hold them.

##### THE LAST LEVER, MEASURED AND CLOSED (owner, 2026-11-13)

*"as long as you can revert any changes the can cause the accuracy to go down
you can make any tests you want, they can aslo take as long as you want"* -
so the one remaining item was finally attempted: the stiffness model inside
`derive.mjs`, standing since 2026-11-12 as *"the first thing all session that
could move this number"*.

**IT CANNOT MOVE IT, AND THAT IS NOW PROVED RATHER THAN ARGUED.**

###### THE ARGUMENT: `b` ALREADY ABSORBS A STIFFNESS SCALE ERROR

A two-level group decides by `frac > a + b*floor`, which is the same as
`active > floor*(1+b) + a`. Scaling `duplexActiveLength` by (1+eps) moves
frac by about `eps*floor` - **which IS a change in `b`**. The fitted slope has
been quietly undoing any linear scale error in the active length all along,
per rung and per spring count.

###### THE PROOF: PERTURB sMult AND REFIT

```
BASELINE (sMult as shipped)       2413 / 2587
sMult x 1.003, then REFITTED      2413 / 2587    IDENTICAL
sMult x 1.010, then REFITTED      2413 / 2587    IDENTICAL
```

**A ONE PER CENT PERTURBATION OF THE STIFFNESS MODEL - seventy-five times
the 0.0133 median failing margin - REFITS TO THE SAME SCORE.** The fitter
re-absorbs it completely. Refitting sMult or K is not a lever; it is a
reparametrisation of something already fitted.

###### AND NO MISSING INPUT DISAMBIGUATES THE STRADDLERS EITHER

What `b` cannot absorb is error varying with something OTHER than floor. So
`dev/missing-variable.mjs` asks whether any input the decision does not
currently see predicts which side the reference chose - door height, weight,
lb per spring, cycles, radius, hi-lift, active length, turns and the required
IPPT, with `floor` and `frac` as controls.

```
AT THE BOUNDARY (|margin| < 0.05, 1067 readings) the two answers differ by:
  frac +5.8   hiLift -2.0   cycles +1.1   radius -0.9   ...   turns +0.0

PREDICTING THE SIDE, c fitted on one half and scored on the other:
  noise floor  512.5 of 533, sd 3.39  -> a candidate must beat it by 6.8
  EVERY variable scored +0.0 or WORSE
```

**`frac` IS A CONTROL AND ITS +5.8 IS THE EXPECTED ARTEFACT** - `margin` is
`frac - (a + b*floor)`, so inside a margin band frac tracks the answer by
construction. Everything real is noise: 33 tests were run and one or two at
|t| ~ 2 is what chance gives.

###### THE FIRST VERSION OF THAT TEST WAS DOMINATED AND SAID NOTHING

Scoring a GLOBAL `c` over all 9,398 readings returned **exactly** the
baseline for all eleven candidates - every fold chose c = 0. A correction big
enough to flip a reading sitting 0.01 from its boundary also moves the 8,850
sitting nowhere near one, so the easy readings drown the question. **ASK THE
QUESTION WHERE IT LIVES**: restricted to the boundary band, the test has
power and still finds nothing.

###### SO IN-ENVELOPE DUPLEX LENGTH IS CLOSED ON SEVEN LEVERS

```
more data                          measured, flat above 25 readings a group
more capacity, globally            loses 2.45 points
more capacity, per group           loses 2.07 points
coil-count quantisation            refuted by a test with power to confirm
the IPPT inversion                 19.26% against the table's 98.81%
the fitter's own gates             +17 of 10,351, CI straddles zero
the stiffness model                REFITS TO AN IDENTICAL SCORE
```

**WHAT IS LEFT IS NOT A LEVER BUT A LIMIT.** 63 of 70 failures straddle their
threshold within a hundredth of an inch; no boundary sorts readings whose
position is uncertain by more than their distance from it. The same mechanism
as the 54 duplex wire misses and the Single tie at margin 1.000.

**NOTHING WAS SHIPPED AND NOTHING WAS LEFT MODIFIED.** The perturbation runs
install throwaway tables; the script's trap restores the engine and `git
status` was checked clean afterwards, with the 24-rung table and all 48 sMult
values intact.

##### THE CYCLE MODEL, CHECKED AGAINST DIRECT SUPERVISION FOR THE FIRST TIME (2026-11-13)

Every accuracy session has been about LENGTH, and every WIRE miss ever
recorded - 54 duplex and the one Single - is a threshold decision on cycle
life. **The cycle model had never been checked against anything.**

**IT HAS THE ONE THING LENGTH DOES NOT: DIRECT SUPERVISION.** The reference
REPORTS its cycle figure in every response. The raw pull and eval files carry it on
**6,932 readings** - and the CORPUS carries it too, on **12,932 of 12,941**,
as a top-level `referenceCycles` key. The entry first written here said the
corpus discarded it; that was wrong, and wrong because I looked only inside
`expect`. The conclusions below stand - they were drawn on the smaller set and
the larger one is the same data - but **`referenceCycles` is the better source
and needs no raw files**.

**AND NOTHING ABSORBS AN ERROR THERE**, which is what made it worth doing.
In the length model the fitted slope `b` absorbs a scale error, which is why
refitting the stiffness model changed nothing. The cycle targets are FIXED
CONSTANTS - 10,000 / 25,000 / 50,000 / 100,000 - so a one per cent bias moves
real decisions and nothing undoes it.

`dev/cycle-error.mjs` compares, on the 3,851 clean readings where our wire
ALREADY matches theirs (anything else compares two different springs).

###### THE EXPONENTS ARE RIGHT, AND THAT IS NOW MEASURED

```
OUR cycles / THEIRS          p10    median    p90
by wire 0-.25 ... .4-.47   0.973  0.999..1.007  1.028   <- FLAT, no drift
by spring count 1/2/3/4           1.004..1.001          <- FLAT
```

A median that drifted with wire size would mean `CYCLE_WIRE_EXPONENT` is off.
It does not drift. The three constants - `CYCLE_COEFFICIENT 124205`,
`CYCLE_WIRE_EXPONENT 2.79`, `CYCLE_EXPONENT 4.67` - are not the problem.

###### THE REFERENCE REPORTS ONLY MULTIPLES OF 1,000

**All 6,923 figures, without exception.** Under 20,000 the distinct values are
9000, 10000, 11000 ... So at an 11,000-cycle answer its own reporting
granularity is **+/-4.5%**.

That killed a finding before it was believed. The first cut showed the 10,000
target reading **1.3% high with only 45.7% within 2%**, against ~1.000 and 81%
at every other target - which is the commonest target, and high means we think
a spring lasts longer and pick a SOFTER wire. It is the rounding: a declining
density of true values inside each 1,000-wide bin biases the ratio upward.
**Cycle agreement can never be measured to better than +/-500.**

###### SINGLE'S CYCLE MODEL IS EXACT

```
rounded to the reference's own precision:   Single 1245/1245 = 100.0%
                                            Duplex  41.9% exact, 93.2% +/-1 step
```

**Every clean Single reading reproduces the reference's cycle figure exactly.**
That independently confirms what the Single wire miss was already argued to be:
a pure threshold tie at margin 1.000, not a model fault.

###### AND THE ROUNDING FLAG IS SETTLED BY MEASUREMENT, NOT BY ITS COMMENT

`duplexCyclesForStep(step, {rounded})` rounds TIPPT and turns to ONE DECIMAL
because the reference does - **not an output rounding, which is what the flag
name suggests and what I first assumed**. Measured both ways against the
reference's reported figure:

```
Duplex, ROUNDED tippt/turns     41.9% exact   93.2% within one step
Duplex, UNROUNDED               24.6% exact   60.7% within one step
```

The rounded figure is far closer - and **the wire DECISION deliberately uses
the unrounded one**. That looked like a free win. It is not:

```
wire accuracy, shipped (unrounded)   12839/12937 = 99.242%
wire accuracy, rounded selection     11689/12937 = 90.353%   <- 1,150 WORSE
```

**EIGHT AND A HALF POINTS WORSE.** The engine's choice is right and the comment
at the call site says why: each `K` was BRACKETED against the unrounded
comparison, so the two are coupled. Agreeing better with the reference's
*reported* figure does not mean agreeing better with its *decision*.

Reverted; engine byte-identical to the commit, both `rounded: false` call sites
intact.

###### SO LEVER EIGHT IS SPENT, AND THE WIRE MISSES STAND

The cycle model is exact where it can be checked exactly, its exponents do not
drift, and the one change that looked available costs nine points. The 54
duplex wire misses remain what they were measured to be in 2026-11-10: marginal
doors sorted by a threshold on a quantity known to about a per cent, half of
them one step soft.

**WORTH KNOWING FOR ANY FUTURE PULL**: `import.mjs` now keeps `cycles`,
`turnsOnSprings`, `totalInchPoundPerTurn` and `multiplier`, but **the corpus
`expect` still holds only the six**. Cycle supervision lives in the raw files
and will be lost if they are ever pruned.

##### THE LAST TWO UNMEASURED SLICES, AND THE LEDGER CLOSES (2026-11-13)

Asked again whether anything was left. Two slices had genuinely never been
looked at, and both are now measured.

###### DUPLEX WEIGHT IS SOUND, AND IT IS THE ONE THAT TOUCHES MONEY

`dev/envelope.mjs` scores a reading EXACT on wire and length. **Weight is a
third output the reference reports and nothing here had ever scored it for
duplex** - so a systematic weight error would have been invisible to every
tool in `dev/`. It matters more than a specification would: weight x the
per-pound rate IS the price.

```
11,754 readings with the wire right     p10/median/p90    within 0.5%
inner spring                            1.0000 all three      99.0%
outer spring                            1.0000 all three      99.0%
inner, where the LENGTH is right        1.0000 all three     100.0%
outer, where the LENGTH is right        1.0000 all three     100.0%
```

**Weight carries no error of its own.** The 1% shortfall is exactly the length
misses coming through, which is what the formula says should happen - wire
cross-section x length x density. Pricing is safe.

###### THE MULTI-LEVEL GROUPS ARE A DIFFERENT SHAPE, AND IT RESOLVES TO ONE GROUP

`dev/miss-margin.mjs` covered only PLAIN TWO-LEVEL groups; every group with
`cuts` or `mid` was skipped. That was 2,044 in-envelope readings and 54
failures never examined individually - the largest unexamined slice left.

```
                                     two-level      multi-level
failures within 0.01 of a threshold   40.0% (18x)    27.8% (5.5x)
failures FURTHER than 0.4 from one    12.9%          24.1%
median failing margin                 0.0133         0.0629
```

So a quarter of them are **not** straddlers. `/home/odoo/logs/farmiss.mjs`
named them, and all thirteen are **the same group**:

```
0.295/0.2437 2spr   x13   we gave 1.25, reference wanted 1
                          margins 0.408 to 0.493 - all BETWEEN thresholds
                          13 of 13 wanted a level the group ALREADY HAS
```

**THAT GROUP IS ALREADY DIAGNOSED ABOVE.** `group-shape.mjs` records it
carrying FIVE real bonus levels (`-1:2  0:84  0.25:2  1:26  1.25:62`) where
the fitter allows three. It has level 1; what it cannot do is place the
1-vs-1.25 boundary while also serving 0. That is capacity, and capacity was
measured twice - **globally -2.45 points, per group -2.07** - with this very
group noted as having "failed on both paths and memorised bands".

###### THE LEDGER

```
more data                      flat above 25 readings a group
more capacity, globally        -2.45 points
more capacity, per group       -2.07 points
coil-count quantisation        refuted by a test with power to confirm
the IPPT inversion             19.26% against the table's 98.81%
the fitter's own gates         +17 of 10,351, CI -12.5 to +21.0
the stiffness model            refits to a BYTE-IDENTICAL score
the cycle model                exact on Single; the one change costs 9 points
```

Plus twelve correction forms for the past-120 band, of which one won.

**WHAT IS LEFT IS ABOUT A TENTH OF A POINT**, and every route to it has been
tried: ~111 two-level straddlers where sliding every boundary in-sample
recovers five, 41 multi-level straddlers of the same kind, and 13 readings in
one capacity-bound group. **No further duplex work should start without a new
idea about the FORM**, and the three open items worth more than a decimal are
unchanged: the drum rule is known and unimplemented, the vendor disagrees
about filler length, and a past-120" figure is still printed without saying it
is an extrapolation.

##### TWO MORE LEVERS, PUSHED ON REQUEST, AND BOTH LOSE (owner, 2026-11-13)

*"as long as there is you should keep trying even if the gain is very small"* -
and he has been right to push before. So two things were found that had never
been tried. Both are negatives, and both are worth keeping because each had a
real argument behind it.

###### THE THRESHOLD SEARCH GRID IS NOT THE LIMIT

`b` is scanned over +-0.25 in steps of `1/B_STEPS` = **0.0005**. The threshold
is `a + b*floor`, so at a typical floor of 30 **one grid step moves it by 0.015
in frac** - and the median failing margin is **0.0133**. The grid is as coarse
as the errors it makes, which nobody had noticed.

```
baseline  B_STEPS=2000  step 0.0005     2413 / 2587
finer     B_STEPS=8000  step 0.000125   2411 / 2587    -2
```

Same range, four times finer, **two readings worse** against a noise floor of
sd 10.5. A finer search necessarily fits the TRAINING data better and
generalises no better - the extra precision chases noise. Costs four times the
run for nothing. **Do not re-raise B_STEPS.**

###### THE ALLOCATION HYPOTHESIS IS REFUTED

1,522 readings are held out of the fit by `fit: false`. Re-enabling them
WHOLESALE was measured at net -3 (p = 0.607) and dropped - but `derive.mjs`'s
own comment left the door open:

> *"uniform data lands on rungs in proportion to how often a door hits them -
> so it piles onto the four rungs already at 100% and barely touches the thin
> ones ... the allocation, not the data, may have been what failed."*

`ENABLE_UNFIT_RUNGS` was built for exactly that and **had never been used**.
The starved rungs were found by counting: `0.5625/0.4375` has **0 fitted
length readings and 14 held out**, `0.625/0.4687` 0 and 5, and four more would
roughly triple.

```
baseline                     2413 / 2587
8 starved rungs admitted     2410 / 2587    -3
```

**The same answer as the wholesale test, to within one reading.** Aiming the
held-out readings at the thin rungs does no better than admitting them all, so
the allocation was not what failed - the data simply does not help. That
hypothesis is now closed rather than open.

###### TEN LEVERS

```
more data                      flat above 25 readings a group
more capacity, globally        -2.45 points
more capacity, per group       -2.07 points
coil-count quantisation        refuted by a test with power to confirm
the IPPT inversion             19.26% against the table's 98.81%
the fitter's own gates         +17 of 10,351, CI -12.5 to +21.0
the stiffness model            refits to a BYTE-IDENTICAL score
the cycle model                exact on Single; the one change costs 9 points
the search grid                -2, and four times the cost
held-out readings, per rung    -3, same as wholesale
```

**AND THE REMAINING CEILING IS ABOUT A TENTH OF A POINT**, concentrated in
~111 two-level straddlers (sliding every boundary in-sample recovers five), 41
multi-level straddlers of the same kind, and 13 readings in one capacity-bound
group. Every knob in the fitter has now been swept. **What is wanted is a new
IDEA about the form, not another parameter** - and the honest thing to say when
asked again is that the next person to find one should test it, not that none
exists.

##### A COMPLETE CAUSAL CHAIN, AT LAST: THE HI-LIFT POLE (owner, 2026-11-13)

*"okay keep going"*, after ten levers. This one found something real - not a
lever that moves the headline, but **the first time a length failure has been
traced all the way to a root cause** rather than described as a straddler.

###### THE CHAIN, EACH STEP MEASURED

```
length  <- TIPPT, rounded to a tenth          dev/tippt-rounding.mjs
tippt   <- weight * rEff / TURNS              corr(turns err, ippt err) -0.897
turns   <- rEff / MULTIPLIER   (hi-lift only) dev/turns-hilift.mjs
                                              dev/hilift-pole.mjs
```

**IT STARTED WITH A ROUNDING.** `duplexActiveLength` takes TIPPT as its only
reading-specific input and rounds it to one decimal, because the reference
computes from the figure it shows - its own comment says using the exact value
cost ten points. So the length hangs on WHICH TENTH our tippt lands in:

```
our tippt rounds to the SAME tenth as theirs   524 readings   11.3% failing
to a DIFFERENT tenth                           175 readings   35.4% failing
of those, 2+ tenths out                         42 readings   81.0% failing
```

**51% of the failures sit on a different tenth, where only 25% of readings
do.** That is the mechanism, and it is the first one found that points at an
input rather than at a boundary.

###### AND THE 2+ TENTH GROUP IS ONE CONFIGURATION

Every one of the 42 is **hi-lift**; 39 of 42 are LOW; the relative error
correlates **-0.937 with turns**. Following that to the turns comparison:

```
13 of 699 readings have a turns error over 1%, up to 9.18%
ALL are drum D800-120.  ALL have hiLift / door height > 1.1.
0 of 418 readings below that ratio are wrong.
```

**NOT A ROUNDING THIS TIME, AND THAT WAS CHECKED.** The reference reports
turns to 0.01 and the bulk agree to 0.027 absolute; these differ by 1.7 to
**85 turns**. Real.

###### IT IS AMPLIFICATION AT A POLE, AND THE ENGINE SAYS SO ITSELF

`turnsExact` on a hi-lift drum is a DIVISION, and its own comment names the
hazard: *"a hi-lift drum has a smooth MULTIPLIER and the turns fall out of
that, which is what lets turns go to a pole where the multiplier crosses
zero."*

The reference reports its own multiplier, so the quantity BEFORE the division
can be compared. Predicted error `-(mult err)/mult` against the actual:

```
 |mult|     mult err    predicted   actual turns err
5.63e-3     -4.74e-4       8.41%          9.18%
1.07e-2     -5.81e-4       5.43%          5.74%
8.92e-3     -3.88e-4       4.34%          4.54%
   ...        ...           ...            ...
2.87e-2     -3.24e-4       1.13%          1.14%
```

**Every row matches.** The turns error is entirely the multiplier error
divided by a near-zero multiplier.

**TWO THINGS CONSPIRE.** The bad readings sit where `|multiplier|` is about
twenty times smaller than typical (5.6e-3 against a median 3.4e-1) AND where
the multiplier is about fifty times less accurate (4.3e-4 against 8.8e-6). So
it is not only a small denominator - the fit itself degrades near its own zero
crossing, which is what any fitted surface does.

**AND THE `rEff` CANCELS, so going through turns neither causes nor cures it:**

```
turns = rEff / mult   =>   tippt = weight * rEff / turns = weight * mult
```

The relative error in tippt simply IS the relative error in the multiplier.
Computing tippt directly would change nothing - **do not "fix" it that way.**

###### WHAT COULD ACTUALLY BE DONE, AND THE RISK

`hiLiftMultiplier` is a FITTED SURFACE - six basis functions in height,
quintics in `u`, `drum.multCoeffs` per drum. The only fix is a more accurate
multiplier near its zero crossing: refit D800-120's coefficients with the 706
readings carrying `referenceMultiplier`, weighted toward small `|mult|`.

**NOT ATTEMPTED, and the reason is the trade.** That surface feeds turns,
tippt, cycles and length for EVERY hi-lift door, and the readings that would
pull the fit are thirteen at the edge of one drum's range. Weighting a fit
toward its worst-conditioned corner is how the other 632 hi-lift readings get
worse. It needs its own session with the never-tuned sets watched.

###### THE ENTRY CONDITION, WHICH IS THE USEFUL PART

**`D800-120` with hi-lift more than about 1.1x the door height.** Inside that
band the figures are hypersensitive: a multiplier right to four decimal places
still gives turns out by 9%. Outside it - 418 readings - nothing is wrong at
all.

That is a product fact as much as an accuracy one, and it is the same shape as
the past-120" extrapolation: a region where the answer should be marked rather
than quietly printed.

**MEASURED ON DUPLEX, BUT `turnsExact` IS SHARED WITH SINGLE**, so the same
band is hypersensitive there. Single measures 99.9% over 1,246 clean readings
including hi-lift to 119" - but those draws were residential doors, mostly
standard lift, so the band may simply never have been sampled. **A Single draw
aimed at hiLift > 1.1x height on D800-120 would settle it**, and that is the
one pull left in this whole line of work that could matter to what he sells.

`dev/tippt-rounding.mjs`, `dev/turns-hilift.mjs` and `dev/hilift-pole.mjs` are
committed; none needs a database or a request.

##### THE POLE IS THE DRUM CATALOGUE'S OWN EDGE, AND IT SHIPPED A GUARD (2026-11-13)

*"run it"* - the one pull named above. It was run, and it changed the finding
from an accuracy curiosity into **a defect on the assembly the business
actually sells.** First time in this line of work that anything shipped.

###### THE CHEAPEST HALF COST NOTHING AND SHOULD HAVE BEEN DONE FIRST

Before any request: **only 7 of 2,061 Single readings ever taken sit past
ratio 1.1, and all 7 are junk** - 300,000-cycle doors with 2,481" springs,
drawn by `single-gap-sample.mjs` when it was chasing blind spots. So the band
was never asked a real question. `dev/hilift-band.mjs` cuts hi-lift readings
**by the RATIO** rather than by hi-lift inches, which is why no earlier tool
could see this: 105" of hi-lift on a 227" door is ratio 0.46 and safe, the
same 105" on an 84" door is ratio 1.25 and in the pole. `single-breakdown.mjs`
slices by the inches and puts them in the same bucket.

###### THE MECHANISM, READ OUT OF THE ENGINE'S OWN TABLE

`HL800_COLUMNS` carries, per hi-lift column, **the catalogue's lowest and
highest published door height** - and `hl800Base` reads `window[j][a + 3]`,
so those two fields are **documentation that nothing consults.** Printed out,
the floor is exactly:

```
hiLift     0  12  24  36  48  60  72  84  96 108 120
min height 72  72  72  72  72  72  72  84  96 108 120   = max(72", hiLift)
```

**SO "HI-LIFT ABOVE THE DOOR'S OWN HEIGHT" IS, BY CONSTRUCTION, BELOW THE
BOTTOM OF EVERY COLUMN.** The 1.1 ratio measured on duplex is that boundary.
Below it the surface is interpolated between published rows; above it the
quintic in `10/H` is extrapolating where `10/H` is largest, so the high-order
terms run away - and `turnsExact` DIVIDES by the result:

```
D800-120, 96" of hi-lift     height 96"  ratio 1.00   mult  1.96e-1  turns      26.4
                             height 84"  ratio 1.14   mult -3.38e-4  turns -15260.8
                             height 72"  ratio 1.33   mult -3.65e-1  turns     -14.1
```

**62.5% of configurations past the floor return a NEGATIVE spring length**,
and before this they were printed to the customer **with no warning at all** -
a negative length, a negative steel weight, and `cannotBeSold` reading only
duplex and wire stock, so nothing in the page knew. Nothing was BUYABLE, which
was checked over 47,328 configurations and is **luck, not design**: the wire
that falls out of a nonsense turns figure is always one the shop does not
stock.

###### THE PULL: 100 REQUESTS, AND THE REFERENCE IS IN THE SAME PLACE

A 40-case probe first (the V16 lesson), half of it a CONTROL at ratio 0.5-0.9
on the same drums and door sizes - without which a poor yield in the band
reads as "hi-lift doors are awkward" rather than as the pole. Then 60 aimed
at D800-120 between 0.80 and 1.05, because the strip just BELOW the floor is
the only part of the band a customer can reach with a sellable door.

```
D800-120   |turns error| against the reference      575-120
 ratio      n    median    WORST                     n   WORST
 0.00-0.80   6   0.228%    0.27%                      9   0.39%
 0.80-0.90  32   0.182%    0.40%                      1   0.19%
 0.90-0.95   8   0.181%    0.27%                      1   0.13%
 0.95-1.00  13   0.108%    0.21%                      -      -
 1.00-1.10  16   0.107%    0.42%                      2   0.19%
 1.10-1.25   3   6.154%   37.45%   <- the pole        2   0.16%
 1.25-  up   2   1.913%    1.91%                      5   0.52%
```

**EXACT TO 0.42% ALL THE WAY TO RATIO 1.10 OVER 75 READINGS, THEN 37%.** And
every clean reading in the probe - 20 of them - is 100% on wire, length AND
weight. The engine is right up to the catalogue's edge and nowhere past it.

**THE REFERENCE EXTRAPOLATES TO THE SAME PLACE**, which is what makes this a
refusal rather than something to fit: its own reported turns come back
NEGATIVE there (-21.4, -25.9, -7.8, -15.0), its own multiplier agrees with
ours in sign and magnitude on all five bad readings (2.52e-3 against our
1.83e-3; -2.98e-1 against our -3.10e-1), and **of 245 readings ever pulled
with the hi-lift above the door height it stood behind SIX.**

###### 1.1 WAS CONFIRMED, NOT FITTED - AND IT NEEDED A SECOND CONDITION

The ratio came from the duplex data on 2026-11-12, before any of this. Today's
Single draw is independent of it and lands in the same place:

```
every hi-lift Single reading with a turns error over 1%   ratios 1.16 .. 1.53
every reading past the floor the reference called CLEAN   ratios 1.01 .. 1.08
```

Nothing falls between. A gate at 1.0 would refuse those six good answers.

**BUT THE RATIO ALONE IS NOT ENOUGH**, and a 341,088-configuration sweep found
the hole rather than reasoning finding it: **D800-120, a 72" door with 78" of
hi-lift, ratio 1.08, multiplier -2.8e-3, turns -1757.7.** The crossing sits a
little above the door height but not by a fixed amount. So the guard is
`hiLift > 1.1 x height` **OR a non-positive multiplier**, the second being
nonsense by construction - the spring would have to unwind to lift the door -
and provably safe: six hi-lift Single readings have one, the reference agrees
on all six, and it called **none** of them clean.

**After both conditions: 30,400 negative lengths, 0 still unwarned, and 0
false fires across 310,688 sane configurations.**

###### WHAT SHIPPED

A red `hilift-past-pole` in the existing hi-lift block, beside
`hilift-over-max`, which already red-flags the other end for the identical
reason ("past that the fitted curves leave their measured band entirely").
`HILIFT_POLE_RATIO` carries the argument.

Golden **725 byte-identical**, **20/20 invariants**, `spring_engineering`
**0 failed 0 errors of 348**, duplex envelope unmoved (98.20 / 94.08 / 67.93),
Single unmoved at 99.9%, `spring_calculator` regenerated and `--check` clean.

**NOT DONE, AND IT IS HIS CALL**: `cannotBeSold` still knows nothing about
this. Nothing in the band is buyable today, but only because the wire happens
to be unstocked. Making that explicit is one clause.

###### TWO THINGS THAT COST A RUN EACH

**`c.messages` DOES NOT EXIST - THE GETTER IS `c.warnings`**, and it returns
an empty list unless `resultsVisible`. A diagnostic written as
`c.messages || c.warnings || []` read the second and I recorded it as the
first, so the next tool asked for `c.messages` alone and reported the guard
was not firing when it was. **Seventh of the invented-field-name family**, and
the first one where an earlier tool's `||` fallback hid which name was real.

**`test_every_string_the_calculator_can_show_is_in_the_file` JOINS THE JS
LITERALS WITHOUT UNESCAPING THEM** and compares against a `.po` file it DOES
unescape, so a `\"` inside a message can never match however the `.po` is
written. The inch marks ride in the ARGUMENTS instead - the msgid carries no
quote and the customer still reads `115"` and `96"`. Spanish is a tripwire
here: every new `_t()` fails that test until `i18n/es.po` carries it.

`dev/hilift-band.mjs` and `dev/single-pole-sample.mjs` are committed, with
`dev/eval-pole-probe-seed20261113.json` and
`dev/eval-pole-floor-seed2026111302.json` (line id stripped).
`DRUM=` and `RATIO=lo:hi` aim the sampler.

##### THE WHOLE INPUT SURFACE, AND THE AUDIT THE POLE SUGGESTED (2026-11-13)

*"is there anything else accuracy related left"* - asked straight after the
pole shipped. The pole was found by noticing a table that declares a range the
code never consults, so the obvious next move was to ask **where else that is
true.** The sweep cost no requests and closed four questions.

###### THE OTHER EDGE OF THE SAME TABLE IS BENIGN, AND STRUCTURALLY SO

`HL800_COLUMNS` has a published CEILING as well as a floor, and the engine
clamps only at the drum's 384" maxHeight - so at low hi-lift there is up to
**10 feet of door above the last published row**:

```
hiLift      0   12   24   36   48   60   72   84   96  108  120
published  22   23   24   25   26   27   28   29   30   31   32  ft
engine     32   32   32   32   32   32   32   32   32   32   32  ft
```

**It does not blow up, and the reason is the basis.** The columns are
polynomials in `10/H`, so extrapolating to a TALLER door sends `10/H` toward
zero and the high-order terms vanish; extrapolating toward the floor sends it
up and they run away. Measured on D800-120 at 12" of hi-lift, the multiplier
declines smoothly 0.404 -> 0.273 from 21 to 32 ft with turns and length
climbing smoothly with it. **The floor is dangerous and the ceiling is safe,
by construction rather than by luck.**

**IT IS STILL UNMEASURED AGAINST THE REFERENCE - zero readings above the
published ceiling, ever.** The maths says benign and this project has a long
record of the maths being right and worth checking anyway. About 20 requests
would close it.

###### THE GUARD'S COVERAGE, CHECKED RATHER THAN ASSUMED

- **525-54HL**: exactly two geometries reach |multiplier| under 0.03, and both
  are a **48" door** - four feet, not a garage door. Both fire the guard
  anyway (ratios 1.10 and 1.13). No silent case.
- **DUPLEX IS COVERED TOO.** The hi-lift block is keyed on the lift type and
  the drum, never on the assembly, so an 84" duplex door with 96" of hi-lift
  raises `hilift-past-pole` as well - which is where the original 13 bad
  duplex readings lived.

###### THE REFERENCE'S COMPLETE REQUEST, FROM ITS OWN CODE

Worth writing down so nobody derives it again. Its `engineerTorsionSpring()`
sends exactly:

```
garageDoorLineId  assembly  duplexInnerSpringInnerDiameter
duplexOuterSpringInnerDiameter  lift  radius  numberOfSprings  innerDiameter
drumName  cycles  doorWidthInches  doorHeightInches  doorWeightPounds
pitch  coneType  handSelection  hiLift
```

`dev/pull.mjs` sends all of them except the last four of that list bar
hiLift. **`coneType` and `handSelection` are hard-coded `null` in the
reference's own UI**, so neither can move an answer. **That leaves `pitch` as
the ONLY input in existence that we do not send** - and the UI sends it as
`null` whenever track radius is chosen, which is what omitting it amounts to.
**So every reading in the corpus is an uncontaminated radius reading**, and no
past measurement needs revisiting.

###### PITCH IS NOT A BUG, BUT IT WOULD COME BACK DEAD

An audit for "fields defined in a data table and read nowhere" turned up
`state.pitch` and `state.pitchAmount`, set by the UI and consulted by no
calculation, reaching no order, no work order sheet and no shop floor card.
That is **not** a defect: `d137f57` put Vertical lift, Pitch and Triplex away
on the owner's instruction, *"not needed at the moment, wanted back later"*,
keeping the state and the toggle so they return intact.

**WHAT IS WORTH KNOWING IS WHAT COMES BACK.** In the reference, pitch is an
ALTERNATIVE TO RADIUS - the control is a two-tab chooser, and picking Pitch
emits `radius-changed(null)` while picking Track emits `pitch-changed(null)`.
Radius is already documented here as changing TURNS and nothing else. There is
no pitch arithmetic anywhere in this engine, so **un-commenting those two
buttons would restore a control that changes nothing** - precisely the bug
already recorded against the Radius control ("written to state and read by
nothing").

Bringing pitch back is therefore a calibration job, not a template edit: a
draw across the pitch options against a radius baseline would say whether
pitch maps onto an effective radius (cheap) or is its own surface (a
campaign). **Nobody should re-enable it without that.**

###### SO WHERE ACCURACY STANDS

Twelve levers measured and spent, twelve correction forms for the past-120
band of which one won, and today a thirteenth line of work that produced a
REFUSAL rather than a number. What is left is not an idea anybody is holding
back: ~111 two-level straddlers, 41 multi-level ones and 13 readings in one
capacity-bound group, all three of them the same mechanism - a threshold
decided on a quantity known to about a per cent.

The two genuinely unmeasured things are both small and both the owner's call:
**the ceiling band** (~20 requests, expected to confirm what the basis
argument already says) and **pitch** (a feature, not a fix).

##### THE DOMINANT CONFIGURATION, AND WHETHER THE TARGET ITSELF HAS MOVED (2026-11-13)

*"so now you are out of ideas"* - asked a third time. Two things had genuinely
never been measured, and both are now closed. Neither changed any code.

###### STANDARD LIFT HAD BEEN SCORED ON 54 READINGS. IT IS 4,307.

`dev/turns-hilift.mjs` carried standard lift as a CONTROL, on the 54 rows the
corpus happens to hold `referenceTurns` for. **Standard lift is very nearly
everything the business sells**, and `turnsOnSprings` and
`totalInchPoundPerTurn` ride on every raw pull and eval file - so eighty times
the evidence was already paid for and sitting on disk. `dev/turns-standard.mjs`
reads it.

```
                       n        median       p90      worst
TURNS   all          4307      +0.138%    +0.501%    0.878%
        radius 10    1218      -0.038%
        radius 12    1334      +0.103%
        radius 15    1755      +0.294%     <- the bias TRACKS THE RADIUS

TIPPT   all          4307      +0.0014%   +0.039%    0.187%
        radius 10/12/15        +0.0015 / +0.0002 / +0.0021%   <- FLAT
```

**IT IS NOT ROUNDING**, which is the first thing to rule out: the reference
reports turns to 0.01 and only **14.7%** of ours land within a whole step of
its figure, the worst out by 0.0512 of a turn.

**BUT IT NEVER REACHES TIPPT, AND TIPPT IS WHAT THE LENGTH IS BUILT FROM.**
Turns carries a radius-dependent bias; tippt is flat in radius and exact to
0.0014%. So `rEff` and `turns` are fitted JOINTLY with only their ratio pinned
by the data, and the error cancels in `weight * rEff / turns`. **Same shape as
the `b` slope absorbing a stiffness scale error** - a parameter pair where one
combination is determined and the other is free.

So the only thing carrying it is **the turns figure on screen**, out by under
0.05 of a turn on a typical 8.6 - well inside the quarter turn an installer
adjusts by. Correcting it means moving `rEff`, which feeds the tippt
everything depends on. **Not worth it, and now measured rather than assumed.**

###### THE REFERENCE HAS NOT MOVED IN FIVE WEEKS

Every accuracy figure in this file is scored against data pulled between
2026-10-06 and now, and **nobody had ever checked that the reference still
gives those answers.** If SSC had updated their calculator mid-campaign, old
and new readings would conflict, the fitter would split the difference, and
the never-tuned yardsticks would be measuring agreement with a dead version.

25 readings from `eval-validation-seed61006.json` - the oldest committed
yardstick, **2026-10-06** - re-asked and compared on wire, both lengths and
cycles:

```
re-asked 25    IDENTICAL 25    DIFFERENT 0
```

**The target is stable and the corpus is not stale.** That is a risk nobody
had tested and it quietly underwrites every figure quoted here. Worth
repeating if a campaign ever spans months rather than weeks; `dev/pull.mjs`
on a sweep rebuilt from any old eval file is the whole method.

##### PARTIAL POOLING BEAT THE PER-GROUP FIT, AND IT SHIPPED (2026-11-13, confirmed and shipped 2026-11-16)

*"keep running stuff until you are completely out of ideas ... as long as they
dont permanently damage the results"*. Four long shots were run. Three closed
large areas at a stroke; the fourth is **the first genuine accuracy gain in
weeks, and the only duplex LENGTH change ever shipped from this line of work.**

**IT IS SHIPPED. `SHRINK` DEFAULTS TO 60 AND THE TABLE CAME FROM
`sh dev/apply.sh`**, so the documented routine reproduces exactly what is
installed. Golden **725 byte-identical** - which is the proof that the SINGLE
path is untouched, since this only moves the duplex rung table - **20/20
invariants**, Single unmoved at **99.9%**, `spring_engineering` **0 failed 0
errors of 348**, `spring_calculator` regenerated and `--check` clean.

**AND DUPLEX IS CALCULATED BUT NOT SOLD**, which is what made this safe enough
to ship on a measured out-of-sample gain rather than referring it upward: the
change cannot reach a cart, and `SHRINK=0 sh dev/apply.sh` is the way back.

###### THE TIPPT ORACLE CLOSES EVERYTHING UPSTREAM OF TIPPT, AT ONCE

`duplexActiveLength` takes TIPPT as its ONLY reading-specific input. So hand
it the reference's own reported TIPPT - a perfect oracle - and whatever that
recovers is the CEILING on refitting the multiplier surface, the weight model,
rEff, the turns, or the rounding mode. One measurement, every idea upstream.

```
                            699 readings, wire already right
as shipped                  578   82.69%
with the REFERENCE's tippt  568   81.26%      fixed 5, BROKEN 15
```

**A PERFECT TIPPT IS WORSE.** The rung table was fitted against OUR tippt
including its bias, so handing it the truth moves readings off the thresholds
it learned - the same mechanism as `b` absorbing a stiffness scale error. Even
in the clean band it is -2.

**SO THE DEFERRED D800-120 `multCoeffs` REFIT IS NOW CLOSED TOO**, along with
every other upstream idea. `dev/tippt-oracle.mjs`, no requests.

Also closed, both free: **floating point at the floor boundary** - zero of
12,839 readings have an active length within 1e-6 of a whole inch, so no
epsilon-snap is needed; and **the slope scan range**, where fitted slopes have
a median of 0.0055 and a p90 of 0.0195 against a +-0.25 scan, twelve times
wider than it needs to be. **Max-margin threshold placement was already
implemented** - `fitLine` maximises the gap and tie-breaks on flatness, with a
cap, and `if (best && bad > best.bad) continue;` stops a worse fit winning on
margin. Do not re-propose any of these four.

###### THE ONE THAT WORKED: POOLING THE THRESHOLD ACROSS SPRING COUNTS

Every (rung, spring count) group fits its own line alone, and
`group-density.mjs` shows thin groups failing eight times as often - classic
small-sample variance. The structure is visible: `0.2625/0.2253` fits
a = 0.78222 at three springs and a = 0.78311 at four, independently, same
slope, same two levels.

`SHRINK=k` pulls each line toward its rung's n-weighted mean by
`lambda = k / (k + n)`, only across groups sharing a `(lo, hi)` level pair -
averaging a threshold that separates 0.25 from 1.25 with one that separates 0
from 1 would be averaging two different questions.

**FIVE-FOLD HOLDOUT OVER THE WHOLE CORPUS, 12,938 READINGS SCORED OUT OF
SAMPLE, PAIRED:**

```
k        correct    net    fixed/broken   McNemar p
0         12018       -         -             -
10        12033     +15        32/17        0.0444
25        12041     +23        48/25        0.0095
60        12054     +36        65/29        0.0003   <- best
150       12038     +20
400       12040     +22
```

**EVERY AMOUNT OF POOLING BEATS NONE**, with an interior peak - exactly the
shape partial pooling should have. The gain concentrates in groups of 25-49
readings (net +15), which fits the mechanism: a group needs enough data for a
LINE to be fitted at all, but not so much that its own estimate is stable.

**THE COMPARISON IS PAIRED, AND THAT IS WHY IT COULD BE SEEN.** Fold totals
have a standard deviation of 10.5 readings, so comparing them cannot resolve
anything under about +-21 - the lesson from the LINE_SLACK screen. Pairing the
same reading across two configurations removes all of that;
`dev/shrink-report.mjs` runs an exact McNemar on the discordant pairs, and
`PER_READING=1` on `holdout-score.mjs` emits the rows.

###### WHAT ARGUES AGAINST IT, STATED PLAINLY

- **THE IN-SAMPLE HEADLINE FALLS**: inside 96" goes 98.20% -> 98.10% and the
  past-120 band 67.93% -> 67.76%. That is the textbook regularisation
  signature - worse on the training data, better on a new door - and
  `envelope.mjs` scores the corpus the table was fitted on. It is still the
  number quoted elsewhere in this file, so **shipping this changes a figure
  the owner has been told.**
- **THE NEVER-TUNED SETS CANNOT CONFIRM IT.** Clean arms went 98.9 -> 98.3,
  96.6 -> 96.6, 97.3 -> 97.3 (net -1 reading); flagged arms 87.7 -> 88.2,
  89.2 -> 89.2, 88.0 -> 88.5 (net +2). With 535 clean readings a +0.28 point
  effect is about 1.5 readings - those sets have **no power** here. They do
  not contradict it either.
- **THE HOLDOUT FLATTERS REGULARISATION.** Each fold fits on four fifths of
  the corpus, so groups are thinner there than in production, where
  shrinkage helps less. `lambda = k/(k+n)` self-adjusts, so the SIGN carries
  over; the MAGNITUDE at full data will be smaller than +36.
- **k = 60 WAS CHOSEN BY LOOKING AT THE HOLDOUT.** "Pooling helps" is not a
  selection artefact - every k tested wins - but "60 is best" is.

###### THE CONFIRMATION RAN, AND IT REPRODUCED (2026-11-16)

A second five-fold run would have re-used the same partition, so the
confirmation used **four folds**, which assigns every reading to a different
fold AND fits on three quarters of the corpus rather than four fifths:

```
                baseline   SHRINK=60    net   fixed/broken   McNemar p
MOD=5 (first)     12018      12054      +36      65/29        0.0003
MOD=4 (confirm)   11966      11994      +28      57/29        0.0034
```

**TWO INDEPENDENT PARTITIONS, SAME DIRECTION, SAME ORDER OF MAGNITUDE, BOTH
SIGNIFICANT.** The baseline itself moves (12018 to 11966) because a four-fold
run trains on less, which is exactly why the comparison has to be PAIRED
WITHIN a partition and never across one.

###### THE DEFAULT HAD TO MOVE, AND THAT IS THE PART THAT WOULD HAVE BITTEN

`SHRINK` was written defaulting to 0 so the experiment could not disturb
anything. **Shipping it that way would have silently reverted itself**:
`dev/apply.sh` is the documented routine after every pull and it passes no
environment at all, so the next person to run it would have re-installed the
unpooled table with no code change and no warning.

So the default IS the shipped value, 60, and the installed table was produced
by plain `sh dev/apply.sh` rather than by an env-var run - the routine and the
product agree by construction. `SHRINK=0 sh dev/apply.sh` is the revert.

**A KNOB WHOSE DEFAULT IS NOT THE SHIPPED VALUE IS A TIME BOMB IN A FILE
WHOSE WHOLE POINT IS THAT THE TABLE IS RE-DERIVED, NOT EDITED.**

###### THE TRADE THE AVERAGED TARGET CARRIED (since removed - see below)

```
                        BEFORE    AFTER
in sample (envelope.mjs)
  inside 96"            98.20%   98.10%     <- 12 readings WORSE
  96-120"               94.08%   94.08%
  over 120"             67.93%   67.76%
out of sample (holdout, 12,938 readings, paired)
  MOD=5                 12018    12054      <- 36 readings BETTER
  MOD=4                 11966    11994      <- 28 readings BETTER
```

**THAT IS THE REGULARISATION SIGNATURE AND IT IS THE RIGHT WAY ROUND.**
`envelope.mjs` scores the corpus the table was FITTED ON; `honest.sh` says of
that section in its own words that it "says nothing about a new door; it is
here to catch a regression". The holdout is the figure that answers "will the
next door be right", and it improved twice over.

**SO IF SOMEBODY ASKS WHAT ACCURACY IS AND READS 98.10%, THAT IS NOT A
REGRESSION** - it is the same table being honest about its own training data
while predicting unseen doors better. The never-tuned eval sets moved by net
-1 clean and +2 flagged, which on 535 clean readings has no power to resolve a
0.2 point effect either way.

The six holdout runs are committed under `dev/shrink-evidence/`, and the
confirmation's two are reproducible with the command in that README.

###### AND THEN THE TARGET WAS DONE PROPERLY, WHICH REMOVED THE TRADE ENTIRELY

The version above shrinks each line toward **the n-weighted AVERAGE of the
separate fits**, which throws the readings away and keeps only their
summaries. `POOL_JOINT` shrinks toward a line **REFITTED on the union** of the
family's readings instead - which is what "the rung's threshold" actually
means, and uses every reading rather than two numbers.

The guard matters: `fitLine` on the pooled readings is free to come back with
`cuts`, a `mid`, or a different `(lo, hi)`, and a threshold separating a
different pair of levels answers a different question. It is refused there and
the average stands. 103 of 142 line groups move; 39 keep the average.

```
                          MOD=5                    MOD=4
                     net  fixed/broken    p     net  fixed/broken    p
vs the average       +17     37/20     0.0331   +35     52/17     <0.0001
vs NO pooling        +53     73/20    <0.0001   +63     77/14     <0.0001
```

**AND IT IS BETTER IN SAMPLE AS WELL, WHICH THE AVERAGED VERSION WAS NOT:**

```
in sample (envelope.mjs)   no pooling   averaged   JOINT (shipped)
  inside 96"                 98.20%      98.10%       98.24%
  96-120"                    94.08%      94.08%       94.49%
  over 120"                  67.93%      67.76%       67.76%
  ALL DUPLEX                 96.66%      96.52%       96.67%
```

**SO THE TRADE IN THE PREVIOUS SECTION IS GONE.** The awkward part of
shipping the averaged target was that the in-sample headline fell 0.10 while
the holdout rose; the joint target raises BOTH, and the honest figure to quote
inside 96" is **98.24%**, up from 98.20%. Nothing about the earlier reasoning
was wrong - it is just that averaging fitted summaries was a crude stand-in
for refitting, and the crude version was the one that had to borrow from the
training fit to pay for the generalisation.

**THE SAME DEFAULT TRAP, HANDLED THE SAME WAY**: `POOL_JOINT` defaults ON,
because `dev/apply.sh` passes no environment. `POOL_JOINT=0` is the averaged
target and `SHRINK=0` is no pooling at all; both are one word at the front of
`sh dev/apply.sh`.

Golden **725 byte-identical**, **20/20 invariants**, Single unmoved at
**99.9%**, **0 failed 0 errors of 348**, `spring_calculator` regenerated and
`--check` clean.

###### KILLING A SWEEP LEAVES THE ENGINE HOLDING A FOLD'S TABLE

`shrink-sweep.sh` installs a throwaway table on every fold and restores the
real one from a trap - but **a trap does not run when the shell is killed.**
It was killed to pause, and the engine was left holding a four-fifths table
(50 rung lines different, 70 `lo:` entries against 71). `git checkout` on the
one file put it back, confirmed by golden 725 byte-identical and 20/20.

**ALWAYS `git status` THE ENGINE AFTER STOPPING A SWEEP**, and never commit
while one is running.

##### THE GATES, RE-ASKED WITH AN INSTRUMENT THAT COULD SEE (2026-11-16)

Three ideas were chased after the pooling shipped. Two closed in a single
measurement each; the third found that **a knob rejected on 2026-11-12 was
positive all along, and the rejection was the right decision on the evidence
available.**

```
in sample, inside 96"       failures      ALL DUPLEX
  this morning   98.20%        140          96.66%
  + pooling      98.24%        123          96.67%
  + LINE_SLACK   98.52%         90          96.92%

out of sample (paired, 12,938 readings)   MOD=5    MOD=4
  no pooling                              12018    11966
  + pooling (averaged)                    12054    11994
  + joint target                          12071    12029
  + LINE_SLACK=0.10                       12098    12085
                                          -----    -----
  total for the day                        +80     +119
```

Golden **725 byte-identical**, **20/20 invariants**, Single unmoved at
**99.9%**, **0 failed 0 errors of 348**, `spring_calculator` regenerated.

###### THE TWO THAT CLOSED, BOTH FREE

**POOLING CANNOT REACH THE MULTI-LEVEL GROUPS, FOR WANT OF A SIBLING.** Of
the nine three-level groups, **zero** share a rung with another group of the
same level triple - each is the only one of its shape where it lives. There is
nothing to pool with and no code was written.

**AND POOLING MUST NOT GO ACROSS RUNGS**, which also says the within-rung-only
guard was right rather than lucky:

```
levels          sd of `a` WITHIN a rung    sd ACROSS rungs
0.25 -> 1.25           0.0387                  1.5574    (40x)
0 -> 1                 0.0255                  0.4618    (18x)
```

Groups inside a rung agree on their threshold to about 0.03; different rungs
differ by 0.5 to 1.6. Pooling across them would average quantities that are
not the same quantity.

###### AND A THIRD IDEA DIED WELL: THERE IS NO LINE TO BORROW

Scored out of sample BY THE FORM the fitter chose, the groups that could not
fit a line are the worst population left:

```
form     readings    rate
line2      10194    94.69%
line3       1124    91.10%
split       1149    87.03%   <- 7.7 points down
bands         61    42.62%   <- a band table memorises, so it cannot generalise
```

All ten split groups are at TWO springs. So they could borrow a line from
their rung's 1, 3 and 4 spring siblings, which did fit lines - and the
`BORROW_REPORT` in `derive.mjs` measures exactly that, honestly on both sides.

**THE ANSWER IS NO, AND THE REASON IS THE FINDING.** `fitLine` refuses the
siblings' union every time, because **the level set is a function of the
spring count**:

```
0.295/0.2437   1spr  {0, 1}
               2spr  {0, 0.25, 1, 1.25}    <- both sets at once
               3spr  {0.25, 1.25}
               4spr  {0.25, 1.25}
```

That is `duplexSnapToGrid` lifting whole inches to the quarter above at 3+
springs and not at 2 - already in this file as real at 3+ and false at 2. The
siblings do not merely hold a different threshold, **they disagree about which
levels exist**, their union has four, and no two-level line spans it. A group
cannot borrow a line from siblings answering a different question.

That also explains the 2-spring splits structurally: two springs is the count
that carries BOTH level sets, so the quarter-vs-whole choice is a second
decision stacked on the 0-vs-1 one, and a single line in frac cannot hold it.

###### THE KNOB THAT WAS POSITIVE ALL ALONG

The 2026-11-12 entry rejected `LINE_SLACK=0.10` with a 95% interval of -12.5
to +21.0, and recorded the real lesson itself: *"the screen was not a weak
test of those knobs; it was incapable of testing them at all."* **It was more
right than it knew** - the instrument was the problem, and the knob was good.

Scored PAIRED, which removes all of the between-fold variance:

```
                       MOD=5                        MOD=4
LINE_SLACK=0.10    +27  72/45  p=0.0159      +56  98/42  p<0.0001
LEVEL_SUPPORT=0.20 -170 74/244 p<0.0001      (not re-run - decisive)
```

So `LINE_SLACK` ships at **0.10** and `LEVEL_SUPPORT` is now closed HARD at
0.06 rather than merely unresolved. The 0.20 test was aimed at a real
mechanism - `0.295/0.2437 2spr` is dominated by two levels with a third at
14.8%, which `LEVEL_SUPPORT=0.06` admits and which forces three levels and
then a split - and raising the gate to exclude it costs 170 readings. **The
third level is real and needed.**

**IT COSTS SEVENTEEN MINUTES PER RE-DERIVE.** A stricter slack pushes more
groups into `fitSplit`, which cross-validates every candidate split point, so
`sh dev/apply.sh` went from about two minutes to about seventeen. Measured -
the first figure written into `derive.mjs` was a guessed five.

###### THE RULE THIS ESTABLISHES FOR EVERY FUTURE KNOB

**NEVER COMPARE AGGREGATE FOLD TOTALS AGAIN.** Three gates were called settled
on a test with a noise floor of +/-21 readings; one of them was worth +27 to
+56. Pair the same reading across both settings and run McNemar on the
discordant pairs - `dev/shrink-report.mjs` does it, `PER_READING=1` on
`holdout-score.mjs` emits the rows, and the whole comparison costs no more
than the runs it compares.

**AND CONFIRM ON A SECOND PARTITION BEFORE SHIPPING.** Every one of today's
three shipped changes was run on MOD=5 and again on MOD=4; the weakest first
reading (p=0.0159) came back p<0.0001 on the second, and the baseline itself
moves between partitions (12018 against 11966), so the comparison is only ever
valid WITHIN one.

##### THE BONUS IS TWO DECISIONS, AND ONE OF THEM IS UNEXPLAINED (2026-11-16)

The structural find above - that the level set is a function of the spring
count - said the two-spring bonus factors exactly:

```
bonus  =  step        +  quarter
          (0 or 1)       (0 or 0.25)
```

with the quarter frozen at 0 for one spring and at 0.25 for three and four, so
**two springs is the only count where it is live**, and that is exactly where
all ten split groups and the worst accuracy sit. `dev/factor-bonus.mjs` fits
each decision as its own two-level problem - every reading in the group rather
than a quarter of them, which is the argument that made pooling work.

**THE TWO DECISIONS ARE NOT ALIKE AT ALL**, five-fold cross-validated:

```
                         pooled      range over the rungs
step    (0 or 1)                     91.7% - 99.1%     always predictable
quarter (0 or 0.25)                  56.7% - 99.1%     bimodal
BOTH together             87.0%
```

**87.0% AGAINST THE 87.03% THE SPLIT FORM ALREADY SCORES.** Factoring buys
nothing pooled - which is a compliment to `fitSplit`, because it says the
existing form is already extracting essentially everything the two decisions
contain. No code was changed.

###### AND HALF THE RUNGS HAVE A QUARTER NOTHING EXPLAINS

The quarter splits cleanly into predictable rungs (96-99%: `0.3437/0.273`,
`0.295/0.2343`, `0.3625/0.283`, `0.3065/0.2437`, ...) and rungs at near
chance (56-79%: `0.3938/0.3195`, `0.375/0.3065`, `0.4615/0.375`, ...). On the
second group **whether the reference lifts to the quarter is not a function of
the active length.**

`dev/quarter-variable.mjs` asks what else it could be, on those nine rungs
only - which is the "ask the question where it lives" lesson applied, since
the 2026-11-13 missing-variable test pooled everything and was drowned:

```
always answering the commoner way        58.3%   <- the baseline to beat
frac (a CONTROL, already in the model)   66.7%
turns                                    61.7%
active length / floor / reference length  59.9%
tippt  59.2%   door height 58.6%   cycles 57.0%
weight / lb per spring / radius          56.7%
```

**NOTHING PREDICTS IT.** Thirteen candidates including door height, weight,
lb per spring, cycle target, radius, turns and the required IPPT, and the only
one above baseline is the control. And the quarter is genuinely BALANCED on
several of those rungs - 54%, 48%, 46% - so there is a real decision being
made and no input available to us makes it.

**WHICH POINTS BACK AT THE SAME LIMIT AS EVERYTHING ELSE.** `frac` carries
real but weak signal (66.7% against 58.3%), and the straddler work of
2026-11-13 measured our active length's precision at about **0.0133 in frac**.
A quarter decision taken on a frac threshold we can only locate to a
hundredth is exactly the pattern already recorded three times over - the 54
duplex wire misses, the Single tie at margin 1.000, and the 63 length
straddlers.

So this is a fourth instance of one mechanism rather than a new problem, and
the two tools are committed so nobody re-derives it. **Do not re-run the
factorisation without a more precise active length**; with one, the step is
already solved and the quarter becomes a plain two-level fit.

##### WHERE LINE_SLACK=0.10's GAIN ACTUALLY CAME FROM, AND A PREDICTION THAT WAS WRONG (2026-11-16)

The commit shipping `LINE_SLACK=0.10` explained it as "a stricter slack pushes
more groups off the line fitter and into `fitSplit`". **The slowness is real
and that explanation of the ACCURACY is wrong**, which a two-minute check
after the fact settled:

```
                 slack 0.18                 slack 0.10
  line2 133   line3 9   split 10   bands 9  ->  line2 133  line3 8  split 10  bands 10

  line groups whose fitted a,b MOVED:  0 of 141
  groups that changed FORM:            2
```

**Not one line parameter moved, and only two groups changed form at all:**

```
0.2625/0.2253 2spr   467 readings   line3 (bad=11)  ->  split
0.295/0.2437  2spr   172 readings   split           ->  bands
```

So the whole in-sample gain is the biggest group in the corpus - the one this
file has long recorded as carrying half the remaining error - moving from a
three-level line to the richer split form, PARTLY OFFSET by a 172-reading
group falling from a split to a band table. (The holdout gain is larger than
two groups would suggest because a FOLD fits on four fifths, so more groups
sit near the slack boundary there than on the full corpus. The comparison was
still paired within a partition, so it stands.)

###### AND THE OBVIOUS FOLLOW-UP WAS A CONFOUND, NOT A FINDING

That second move looked like a free fix. Scored by form, band tables are
catastrophic out of sample:

```
bands     61 readings   42.62%
none     409 readings   89.98%
```

so refusing to memorise - `MAX_BANDS=4`, which rejects exactly the two large
tables (36 bands over 172 readings, 17 over 20) and sends them to plain
rounding - looked like roughly +90 readings for nothing.

**IT LOSES 32, p = 0.0001** (15 fixed, 47 broken). `MAX_BANDS` stays at 64.

**THE PREDICTION WAS WRONG BECAUSE THOSE TWO PERCENTAGES ARE DIFFERENT
POPULATIONS, NOT DIFFERENT FORMS.** A group gets a band table precisely
BECAUSE it is hard - nothing else would fit it - while a group gets no entry
because plain rounding already works on it. Comparing 42.62% against 89.98%
compares hard groups with easy ones and says nothing whatever about whether
banding beats not banding. On the groups that actually get them, a band table
is better than nothing by 32 readings.

**EIGHTH OF THE FAMILY**, and the same shape as the rest: a correct
measurement of the wrong thing. The tell available in advance was that one
number came from 61 readings and the other from 409 - two populations that
have no reason to be comparable. **A rate computed over whoever happened to
land in a bucket is not an estimate of what putting somebody there does.**

##### SIDE_SLACK: THE REGRESSION WAS REAL AND COSTS NOTHING (2026-11-16)

The entry above found that shipping `LINE_SLACK=0.10` moved
`0.295/0.2437 2spr` - 172 readings - from a split to a **36-band table**, and
named it a regression. The cause is that `sideLine` inside `fitSplit` fits
each regime with the SAME `lineSlack`, so tightening the top-level budget
tightened the sides too: on a side of about 86 readings it went from 15
permitted misses to 8, neither side could be placed, `fitSplit` returned null
and the group memorised.

`SIDE_SLACK` decouples them, and the two really are different questions - the
top-level slack decides whether ONE line may stand for a whole group, a side's
decides whether a REGIME can be described once a split has been granted.
(CLAUDE.md's "ONE SLACK FOR BOTH FITTERS" was about two LINE fitters
disagreeing, not about split sides.)

**IT DOES EXACTLY WHAT IT WAS MEANT TO AND GAINS NOTHING:**

```
LINE_SLACK=0.10 alone   line2 133  line3 8  split 10  bands 10
  + SIDE_SLACK=0.18     line2 133  line3 8  split 11  bands  9

the only change:  0.295/0.2437 2spr  172 readings  bands -> split

paired holdout, 4 of 5 folds, 10,348 readings scored by both:
  -5 readings   25 fixed / 30 broken   McNemar p = 0.5901
```

**A WASH.** So the "regression" was real in form and worth nothing in
accuracy - which is the `MAX_BANDS` lesson arriving from the other direction:
a band table on a genuinely hard group is not the disaster its
population-level rate suggests. Two independent experiments now say the same
thing about banding, having been designed on the assumption that it was
terrible.

**KEPT, OFF BY DEFAULT**, because the knob is one line, the reasoning behind
it is sound, and the next person to notice that group memorising will want the
measurement rather than the idea. `SIDE_SLACK=0.18` reproduces it.

**THE FOURTH FOLD WAS ENOUGH.** The run was stopped at 4 of 5 to pause, and
that does not invalidate anything: `dev/shrink-report.mjs` intersects on
shared reading ids, so a partial run is a smaller paired sample rather than a
biased one. At -5 with 55 discordant pairs the fifth fold could not have made
it a win, which is worth knowing the next time a sweep has to be cut short.

##### PAST 120": THE THIN RUNGS WERE GETTING NOTHING, AND NOW THEY POOL (owner, 2026-11-17)

*"the over 120\" drums are still a problem can you do anything to fix them or
have you exhausted every method"* - and no, one thing was left, in the place
the ledger had not looked: **the over-120 table's own GUARD.**

```
band                          n     exact BEFORE   exact AFTER
inside 96"  (recommended)   11839      98.52%        98.52%   <- UNCHANGED
96-120"     (supported)       490      94.49%        94.49%   <- UNCHANGED
over 120"   (DISCLAIMED)      608      67.76%        68.42%
ALL DUPLEX                  12937      96.92%        96.95%
```

Golden **725 byte-identical**, **invariants 20/20**, `spring_engineering`
**0 failed 0 errors of 348**, `spring_calculator` regenerated and `--check`
clean.

###### FIRST, THE ANSWER TO WHAT HE ACTUALLY ASKED

**IT IS SPRING LENGTH PAST 120", NOT THE DRUM, AND NOT A TALL DOOR.** Cut by
what a customer orders, the band he is worried about is mostly ordinary doors
that are HEAVY - 348 of 608 are doors under 144" tall. By door height:

```
DOORS HE CAN BUILD (<=220" tall)   12683   97.03% exact   99.24% wire
180-220" tall (at his limit)         813   95.20%         99.38%
```

So the honest figure for his own catalogue is **97.03%**, and the WIRE - the
figure that decides whether a door is sprung safely - is **99.2% in every
band, including past 120"**. Only LENGTH degrades, and only where Service
Spring disclaims its own answer.

###### THE GUARD WAS A CHOICE BETWEEN TWO BAD OPTIONS, AND THE SCRIPT SAID SO

`fitOffsets` skips any rung with fewer than `min` readings, and a skipped rung
gets **no correction at all**. Its own split-half shows both ends losing:

```
min  2   thin rungs get their OWN fit    61.2%   small-sample noise
min  8   thin rungs get NOTHING          62.5%   pure bias - ~12 rungs
none     nobody gets anything            47.1%     left at the baseline
```

**That is the gap partial pooling fills** - the mechanism that gave the
biggest in-envelope gain of the week, never once tried on this table. And the
prior is strong here in a way it is not in-envelope: the band's error is
one-sided (143 long against 4 short before any correction, median +1.00) and
the fitted offsets are nearly all exactly one inch, where in-envelope
thresholds differ ACROSS rungs by 0.46 to 1.56 and must not be pooled at all.

`POOL_FALLBACK` gives a too-thin rung the GLOBAL entry instead of nothing -
complete pooling for the thin, none for the thick, **one** extra global
parameter rather than one per rung.

###### PINNING THE GUARD IS WHAT MADE THE COMPARISON HONEST

```
                  unpinned (min scanned)   PINNED at min 8
5 shuffles              +24                     +32
```

**THE SCAN SELECTS ON THE TEST HALF** - it reports the best of six minimums,
which flatters whichever arm has more freedom to move, and the pooled arm
moved `min` far more (6/8/4/10/10 against 8/8/6/4/2). Unpinned it was
**costing the pooled arm its own effect**. `MIN=` exists for this now, and
the rule is general: *scanning is right when the only question is which guard
to ship; it is wrong as a yardstick.*

Twenty shuffles, guard pinned for both arms:

```
net +69 readings   mean delta 3.45   sd 4.87   se 1.09
t = 3.17 on 19 df   15 wins   5 losses
```

**THE TWENTY SHUFFLES ARE NOT TWENTY SAMPLES**, and that is stated rather than
glossed: they re-partition the SAME 603 readings. This establishes the gain on
this data under repeated split-half - the standard the two-level form itself
was accepted on, and a stronger version of it - not evidence about a reading
nobody has pulled.

**AND THE SIZE IS SMALL: four readings of 608.** Worth shipping because it is
measured, principled, costs nothing anywhere else, and removes an obvious
bias; not worth quoting as a breakthrough.

###### THE GLOBAL ENTRY IS READABLE, WHICH IS WHY IT IS A PRIOR AND NOT A GUESS

`{t: 165, lo: 0, hi: 1}` - below an active length of 165 no correction at all,
above it exactly one inch. The same shape as the per-rung entries, so the
eight thin rungs that inherit it are being given the band's own structure
rather than a fitted number. Two rungs measured to want NO correction keep an
explicit zero, so the fallback cannot overrule a measured answer.

The table goes 24 rungs -> 32. **A rung the corpus has never seen still gets
nothing at runtime**, exactly as before: the fallback is EXPANDED into
explicit per-rung entries at emit time, so the engine stays a plain lookup and
needed no change.

###### AND THE DEFAULT TRAP WAS WALKED INTO AND CAUGHT

`POOL_FALLBACK` was written defaulting OFF so the experiment could not disturb
anything - and the table was then fitted with it ON. **`apply-over120.sh`
passes no environment**, so the next routine refit would have silently
re-installed the unpooled table with no code change and no warning. The
default IS the shipped value and the installed table came from plain
`sh dev/apply-over120.sh`. `POOL_FALLBACK=0` is the revert.

Second time this exact trap has appeared (after `SHRINK`), and the second time
it was the writing-down that caught it rather than a test.

###### A STALENESS CHECK THAT CAME BACK CLEAN

Worth recording so nobody repeats it: the suspicion was that the in-envelope
refits of 2026-11-16 (pooling, `LINE_SLACK`) moved the engine's lengths and
left `DUPLEX_LONG_OFFSET` fitted against the old output. **It had not** - a
fresh refit returns the same 24 rungs with four minor threshold shifts. Two
minutes to kill a plausible theory.

##### THE DERIVER AND THE ENGINE DISAGREED, AND THE BAND WAS PAYING FOR IT (owner, 2026-11-18)

*"anything else you can try?"* - and the answer was yes, but not another knob.
Seven machinery arms had just lost, so the next move was to check the form's
own ASSUMPTIONS rather than its parameters. Three had never been tested.

```
band                          n     exact BEFORE   exact AFTER
inside 96"  (recommended)   11839      98.52%        98.52%   <- UNCHANGED
96-120"     (supported)       490      94.49%        94.49%   <- UNCHANGED
over 120"   (DISCLAIMED)      608      68.42%        71.22%
ALL DUPLEX                  12937      96.95%        97.09%
```

Golden **725 byte-identical**, **invariants 20/20**, **0 failed 0 errors of
348**, `spring_calculator` regenerated and `--check` clean. Every changed hunk
is inside `DUPLEX_LONG_OFFSET`; zero rung-table lines moved.

###### ONE ASSUMPTION HELD, AND TWO DID NOT

**THE PAIR MOVES TOGETHER - CONFIRMED.** The form applies ONE offset to both
springs, which is only sound if the gap is constant. Outer minus inner is
exactly 1" in our output AND in the reference's, on all 602 past-120 readings.
Closed.

**THE GRID IS NOT THE SAME GRID OUT HERE**, and the snap was carried past the
gate from a fact that is false there:

```
REFERENCE length, fractional part
  in envelope    .00 56.5%   .25 43.5%                 <- the documented grid
  past 120"      .00 53.8%   .25 39.7%   .75  6.5%     <- a THIRD value
OUR length
  past 120"      .00 54.0%   .25 39.4%   .50  6.6%     <- one the reference
                                                          NEVER returns
```

**WE WERE PRINTING `.50` ON 6.6% OF PAST-120 FIGURES** - a length the
manufacturer does not quote anywhere, in envelope or out. That is a product
defect found by looking at the output's own shape rather than at its accuracy.

###### THE CAUSE: `duplexSnapToGrid` IS NOT A GRID SNAP

Despite the name it does one thing - lift a WHOLE inch to the quarter above at
3+ springs - and passes everything else through untouched. So an offset of
0.75 off a `.00`/`.25` base lands on `.50` and is printed as-is. Six entries
carried `hi: 0.75` or `hi: 1.75`.

**AND THE DERIVER MODELLED THAT WRONGLY.** Its `snap` rounds to the nearest of
`{lo, lo+0.25, lo+1}`, so on `125.00 - 0.25` it predicts **125** where the
engine returns **124.75**. *Every quarter-valued offset was therefore chosen
against a prediction of the engine that is wrong for exactly those offsets.*
The deriver was not fitting the engine it ships.

###### THE FIX WINS TWICE, AND THE TWO ARMS CORROBORATE EACH OTHER

Twenty shuffles, MIN pinned at 8, table emptied before fitting:

```
arm              net    mean     sd      t       wins/losses
whole            +46   +2.30   3.96   +2.60   15/3    <- shipped
engine snap      +31   +1.55   2.78   +2.49   12/4
whole + engine   +46   +2.30   3.96   +2.60   15/3   IDENTICAL to whole
```

**ACCURACY IS THE SECOND REASON; VALIDITY WAS THE FIRST.** And the mechanism
is one thing seen from two sides: correcting the model of the engine recovers
+31, and restricting to the regime where model and engine AGREE recovers +46.
`whole + engine` matching `whole` on all twenty shuffles is the check that
they do agree there - predicted before it was run.

Both are now DEFAULTS (`WHOLE_ONLY=0` and `SNAP=legacy` revert), because
`apply-over120.sh` passes no environment - the `SHRINK` lesson for the third
time. The table's offsets are now `{0, 1, 2}` and nothing else.

**QUOTE THE OUT-OF-SAMPLE FIGURE, NOT THE BAND'S.** In sample the band moved
+17 readings (68.42% -> 71.22%); out of sample the gain is **+2.3 readings of
603 per shuffle, about +0.4 points.** The in-sample number flatters by seven
times because the shipped table is fitted on everything and scored on the
same data - the split-half arms are the honest ones.

###### AND THE BAND HAS A CEILING NOBODY HAD NAMED: 93.5%

The reference's `.75` answers cannot be produced by this engine at all. Its
bonus levels are quarter-valued and learned in-envelope, where `.75` never
occurs, so no base plus a whole-inch offset reaches it. **39 of 602 readings,
6.5%, are unmatchable by construction** - which caps this band at 93.5%
however good the correction gets.

They are not the near-misses they might have been: the `.75` readings run
+2.5, +6.5, +24.5, +156.5 out, so most are wildly wrong for other reasons.
Reaching them needs a `.75` bonus level in the main table, which is a
calibration job in-envelope where it would buy nothing.

###### THE WILD RESIDUALS ARE ALL CONFIGURATIONS THE PAGE NOW REFUSES

Every one of the 14 readings out by more than 20" carries `hilift-past-pole`,
and **139 of the 602 past-120 readings carry it**. So the band's score counts
doors the engine explicitly tells the customer not to rely on. Not corrected
for - the figure stays pessimistic on purpose - but worth knowing before
anybody treats 71.22% as the product's answer on doors it will actually quote.

###### THE DERIVER NOW REFUSES TO FIT ON ITS OWN OUTPUT

The circularity trap - fitting while the table is installed - bit **three
times in one day**, twice in the session that had written the warning, because
`apply-over120.sh` ENDS by installing, so a bare `node dev/derive-over120.mjs`
straight afterwards is silently circular and reports the gains collapsed to
nothing. The tell is unmistakable (a non-empty `DUPLEX_LONG_OFFSET`), so the
script now reads the engine and **exits 1 naming the routine to run instead**.
`ALLOW_INSTALLED=1` is the deliberate bypass. A comment could not stop this;
a check can.

**AND `pkill -f` MATCHED MY OWN SHELL AGAIN** (exit 144), which is the lesson
already in this file from 2026-11-12. Kill background jobs BY PID from `ps`.

##### A LINE BEATS A SPLIT BY PRECEDENCE - AND WHEN ASKED PROPERLY, IT DESERVES TO (2026-11-17)

A real structural gap, found by reading `derive.mjs` rather than by measuring:

```
const split = line ? null : (needed ? fitSplit(ls) : null);
```

**A SPLIT IS NEVER EVEN COMPUTED WHILE A LINE EXISTS.** The form ladder is
PRECEDENCE, not measurement - and that is exactly what `LINE_SLACK=0.10`
exploited by accident, its whole gain being one group where tightening the
budget denied the line so the split could be tried.

`FORM_BY_CV=1` offers the split as a third candidate in the cross-validation
gate that already compares the line against bands. **It loses, and the way it
lied is worth more than the result.**

###### THE FIRST AIM WAS WRONG, AND THE TABLE SAID SO

It fired on three-level lines only, because the group LINE_SLACK moved was
one. Run that way it moved **exactly one group of 24 readings** - and the
table it produced explained why:

```
128 of 140 fitted lines miss NOTHING in sample (bad === 0)
```

A line that already accounts for every reading in its group cannot be beaten
by a richer form except by luck in a small cross-validation, which is all
that 24-reading win ever was. **The lines a split could beat are the ones
ACCEPTING MISSES under the slack budget, and the two worst are TWO-level:**

```
0.2625/0.2253 4spr   387 readings   bad 11      <- the gate could not see
0.2625/0.2253 3spr   312 readings   bad  4         either of these
```

Those are precisely the groups `inenv-shape.mjs` names as the biggest failing
groups in the corpus - **13 and 7 failures - and those failures ARE the `bad`
count**, the line accepting them under its budget. Re-aimed at `bad > 0`: 12
groups over 2,132 readings, which keeps the cost argument while pointing it
where the error is.

###### SEVEN GROUPS TOOK THE SPLIT, AND EVERY MARGIN WAS SELECTION

```
group                  n    split     line          bands
0.2625/0.2253 2spr   467    97.6%   -100.0%(fails)  79.4%
0.2625/0.2253 3spr   312    99.0%     97.4%         95.5%
0.2625/0.2253 4spr   387    97.4%     96.1%         94.3%
0.4062/0.331  1spr   149    98.7%     96.6%         87.9%
0.375/0.295   1spr   155    98.1%     97.4%         87.1%
0.3938/0.3125 2spr   103    98.1%     97.1%         84.5%
0.3065/0.2437 3spr   116    96.6%     95.7%         87.9%
```

+0.7 to +2.1 points, each a proper five-fold cross-validation over 100 to 467
readings. **Paired five-fold holdout over the whole corpus says the
opposite:**

```
                              net   fixed/broken   McNemar p
fold 0   2,587 readings        -3      8/11         0.6476
fold 1   5,170                 -2     19/21         0.8746
fold 2   7,764                 -5     21/26         0.5601
fold 3  10,348                -15     26/41         0.0864
FINAL   12,938                -19     27/46         0.0344   ** WORSE **
```

**A CROSS-VALIDATED SCORE IS UNBIASED FOR A FIXED CANDIDATE; THE MAXIMUM OVER
SEVERAL IS NOT.** Taking the best of line, split and bands inflates the winner
by however much noise happened to favour it, and on groups that size the noise
is a point or two - exactly the margins seen. Only the outer folds, which
selected nothing, told the truth.

**THIS IS THE "+3 READINGS AT cut 0.55" MISTAKE WEARING BETTER CLOTHES.**
There the selection was across 26 configurations on a holdout and obvious;
here each individual score really was a cross-validation, which is what made
it look legitimate. The tell, available in advance: *something chose the
winner, so the winner's own score is not an estimate of it.*

###### AND THE AIM WAS RIGHT EVEN THOUGH THE ANSWER IS NO

`bad > 0` correctly found the only lines a richer form could possibly beat.
The answer is that **a floor split cannot fix their accepted misses** - which
agrees with the straddler finding of 2026-11-13: those failures hug their
threshold within 0.0133 of frac, and a boundary that is piecewise-linear in
floor does not help with that either. Same limit, reached by a new road.

###### A REFINEMENT ON WHAT LINE_SLACK ACTUALLY DID

From the same output: the line on `0.2625/0.2253 2spr` cross-validates at
**-1** - it fails to fit on a fold at all - so the EXISTING line-vs-bands gate
rejected it and `fitSplit` ran. **The slack never denied the fit**: 11 misses
sit well inside a budget of 46. The commit that shipped `LINE_SLACK=0.10`
reasoned about the budget; the mechanism was the gate. The gain is real and
measured either way.

**THE KNOB IS OFF AND STAYS OFF.** Evidence committed as
`dev/shrink-evidence/holdout-rows-formbycv.tar.gz`. No MOD=4 confirmation was
run: that rule guards SHIPPING, and nothing here ships.

**ELEVEN LEVERS NOW.** The engine, the golden snapshot and the shipped table
were untouched throughout - every fold installs a throwaway table and the
trap restored it, confirmed at 71 rungs with a clean `git status`.

##### THE CEILING IS BENIGN, AND NOW IT IS MEASURED (2026-11-17)

The last named blind spot. `HL800_COLUMNS` publishes a highest door height
per hi-lift column as well as a lowest, `hl800Base` reads neither, and the
FLOOR turned out to be the hi-lift pole and shipped a guard. **The ceiling had
never been asked: zero readings above it, ever**, with up to ten feet of door
above the last published row at low hi-lift.

40 requests on D800-120, **half above the ceiling and half below it** at the
same hi-lifts and the same weights - without that control a poor result reads
as "tall doors are hard" rather than as the ceiling.

```
band                  n    median      p90     WORST    clean
BELOW the ceiling    20    0.176%   0.357%   0.530%        0
ABOVE the ceiling    20    0.181%   0.266%   0.292%        0

0-2 ft above          7    0.234%            0.266%
2-5 ft above          9    0.118%            0.292%
5+ ft above           4    0.168%            0.181%

non-positive multipliers (the pole's signature)            0
```

**ABOVE IS IF ANYTHING TIGHTER THAN BELOW**, there is no drift with distance,
and nothing approaches the pole's behaviour. So the basis argument was right
and is now confirmed by the reference rather than by our own engine agreeing
with itself: a polynomial in `10/H` extrapolated to a TALLER door sends
`10/H` toward zero and the high-order terms vanish.

**ZERO OF THE 40 CAME BACK CLEAN, AND THAT IS WHY TURNS WAS THE THING TO
SCORE.** These are 16 to 31 ft doors whose springs run far past the
reference's own 120" limit, so it flags essentially all of them - but it
reports `turnsOnSprings` regardless, and turns is the quantity the pole
moved. Scoring length here would have measured nothing at all.

**SO THE FLOOR IS DANGEROUS AND THE CEILING IS SAFE, BY CONSTRUCTION AND BY
MEASUREMENT.** No guard is needed above and none was added.
`dev/ceiling-sample.mjs` reads the published columns out of the engine's own
source rather than retyping them - the fourth-copy lesson - and
`dev/eval-ceiling-seed20261117.json` is committed with the line id stripped.

##### A LONG JOB MUST NOT INHERIT A BACKGROUND TASK'S PIPE

A replay launched from inside a background task sat for **TWO HOURS using 0.2
seconds of CPU**. When the task was reaped its stdout pipe lost its reader and
node blocked on the first write - a process that looks busy and is doing
nothing. It was reported as "still scoring" three times before anybody
checked.

**THE TELL IS CPU TIME, NOT ELAPSED TIME**: `ps -o time=` or
`/proc/<pid>/stat` fields 14+15. A stuck job and a slow one are
indistinguishable by any other means on a host that genuinely runs at load 20.

The launch that works puts the redirect INSIDE the inner shell:

```
nohup sh -c 'node dev/replay.mjs > /home/odoo/logs/x.log 2>&1; echo DONE >> /home/odoo/logs/x.log' > /dev/null 2>&1 &
```

A bare `setsid nohup ... > log &` from a tool call did NOT survive here. And
`pgrep -f replay.mjs` MATCHES THE SHELL RUNNING THE PGREP, so it reports
"running" when nothing is - check `ps -eo cmd | grep "node dev/replay"`
instead.

**TWO THINGS ABOUT RUNNING ANYTHING LONG HERE.** The scratchpad was cleared
mid-session and took a test log with it - the same way this repository once
lost a campaign runner - so **a log for anything long belongs in
`/home/odoo/logs`**, not the scratchpad. And the background dev server
**died under host load 28** (the documented failure from load 21 up); it does
not come back by itself, so `odoo-bin --dev=reload` has to be restarted or
the build URL stays dead.

### IT WILL NOT INSTALL BESIDE THE ORIGINAL (owner, 2026-11-10)

*"can you make it so that the spring calculator thing cant be added to
apps"* - after being told that a merge puts `spring_calculator` in the Apps
list of his LIVE database, where installing it would take `/spring-calculator`
and `/custom-torsion-spring` off the real calculator. That was measured, not
feared: with both installed here the page came back mounting
`spring_calculator.calculator`.

**`installable: False` WOULD HAVE BEEN THE WRONG LOCK.** It also stops the
second project, which is the only reason the module exists - and that project
COPIES this folder, so the flag travels with it. The danger is not the module;
it is ONE DATABASE WITH BOTH.

So the refusal is exactly the collision: a **`pre_init_hook`**,
`_refuse_beside_the_original`, raising a UserError when `spring_engineering`
is installed in the same database. On the second project that module does not
exist and the install proceeds untouched. Read off the Odoo 19 source rather
than guessed: `pre_init_hook` is called as `hook(env)` and **only on install**
(`odoo/modules/loading.py` checks `update_operation == 'install'`), so an
existing install still updates and nothing half-installs.

**A REFUSAL WITH THE REASON ON SCREEN, not a module missing from the list** -
the `aa_min_max` lesson in reverse: hiding something from Apps meant the one
person who needed it could not find it and nothing said why.

**Proved both ways here**: `odoo-bin -i spring_calculator` raises the
UserError and leaves it `uninstalled`, `spring_engineering` still `installed`,
and `/spring-calculator` still answers 200 mounting
`spring_engineering.calculator`.

**IT IS IN THE GENERATOR** (`tools/build_spring_calculator.py`), so a re-sync
keeps it. **AND IT COSTS SOMETHING, WRITTEN DOWN**: the equivalence tests in
`spring_calculator/tests/` can only run beside the original, and the original
is now exactly what blocks the install - so **those tests can no longer be run
on this build**. `--check` and the text comparison of the browser engine still
guard the carve without a database. If the equivalence tests are ever needed
again, the hook is the one line to bypass deliberately.

### A TEST THAT ASSERTED MONEY ON A DEV BUILD (2026-11-10)

Merging Prod into main left ONE unexpected failure of 129:
`AddPartsCase.test_remove_tracks_zeroes_the_line_and_redoes_the_invoice`,
`90.0 != 100.0`.

**NOT THE MERGE AND NOT THE FEATURE.** It asserted the widget's list price of
100.0 and **the dev database carries a demo pricelist taking 10% off
everything** - the same trap already recorded against the shop-grid price
work. It passes on staging and Prod, which are copies of production. Its
sibling tests escape it by setting `price_unit` by hand; this one let the list
price flow through the order, which is where a pricelist applies.

It now asserts what it MEANS - the redone invoice carries the widget and
nothing else, and the removed track is off it - which survives any pricelist.
**A test that only fails on development builds is worse than no test**: it
grows the "known failing" baseline until nobody can tell real breakage from
noise.

## THE WHOLE REPOSITORY IS GREEN, AND NEITHER "KNOWN FAILURE" WAS REAL (2026-11-10)

```
aa_spring_stock      1 failed  of  30   ->   0 failed, 0 errors of  30
spring_engineering   5 failed + 2 err of 348 -> 0 failed, 0 errors of 348
aa_shop_floor        0 of 218      aa_dealer_orders  0 of 129
work_order_sheet     0 of 259
```

Both failures had stood for weeks, both were written into this file as facts
about the business, and **neither was a defect in any code that ships.**

**ONE SAID THE STOCK WAS CORRUPT. IT WAS NOT.** The entry under
`aa_spring_stock` read *"an RH coil added there becomes an LH one ... worth
fixing, it corrupts the very stock this reports on"* - an inference from a red
test. The quants were always right; the test re-read a SQL-view row whose
fields the ORM still had cached from before the adjustment. `flush_all()`
pushes writes OUT and does not invalidate what was cached IN, and a view row's
ID is derived from what it groups, so the SAME id comes back from the second
search. One `invalidate_all()` beside the flush.

**THE OTHER SAID PREPARED-TRACK BRACKETS WERE BROKEN. THEY ARE NOT.** A
prepared track refuses as a WHOLE when one part is missing - deliberate, and
`_cart_add` says so in a warning no test read: *"We are missing a part needed
to prepare this track (Flag Angle 5.9" Black), so it was not added."* No flag
angle, no brackets, no fasteners, every count 0 - which reads exactly like a
broken bracket feature. **The part is missing only on a development
database**: the lookup wants `Flag Angle 5.9" Black` and the demo data here is
`(demo) Flag Angle 5.9" Black`. Prod has the real products. The fixtures now
MAKE the four flag angles through one `make_flag_angles()` helper, as they
already make the stud, the nut and the lag screw.

**WHAT THE BASELINE COST**: every run for weeks answered "5 failed, 2 errors -
that is the baseline", and a real regression in prepared tracks or spring
stock would have hidden inside that sentence perfectly. **A known-failing test
is not a neutral cost; it is a blind spot with a number on it.**

**AND READING THE CODE FOUND NOTHING, THREE TIMES, BECAUSE THE CODE WAS
RIGHT.** `action_apply`, `_coil_product`, `_fastener_product` and the
flag-angle lookup were all examined and all correct. One print of the quants
and one print of what `_cart_add` RETURNS had each answer immediately.
**Instrument before believing a failure's account of itself** - and a
temporary test file is the way to do it, since tests roll back and the
database is never touched.

A wrong theory on the way, discarded before it reached a commit: that the dev
catalogue held a competing stud of the same name, so the code found that one
while the test asserted on its own fixture. `psql` said the count was zero.
**Check the cheap fact before writing the story.**

## ADMIN: ADD BOX / TRACKS / SPRINGS TO A PLACED ORDER (`aa_dealer_orders`, owner 2026-11-02)

*"the original AA Impact order, our 332, does carry tracks - give me an
admin-only button that says Add Tracks, or if it has no springs Add Springs,
and it must show in the order's cost. Only for AA Impact, the only preferred
dealer, charged to account - on a purchase it must not appear"* - then *"or
box"*: the hardware box, from the door's measurements, by its series.

**W/O #332 HAD ASKED FOR TRACKS AND PAID NOTHING FOR THEM.** Its 18x11 door
needs a 144" horizontal and a 124" vertical 3" track; the longest prepared
ones are 132" and 112", so the Quick Order wrote "AA prepares it" and charged
$0. That is the case the buttons exist for.

Buttons on the sale order header - **Add Hardware Box / Add Tracks / Add
Springs** - each shown only when the order has none of that part. Locked
three ways: `groups="base.group_system"`, the compute
(`_aa_can_add_parts`: admin, confirmed, on-account partner, NO done/authorized
transaction - a card payment means it was a purchase) and the routes, which
ask `_aa_can_add_parts` again.

**THEY OPEN THE QUICK ORDER PAGE, NOT A WIZARD** (`/dealer/order/add/<id>?part=`),
filled from the order's kit lines (track/lift/drum stored; size and weight
parsed out of the line note, which is the only place the Quick Order ever
kept them) or, with no kit, the spring lines' `aa_door_*`. Because **the spring
calculator runs only in the browser** (`spring_bridge.js`); a back-office form
could not size a spring without a second copy of the model.

His three answers:

- **A TRACK LONGER THAN ANY PREPARED ONE IS PRICED PER INCH** off the longest
  prepared track of that size and colour. It goes on `product_custom_track`,
  a SERVICE - the longest prepared product on the line would raise a Track
  Prep job for the WRONG LENGTH. The bench still cuts it from the kit line's
  note. Its name must never contain "Horizontal Track"/"Vertical Track"
  (`_aa_track_facts` reads those words). Normal Quick Orders still say "AA
  prepares it" at $0 - this pricing is only in the add flow.
- **THE BOX** is the kit picked from the width, as the Quick Order does,
  added with no add-ons ticked.
- **THE ORIGINAL INVOICE IS REDONE** (`_aa_reinvoice`): reset to draft, new
  lines appended, posted again under the same number - only while
  `payment_state == 'not_paid'`. Anything paid on it, or a reset refused (lock
  date), and the new lines go on an invoice of their own instead. Quantity is
  forced to the ordered quantity because a delivery-policy product would
  otherwise invoice 0. An order never invoiced is left alone.

### AND ON THE SHOP FLOOR, WITH REMOVE (owner, 2026-11-02, an hour later)

*"we were talking about adding hw box, springs or tracks here in shop floor
if the order doesn't have it - put in by mistake or whatever - and also
removing it from the order."* The buttons belong where he runs the floor: the
Overview list, inside an opened row, **"Order parts (admin)"** - Add for what
the order lacks, Remove for what it has. The sale order header keeps its Add
buttons too.

The board carries `parts` from `sale.order._aa_parts_board()`, asked through
`hasattr` so `aa_shop_floor` takes no dependency on `aa_dealer_orders`; None
for anybody but an admin and for any order that was a purchase. **Add** goes to
the same pre-filled page with `back=shop-floor` and comes back to the floor.
After adding, `_aa_create_station_productions()` is called - it is what
confirmation calls, it skips lines that already have a job - so an added
spring or box gets its Shop Floor job; a prepared track's comes from Odoo's
route as the line is made.

**Remove** (`aa_remove_part`): refused once a job for that part is done or
being worked on, or anything is delivered - that is a return, not a mistake on
the order. Otherwise the jobs are cancelled, the lines go to quantity 0 (Odoo
will not delete a confirmed line) and the unpaid invoice is redone without
them; a paid one is left alone with a note to issue a credit note. Springs
take their plastic filler with them. A box taken off re-runs
`_aa_create_station_productions` so its boxed lift cables get a job of their
own.

## ADMIN: CHANGE A SPRING BEFORE IT IS WOUND (`aa_shop_floor`, owner 2026-11-25)

*"que admin antes de mandar los muelles a michel pueda modificarlos ...
cambiar cable, id y el drum que se uso para el calculo y cambiar tipo de lift
o cantidad de high lift ... deben recalcularse y actualizar la orden con su
precio"*.

Shop Floor > Overview list > open an order > **Springs (admin): Change
springs** (`models/spring_edit.py`, `static/src/mrp_display/spring_edit.*`).
Spring I.D., wire (recommended or any stocked size), springs on the door,
lift type, hi-lift / track radius, drum, door weight and height, cycles.

**THE CALCULATOR RUNS HEADLESS IN THE DIALOG**, as `spring_bridge.js` does for
the Quick Order - no second spring model. The server only runs
`quote_assembly` on the posted spec, then rewrites the spring line (spec,
description, door, price netted after tax like `add_assembly_lines`), adds /
re-measures / zeroes the 5 1/4" filler line, redoes an UNPAID invoice (a paid
one is named in the chatter), and gives the Springs job the new spec with a
fresh coil plan (`_aa_replan_coil_cuts`). Before / after goes in the order's
chatter.

Admins only (`base.group_system`), any order. **Refused once the Springs job
is in progress or done, or delivered**, and for anything but a Single (duplex
is not sold). A red warning blocks Save.

## Order Coverage (`aa_order_coverage`, owner 2026-11-18)

*"necesito hacer algo en inventario que cuando entre me salgan todas las
ordenes ... ver hasta cual me da con el inventario que tengo actualmente ...
y ademas filtros por los articulos que llevan las ordenes, por ejemplo
quiero saber solamente de los tracks hasta que orden me llega o las
visagras."* Built on staging1 first, at his request.

**FIRST COME FIRST SERVED, PER PART.** Open Work Orders (the warehouse's
`pick_type_id`) are queued by sale order date; each part's on-hand stock is
handed down the queue, and an order that finds too little takes what is
left and is SHORT. Because each part is allocated on its own, "tracks only"
is the same lines with the rest hidden - the family filter is a plain search
panel and nothing is recomputed when it changes.

**WHAT AN ORDER NEEDS** is its open Work Order moves plus the raw moves of
its open jobs (found by `origin` = sale order name); a part the order's own
open job will make (prepared track, spring assembly) is not asked of the
shelf twice. Springs are coil (`aa_spring_stock`) and are not in this answer.

The lines are rebuilt every time the menu opens, ONE SET PER USER (record
rule), read with sudo so a stock clerk can see figures that need sale orders
and jobs.

**ONE MENU: Inventory > Reporting > Orders to Make** (owner: "dejemos
solamente el que creamos ahora"). A client action: part-family chips, every
open order marked Can make / Missing parts for the ticked families (decided
in the browser - exact, because stock is allocated per part), and a What We
Don't Have tab ("por pedir me refiero a que no tengamos") = what the open
orders need less the shelf, with incoming purchases shown beside it, not
taken off. The old Order Coverage / Coverage by Family menus were removed;
their views remain.

**A SERVER ACTION WITH NO GROUP DEMANDS WRITE ACCESS** to its model
(`_can_execute_action_on_records`), so menus on a read-only model refused
even the administrator. Tests that run as superuser cannot see it - open
menus as a plain stock user.
Families are the product category name; uncategorised cable parts are
"Cables". New module: Apps > Update Apps List > install "AA Order Coverage".

### THE NEXT P.O. TAB (owner, 2026-11-18)

*"que el sistema solo me haga el proximo PO de hardware ... que entienda que
me viene en una fecha determinada ... basado en las ordenes puestas y un
pronostico del futuro"*. His answers: ONE P.O. PER VENDOR (the product's
first vendor), kept on the screen until it is put in Purchase and confirmed;
forecast = AVERAGE USE (done moves to customer or production, last 90 days,
`aa_order_coverage.forecast_days`); how much depends on each VENDOR'S LEAD
TIME. `models/next_po.py`:

    order = open orders + use/day x (lead + cycle) + Min/Max minimum
            - on hand - CONFIRMED P.O.s still to arrive

`aa_lead_days` / `aa_cycle_days` on res.partner (cycle blank = the lead
again), edited on the tab. Every supplierinfo `delay` in his data is 1, so
the lead is ONLY meaningful once set - the card says so. A DRAFT is not
counted as coming. "Create draft P.O." makes an RFQ flagged `aa_suggested`;
pressing it again REWRITES that draft rather than making a second. Products
with any BoM are never suggested - their raw parts carry the use.

**SPRING COIL IS ORDERED IN WHOLE COILS** (owner, same day: *"el PO de
muelles me lo tienes que dar en serpientes y yo debo escoger el largo ...
7 u 8 pies"*). `COIL-` rows carry `need_in`; the card has a 7/8 ft selector
(`aa_coil_feet` on the vendor, default 7) and the PO line is coils x ft x 12
INCHES, its description naming the coils. Cable rounds to whole 500 ft reels
and anything whose vendor description says "N pcs/box" (Action's trims, 15)
to whole boxes.

**THE ORDERS TAB DATES WHAT IS SHORT** (owner, same day: a green dot for
what can be made, click to see what is missing, which P.O. is on its way and
when, and roughly when the order could be finished). FIRST COME FIRST SERVED
carries on past the shelf: a short line is covered on the date the shelf plus
CONFIRMED P.O. arrivals (`date_planned`, earliest first) reach all demand up
to and including that order (`_aa_lines_with_arrivals`). The order is ready
about the last such date plus 2 working days (the shop's lead time); one short
part on no P.O. means red, no date.

**THE DATE NOW COUNTS THE SHOP'S CAPACITY** (owner, same day: *"hacemos 6-9
tracks al dia, y 10 a 15 cajas de hardware con sus muelles, dame una fecha mas
realistica"*). An order can start the working day after its last missing part
lands (today when nothing is missing); the track bench and the hardware bench
then work through orders in the order they become ready, oldest first among
equals, each at its own rate (`aa_order_coverage.per_day_tracks` / `_boxes`,
default the LOW end, 6 and 10, edited on the tab). A TRACK is one door's set
(the larger of the horizontal and vertical job quantities); a BOX is a kit job,
its springs inside it. Red orders take no capacity. Computed in the browser
(`schedule()` in board.js) from `tracks`/`boxes` per order (`_aa_work_left`).

**A SETTINGS TAB HOLDS ALL OF IT** (owner, same day: lead time per vendor +
shipping time + tracks, boxes AND springs a day). Springs became their own
bench (`per_day_springs`, default 20, counted per spring on spring jobs). A
P.O. arrives `aa_lead_days` (calendar, to the day it ships) then
`aa_ship_days` WORKING days later (`_arrival_date`) - ATL ships 12/11 and is
here 12/18 with 5. The ready date only lets the TICKED families hold an
order back, like the rest of the tab.

**CLOSED DAYS** (owner, 2026-11-18: *"nosotros empezamos enero 4 a
trabajar"*, closed from the 24th of December). `aa_order_coverage.closed_days`,
edited on the Settings tab: one date or FROM..TO per line, default
`2026-12-24..2027-01-03` while UNSET. Saved empty is stored as a space, because
Odoo's `set_param` DELETES a param given a falsy value and the default would
come straight back. The schedule (`isWorkday` in board.js) skips weekends and
these; a vendor's shipping days do not, since a truck still drives.

### BOTH FLAG ANGLE SIZES ARE ONE POOL FOR THE ARRIVAL DATE (owner, 2026-11-24)

*"si ya hay una orden de chi puesta por una cantidad grande de hardware no
tenemos tracks para 391"*. P00009 was counted all along; it brought the 5.9"
flag angles only, so every order wanting a 6-3/8" read "not ordered" - the
flag angle, not the track, held the order red. `_aa_lines_with_arrivals` now
pools shelf, demand and confirmed arrivals of both sizes of ONE colour (never
another colour), first come first served; an arrival of the other size shows
as `P00009 (Flag Angle (Black, 5.9"))`.

**AND THEN THE NEXT P.O. TAB AND THE MISSING COLUMN** (owner, same day:
*"arregla lo de los flags todavia sigue"*). Next P.O. kept suggesting 6-3/8"
(36 Galvanized, 12 White on staging) with the 5.9" on its way: what one size
has spare (shelf + confirmed P.O.s - its own open orders, forecast and
minimum) now comes off what the other would be ordered (`other_size` on the
row). On the Orders tab a short flag covered by the OTHER size's P.O. leaves
the red Missing text and shows as "Use N Flag Angle (..., 5.9") from P00009
(date)" - `po_part` on the line.

### ONE DOOR, ONE HARDWARE LINE: CHI OR ATL (owner, 2026-11-25)

*"yo no puedo mesclar hinges de chi con jamb brackets de ATL"*. His three
answers: the parts that must come from ONE line on a door are **jamb
brackets, hinges and bottom bracket**; **CHI goes first when the hardware is
powder coated, mill finish takes whichever line has the stock**; and **the ATL
horizontal needs the 2x2 angle bolted on**, where CHI's comes with it.

`models/hw_line.py`. On the template: `aa_hw_line` (CHI / ATL / blank = fits
both), `aa_line_must_match`, `aa_line_twin_id` (the same part from the other
line - variants paired by their value NAMES, so the ATL template must carry
the same Colour / Size values; paired both ways on create and write),
`aa_prep_part_id` / `aa_prep_part_qty` / `aa_prep_note` (the 2x2 angle).

**ORDERS TO MAKE** (`_aa_other_line`, after the flag swap, before paint):
the must-match parts of an order switch TOGETHER, only when the other line
has spare for every one of them; a part with no twin (no ATL hinge yet) keeps
the whole door on its line - never half a door. A powder-coated order on ATL
is offered CHI back. A part that fits either line (the horizontal) is offered
on its own. Buttons: **Make with ATL** -> `sale.order.aa_set_hw_line`, **Use
it** -> `aa_use_twin` (adds the prep part to the job).

**THE SWITCH WRITES `product_id` ON THE OPEN MOVES**, Work Order, its
`move_dest_ids` and the job raw moves - not cancel-and-recreate - because a
kit's delivered quantity is counted by each move's `bom_line_id`, which a
product write keeps. All or nothing; refused once a part is picked. The kit
card reads the BoM (CHI), so `_aa_pieces_for_line` in aa_shop_floor maps its
box contents through the order's line.

**THE DATA IS NOT ALL THERE YET**: until ATL hinges and an ATL bottom bracket
exist and are paired, no kit door can go ATL - which is the rule working.

## AA part numbers (`aa_part_numbers`, owner 2026-11-18)

*"quiero ponerle nuestro part number a todos nuestros productos"* - and when
asked: made and given here ("lo crearas tu y los pondras tu"), a prefix per
family ("AA-TRK-001"), variants sharing the number with a letter at the end,
stocked products only.

**A FIELD OF ITS OWN, NEVER `default_code`** - his standing rule is that the
supplier's code stays in Internal Reference. `aa_part_base` on the template,
`aa_part_number` (unique) on the variant.

**A NUMBER NEVER CHANGES ONCE GIVEN** - renaming or recategorising leaves it.
New products take the next number of their family on create; a new variant
takes the next free letter; a once-single product keeps its bare number and
it stands for A. Letters run A..Z, AA, AB (Cut Down Hinge has 27 variants).

**ACTIVE PRODUCTS ONLY.** The first staging install numbered 111 archived
templates - the products the 2026-10-21 catalogue merge folded into variants
- putting 111 gaps in the families before a single real part. An archived
product is numbered when brought back (write on `active`); a letter already
given stays reserved even on an archived variant.

The family is the product CATEGORY, mapped to three letters by hand in
`FAMILY_PREFIX` (TRK HNG SPR DRM RLR SHF EBP MSC BLT MTR KIT); his cable,
sleeves, thimbles and stops have no category and are CBL. Variants are
lettered in attribute order (attribute sequence, then value sequence).

**THE SUPPLIER'S NUMBER IS LABELLED "Supplier Part #"** (owner, same day:
"quisiera mantener el # de parte del proveedor como referencia") - Odoo's own
`default_code`, only its label changed (field string on both models, plus the
template form, where Odoo writes `string="Reference"` itself), and moved next
to AA Part # in the product list. 57 of his 368 stocked variants have none and
never had one (RAW tracks, flag angles, hinges #8/#9).

**`_aa_next_base` READS WITH RAW SQL, SO IT FLUSHES FIRST** - otherwise two
products numbered in one run get the same base. New module: Apps > Update
Apps List > install "AA Part Numbers"; the install numbers everything.

## Door Racks (`aa_door_racks`, owner 2026-11-25)

Finished doors from Hialeah are stored at 9753 on cantilever racks; the owner
wanted the system to know the racks, say where each incoming BUNDLE goes,
pack them tightly, find an AA order # and let an admin move them. Inventory >
Door Racks > Rack Map (an Owl client action, `static/src/rack_board.*`).
Built on staging1 first at his request. Every rule is in plain Python in
`models/engine.py`, and `README.md` lists them with his numbers: sides A-D
(arms 0/74.5/134.5/209), E (0/74/148), 24" overhang, 2 arms up to 10', 3
above, 11' on one 74.5" unit (my call, his "decide the best"), never one arm
or a shared arm, back/front rows (53" arms), level 1 = floor legs 39", 2-4
36", 5 unlimited, stack = panels x 3 1/4" (packed, with cardboard) + 1.5"
board between doors (none under the bottom one), and 5" is always left free
above a stack for the forklift (a setting). A door leaves the rack when the Supply order whose PO Number
is its AA order # is dispatched (`stock.picking._action_done`).

### WHICH MARK IS THE DOOR (owner, 2026-11-30)

*"cuando te ponga manual order # me deves a dar a escoger que marca es la
puerta ya que aveces es una puerta mas grande que la otra"*. A TYPED order #
used to take the next door of the order in line order, so a bundle holding the
16' door of an order whose first line is a 9' was sized as a 9'. Now
`board_scan(code, taken, mark)` answers `{choose: [marks]}` when the order #
was typed (not an `AAD|` sticker) and the order has 2+ marks; the board shows
one button per mark (size, panels, how many on the order / on the racks / in
this bundle) and calls back with the mark. A mark is the kit row's `tag` (the
Quick Order line's door name) or A, B, C... by row (`_mark_label`), and is
stored on `aa.door.mark` and shown on the map, search, bundle label. The door
# within the mark skips doors already in the bundle, then doors already on
the racks. One mark = no question, as before.

## ADMIN: CHANGE A DOOR'S TRACKS BEFORE JORGE (owner, 2026-11-30)

*"aveces nosotros cambiamos de tracks 2\" y 3\" quiero q admin pueda cambiar
los tracks de cualquier tipo de configuracion de tracks q tenemos antes de
mandarle la orden a jorge"*. Shop Floor > Overview list > open an order >
**Tracks (admin): Change tracks**, one row per door (kit line). Server in
`aa_dealer_orders/track_edit.py`, dialog in
`aa_shop_floor/static/src/mrp_display/track_edit.*`, board key `tracks_edit`
(asked through hasattr, like `parts`).

Picks one of the five `AA_TRACK_TYPES`. The kit line gets the new
`aa_track_type` and its note's `Track:` segment (sticker, FTSC, cable cut and
Work Order Sheet read the kit, so they follow); the door's track lines go to
0 with their Track Prep jobs cancelled; new ones are picked by
`Catalog.door_items` exactly as the Quick Order does, a track longer than any
prepared one priced per inch off the longest; unpaid invoice redone. LHR adds
no tracks (the Quick Order's rule). Lift, high lift and springs are NOT
touched - the dialog warns when the radius changes and the order has springs.
THE COLOUR is the door's current tracks' (`_door_colour`), else the kit's
Finish Color with Mill Finish = Galvanized - NOT `_aa_door_rows`' colour, which
only knows Black/White and re-picked a Galvanized door's tracks in White on
staging (S00195). THE KIT'S TRACK ROLLERS (2"/3", a kit attribute and box
components) are NOT swapped - the dialog warns (`_roller_mismatch`); asked the
owner whether to swap them. Proved on staging S00195 door 1, 3" 15R -> 2" 15R:
door 1's MO cancelled, door 2's identical-product MO kept, new 2" MO and custom
track job raised, INV/2026/00008 redone. Admin + confirmed order, any customer (like Change springs). Refused once a
Track Prep job of that door is started/done or a track delivered.

A track line knows its door from "Tracks for Door N" in its name; with one
kit every track line is that door's, with several and an unnamed line the
board refuses. `_aa_door_track_jobs` keeps only jobs whose destination move's
sale line is one of THESE lines, because `_aa_part_jobs` finds prepared-track
jobs by order + product and would take another door's identical track too.

## RAW TRACKS ARE VARIANTS TOO (owner, 2026-11-27)

*"crea variantes con todos los tracks raws de todas sus medidas al igual que
los terminados de 2" y 3" y ajusta el codigo sin que nada se rompa"* - the
RAW stock goes the way the prepared tracks went on 2026-10-23 (when he said
"Leave RAW alone"; he has now asked for it). His three answers:

- **THE PREPARED TRACKS STAY AS THEY ARE** - they were already four products
  with variants.
- **ATL IS A CHOICE ON THE SAME PRODUCT** ("Dentro del mismo producto"), not
  its own product: a third attribute **Line (CHI / ATL)**, only on a family
  that has an ATL piece (today the horizontals).
- **EACH PIECE KEEPS ITS AA PART #** - the engine moves `aa_part_number` from
  the old product to its variant exactly like the barcode.

FOUR FAMILIES, discovered from the catalogue (`raw_track_families.py`), merged
by the same engine through **Inventory > Configuration > Catalogue Merge** -
never by a deploy. Attributes: **Stock Length** (`attribute_raw_track_length`,
9'6" / 7'4" - its OWN list, never the prepared track's 96"), Colour, and Line
(`attribute_hardware_line`). Holes (a Black ATL) are archived as usual.

**ONE READER, BOTH SHAPES**: `product.product._aa_raw_track_facts()` in
`track_facts.py` -> {kind, size, inches, colour, line}, reading
`_aa_choice_text`, so the old name and the folded variant both work. Every
name regex that took a RAW track apart is gone or falls back to it: the Track
Prep swap and card (`track_swap.py`, `track_card.py`, `mrp_production.py`) and
Orders to Make (`coverage.py`, which keeps its own pattern only for a database
without spring_engineering). A longer-track swap must match the LINE too - an
ATL piece comes without its 2x2 angle.

**THE CHI/ATL PAIRING MOVED INTO THE PRODUCT.** `_aa_line()` reads the Line
value before the template's `aa_hw_line`; `_aa_line_twin()` on a variant with a
Line value is the ACTIVE sibling with the other line and every other value the
same. **THE 2x2 ANGLE IS PER VARIANT** (`aa_variant_prep_part_id/qty/note` on
product.product, shown on the variant form), because each ATL length takes the
angle of ITS length; the merge carries the old ATL template's prep fields down.
`_aa_prep_part()` / `_aa_prep_note()` read the variant first, the template
after - always call those, never the template field.

**THE PRICE PLAN SHORTCUT**: a family whose old products all cost the same
needs no plan - every extra is nought. Without it the RAW families were refused,
because the probe "the base in ATL" (a Black ATL piece) does not exist.

**A PICKED MOVE STILL REFUSES ITS FAMILY**: on Prod on 2026-11-27 AAM/MO/00748
held a picked 3" Horizontal RAW 9'6" Black, which would hold back the whole
3" horizontal family until that job is finished or reset.

Not installable here: `aa_shop_floor` needs `mrp_workorder` (Enterprise), so
its changes were compiled and are proved on the Odoo.sh build, not locally.

## 2" AND 3" PREPARED TRACKS ARE ONE PRODUCT PER TYPE (owner, 2026-11-28)

*"quiero los tracks de 2" y 3" en un solo producto con las medidas y colores
de variantes y sub variantes sin afectar nada mas"* - two products, he chose:
**Horizontal Track** and **Vertical Track**, each Track Size (2"/3") ->
Colour -> Length (the vertical keeps Track Preparation). **RAW stays as it
is.** And, interrupting: *"un track terminado se reserva unicamente para la
orden q fue echa"*.

**THE 3" VARIANTS ARE MOVED, NOT RE-MADE** (`models/track_size_merge.py`):
`product_tmpl_id` is rewritten on each live 3" product.product and its values
swapped for the 2" template's own records + 3". Ids kept, so stock,
reservations, open MOs, sale lines, costs, part numbers and barcodes never
move. The catalogue-merge engine was NOT used for this: it re-creates
variants and re-reserves, and a finished track must stay with its order.

**PRICES**: the 3" long lengths step up more than the 2" ones (+48.92 vs
+41.57 horizontal), which additive extras cannot say. The size carries the
common gap; `product.product.aa_price_adjust` (on the variant form) carries
the rest and is added into Odoo's own `price_extra`. Every price is checked
before the family commits.

**THE PREP BOMS**: each size had a template BoM drawing its own RAW by
Colour/Length values. The 3" lines are MOVED (records, so open moves keep
their `bom_line_id`) onto the 2" BoM and every line is tagged with its size;
open MOs' `bom_id` follows; the old BoM is archived.

**THE SIZE IS READ OFF THE VARIANT** - `_aa_chosen_track_size()` in
`track_facts.py`, used by `_aa_track_facts` and the flag-angle pick
(`sale.order._track_prep_track_size`). Display names now END with the size:
`Horizontal Track (Black, 96", 3")` - ptavs order by line id.
`track_families.py` skips a type once folded, or its archived one-per-length
products would be offered for merging again.

Run from **Inventory > Configuration > Catalogue Merge > "Merge 2" + 3"
tracks"** - its own button, so it never merges another family with it.

**AND THEN THE RAW TOO** (owner, same night, seeing the RAW still split:
"RAW 2"+3" juntos"): **Horizontal Track RAW** and **Vertical Track RAW**,
Track Size -> Stock Length -> Colour (-> Line CHI/ATL on the horizontal).
Same rule, same button: each one-piece RAW product's variant is MOVED onto
the survivor with its ids kept, its choices read off its own name by
`_aa_raw_track_facts` (which now also reads a Track Size value). The old
template's 2x2-angle prep goes to `aa_variant_prep_*`, vendor prices get the
variant, the picture becomes the variant's. **No hole variants are built**
(a Black ATL, a 2" 10'6"): they would each take an AA part number, and an
`always` combination with no variant is already impossible to Odoo. Every
non-ATL horizontal now carries Line = CHI, the 2026-11-27 design.
`raw_track_families.py` skips a type once folded.

**PRESS "MERGE 2" + 3" TRACKS" BEFORE "MERGE FOR REAL"** (Prod, 2026-11-30).
The general button merged the RAW per size first (`2" Horizontal Track RAW`,
`3" ...`, each with variants), leaving no one-piece RAW for the 2"+3" fold.
`_aa_merge_raw_size_templates` now folds that shape too: the 3"-only lengths
(10'6", 17'6", 15'4") are ADDED to the 2"'s choices without building
products, then `_aa_track_size_do` moves the 3" variants with ids kept, with
`rebuild_check=False` because a RAW family has deliberate holes.
