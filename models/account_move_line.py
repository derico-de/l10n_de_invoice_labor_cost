# Copyright 2025 Maik Derstappen (https://derico.de)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class AccountMoveLine(models.Model):
    _inherit = "account.move.line"

    l10n_de_labor_cost_pct = fields.Float(
        string="Labor Cost %",
        digits=(5, 2),
        compute="_compute_l10n_de_labor_cost_pct",
        store=True,
        readonly=False,
        help="Percentage of this line's amount that is labor cost (0-100).",
    )
    l10n_de_labor_cost_use_manual = fields.Boolean(
        string="Manual Labor Cost",
        default=False,
        help="Use a fixed labor cost amount instead of the percentage.",
    )
    l10n_de_labor_cost_manual = fields.Monetary(
        string="Manual Labor Amount",
        currency_field="currency_id",
        help="Fixed net labor cost amount for this line (overrides percentage).",
    )
    l10n_de_labor_cost_net = fields.Monetary(
        string="Labor Cost (Net)",
        currency_field="currency_id",
        compute="_compute_l10n_de_labor_cost",
        store=True,
    )
    l10n_de_labor_cost_tax = fields.Monetary(
        string="Labor Cost Tax",
        currency_field="currency_id",
        compute="_compute_l10n_de_labor_cost",
        store=True,
    )
    l10n_de_labor_cost_gross = fields.Monetary(
        string="Labor Cost (Gross)",
        currency_field="currency_id",
        compute="_compute_l10n_de_labor_cost",
        store=True,
    )

    @api.depends("product_id")
    def _compute_l10n_de_labor_cost_pct(self):
        for line in self:
            if line.display_type in ("line_section", "line_note"):
                continue
            if line.product_id:
                line.l10n_de_labor_cost_pct = (
                    line.product_id.l10n_de_labor_cost_pct
                )

    @api.depends(
        "l10n_de_labor_cost_pct",
        "l10n_de_labor_cost_manual",
        "l10n_de_labor_cost_use_manual",
        "price_subtotal",
        "price_total",
        "display_type",
    )
    def _compute_l10n_de_labor_cost(self):
        for line in self:
            if line.display_type != "product":
                line.l10n_de_labor_cost_net = 0
                line.l10n_de_labor_cost_tax = 0
                line.l10n_de_labor_cost_gross = 0
                continue

            if line.l10n_de_labor_cost_use_manual:
                labor_net = line.l10n_de_labor_cost_manual
            else:
                labor_net = line.price_subtotal * (
                    line.l10n_de_labor_cost_pct / 100.0
                )

            # Proportional tax computation
            price_tax = line.price_total - line.price_subtotal
            if line.price_subtotal:
                labor_tax = price_tax * (labor_net / line.price_subtotal)
            else:
                labor_tax = 0.0

            currency = line.currency_id
            line.l10n_de_labor_cost_net = (
                currency.round(labor_net) if currency else labor_net
            )
            line.l10n_de_labor_cost_tax = (
                currency.round(labor_tax) if currency else labor_tax
            )
            line.l10n_de_labor_cost_gross = (
                line.l10n_de_labor_cost_net + line.l10n_de_labor_cost_tax
            )
