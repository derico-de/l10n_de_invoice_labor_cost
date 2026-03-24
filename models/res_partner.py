# Copyright 2025 Maik Derstappen (https://derico.de)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    l10n_de_show_labor_cost = fields.Boolean(
        string="§35a Labor Cost Disclosure",
        default=False,
        help="Enable §35a EStG labor cost disclosure by default on invoices "
        "for this partner.",
    )
