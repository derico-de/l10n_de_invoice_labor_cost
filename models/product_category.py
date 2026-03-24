# Copyright 2025 Maik Derstappen (https://derico.de)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class ProductCategory(models.Model):
    _inherit = "product.category"

    l10n_de_labor_cost_pct = fields.Float(
        string="Labor Cost Percentage Default",
        digits=(5, 2),
        default=0.0,
        help="Default labor cost percentage for products in this category (0-100). "
        "Used for §35a EStG labor cost disclosure on invoices.",
    )

    @api.constrains("l10n_de_labor_cost_pct")
    def _check_l10n_de_labor_cost_pct(self):
        for categ in self:
            if not 0 <= categ.l10n_de_labor_cost_pct <= 100:
                raise ValidationError(
                    self.env._(
                        "Labor cost percentage must be between 0 and 100."
                    )
                )
