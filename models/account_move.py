# Copyright 2025 Maik Derstappen (https://derico.de)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class AccountMove(models.Model):
    _inherit = "account.move"

    l10n_de_show_labor_cost = fields.Boolean(
        string="§35a Labor Cost Disclosure",
        compute="_compute_l10n_de_show_labor_cost",
        store=True,
        readonly=False,
        copy=True,
        help="Show labor cost disclosure on invoice per §35a EStG.",
    )
    l10n_de_labor_cost_net = fields.Monetary(
        string="Labor Cost (Net)",
        currency_field="currency_id",
        compute="_compute_l10n_de_labor_cost_totals",
        store=True,
    )
    l10n_de_labor_cost_tax = fields.Monetary(
        string="Labor Cost Tax",
        currency_field="currency_id",
        compute="_compute_l10n_de_labor_cost_totals",
        store=True,
    )
    l10n_de_labor_cost_gross = fields.Monetary(
        string="Labor Cost (Gross)",
        currency_field="currency_id",
        compute="_compute_l10n_de_labor_cost_totals",
        store=True,
    )

    @api.depends("partner_id")
    def _compute_l10n_de_show_labor_cost(self):
        for move in self:
            move.l10n_de_show_labor_cost = (
                move.partner_id.l10n_de_show_labor_cost
                if move.partner_id
                else False
            )

    @api.depends(
        "invoice_line_ids.l10n_de_labor_cost_net",
        "invoice_line_ids.l10n_de_labor_cost_tax",
        "invoice_line_ids.l10n_de_labor_cost_gross",
    )
    def _compute_l10n_de_labor_cost_totals(self):
        for move in self:
            lines = move.invoice_line_ids.filtered(
                lambda l: l.display_type == "product"
            )
            move.l10n_de_labor_cost_net = sum(
                lines.mapped("l10n_de_labor_cost_net")
            )
            move.l10n_de_labor_cost_tax = sum(
                lines.mapped("l10n_de_labor_cost_tax")
            )
            move.l10n_de_labor_cost_gross = sum(
                lines.mapped("l10n_de_labor_cost_gross")
            )
