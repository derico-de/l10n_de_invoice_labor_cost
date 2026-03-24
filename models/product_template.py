# Copyright 2025 Maik Derstappen (https://derico.de)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class ProductTemplate(models.Model):
    _inherit = "product.template"

    l10n_de_labor_cost_pct = fields.Float(
        string="Labor Cost Percentage",
        digits=(5, 2),
        compute="_compute_l10n_de_labor_cost_pct",
        store=True,
        readonly=False,
        help="Percentage of the product price that constitutes labor cost (0-100). "
        "Used for §35a EStG labor cost disclosure on invoices.",
    )

    @api.depends("categ_id")
    def _compute_l10n_de_labor_cost_pct(self):
        for product in self:
            product.l10n_de_labor_cost_pct = (
                product.categ_id.l10n_de_labor_cost_pct
            )

    @api.constrains("l10n_de_labor_cost_pct")
    def _check_l10n_de_labor_cost_pct(self):
        for product in self:
            if not 0 <= product.l10n_de_labor_cost_pct <= 100:
                raise ValidationError(
                    self.env._(
                        "Labor cost percentage must be between 0 and 100."
                    )
                )
