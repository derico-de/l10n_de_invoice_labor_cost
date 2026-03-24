# Copyright 2025 Maik Derstappen (https://derico.de)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import Command
from odoo.addons.account.tests.common import AccountTestInvoicingCommon
from odoo.exceptions import ValidationError
from odoo.tests import tagged


@tagged("-at_install", "post_install")
class TestLaborCost(AccountTestInvoicingCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        # Product category with labor cost default
        cls.categ_labor = cls.env["product.category"].create(
            {
                "name": "Labor Services",
                "l10n_de_labor_cost_pct": 100.0,
            }
        )
        cls.categ_mixed = cls.env["product.category"].create(
            {
                "name": "Mixed Services",
                "l10n_de_labor_cost_pct": 60.0,
            }
        )

        # Products
        cls.product_labor = cls.env["product.product"].create(
            {
                "name": "Installation Service",
                "type": "service",
                "categ_id": cls.categ_labor.id,
                "list_price": 1000.0,
            }
        )
        cls.product_mixed = cls.env["product.product"].create(
            {
                "name": "Montagepaket",
                "type": "service",
                "categ_id": cls.categ_mixed.id,
                "list_price": 500.0,
            }
        )
        cls.product_material = cls.env["product.product"].create(
            {
                "name": "Material",
                "type": "consu",
                "list_price": 200.0,
                "l10n_de_labor_cost_pct": 0.0,
            }
        )

        # Partner with §35a flag
        cls.partner_35a = cls.env["res.partner"].create(
            {
                "name": "Privatkunde Schmidt",
                "l10n_de_show_labor_cost": True,
            }
        )
        cls.partner_normal = cls.env["res.partner"].create(
            {
                "name": "Firma GmbH",
                "l10n_de_show_labor_cost": False,
            }
        )

        # Tax 19%
        cls.tax_19 = cls.company_data["default_tax_sale"]
        # Tax 7% - create if needed
        cls.tax_7 = cls.env["account.tax"].create(
            {
                "name": "7% MwSt.",
                "type_tax_use": "sale",
                "amount_type": "percent",
                "amount": 7.0,
                "company_id": cls.company_data["company"].id,
            }
        )

    def _create_invoice(self, partner=None, lines=None):
        """Helper to create a customer invoice."""
        partner = partner or self.partner_35a
        move_vals = {
            "move_type": "out_invoice",
            "partner_id": partner.id,
            "invoice_line_ids": [],
        }
        for line_vals in lines or []:
            move_vals["invoice_line_ids"].append(Command.create(line_vals))
        return self.env["account.move"].create(move_vals)

    def test_product_100_percent_labor(self):
        """Product with 100% labor → labor_cost_net == price_subtotal."""
        invoice = self._create_invoice(
            lines=[
                {
                    "product_id": self.product_labor.id,
                    "quantity": 1,
                    "price_unit": 1000.0,
                    "tax_ids": [Command.set(self.tax_19.ids)],
                }
            ]
        )
        line = invoice.invoice_line_ids.filtered(
            lambda l: l.display_type == "product"
        )
        self.assertAlmostEqual(line.l10n_de_labor_cost_pct, 100.0)
        self.assertAlmostEqual(line.l10n_de_labor_cost_net, line.price_subtotal)
        self.assertAlmostEqual(
            line.l10n_de_labor_cost_gross, line.price_total, places=2
        )
        # Invoice level
        self.assertAlmostEqual(
            invoice.l10n_de_labor_cost_net, line.price_subtotal
        )

    def test_product_0_percent_labor(self):
        """Product with 0% labor → all labor fields = 0."""
        invoice = self._create_invoice(
            lines=[
                {
                    "product_id": self.product_material.id,
                    "quantity": 2,
                    "price_unit": 200.0,
                    "tax_ids": [Command.set(self.tax_19.ids)],
                }
            ]
        )
        line = invoice.invoice_line_ids.filtered(
            lambda l: l.display_type == "product"
        )
        self.assertAlmostEqual(line.l10n_de_labor_cost_pct, 0.0)
        self.assertAlmostEqual(line.l10n_de_labor_cost_net, 0.0)
        self.assertAlmostEqual(line.l10n_de_labor_cost_tax, 0.0)
        self.assertAlmostEqual(line.l10n_de_labor_cost_gross, 0.0)

    def test_product_partial_labor(self):
        """Product with 60% labor → proportional calculation."""
        invoice = self._create_invoice(
            lines=[
                {
                    "product_id": self.product_mixed.id,
                    "quantity": 1,
                    "price_unit": 500.0,
                    "tax_ids": [Command.set(self.tax_19.ids)],
                }
            ]
        )
        line = invoice.invoice_line_ids.filtered(
            lambda l: l.display_type == "product"
        )
        self.assertAlmostEqual(line.l10n_de_labor_cost_pct, 60.0)
        self.assertAlmostEqual(line.l10n_de_labor_cost_net, 300.0, places=2)
        # Tax: 500 * 0.19 = 95, labor tax = 95 * 0.6 = 57
        self.assertAlmostEqual(line.l10n_de_labor_cost_tax, 57.0, places=2)
        self.assertAlmostEqual(line.l10n_de_labor_cost_gross, 357.0, places=2)

    def test_mixed_invoice(self):
        """Invoice with mixed lines → correct aggregation."""
        invoice = self._create_invoice(
            lines=[
                {
                    "product_id": self.product_labor.id,
                    "quantity": 1,
                    "price_unit": 1000.0,
                    "tax_ids": [Command.set(self.tax_19.ids)],
                },
                {
                    "product_id": self.product_mixed.id,
                    "quantity": 1,
                    "price_unit": 500.0,
                    "tax_ids": [Command.set(self.tax_19.ids)],
                },
                {
                    "product_id": self.product_material.id,
                    "quantity": 1,
                    "price_unit": 200.0,
                    "tax_ids": [Command.set(self.tax_19.ids)],
                },
            ]
        )
        # Labor: 1000 (100%) + 300 (60% of 500) + 0 = 1300
        self.assertAlmostEqual(invoice.l10n_de_labor_cost_net, 1300.0, places=2)
        # Tax: 190 (100% of 190) + 57 (60% of 95) + 0 = 247
        self.assertAlmostEqual(invoice.l10n_de_labor_cost_tax, 247.0, places=2)
        self.assertAlmostEqual(
            invoice.l10n_de_labor_cost_gross, 1547.0, places=2
        )

    def test_manual_override(self):
        """Manual labor cost overrides percentage."""
        invoice = self._create_invoice(
            lines=[
                {
                    "product_id": self.product_labor.id,
                    "quantity": 1,
                    "price_unit": 1000.0,
                    "tax_ids": [Command.set(self.tax_19.ids)],
                    "l10n_de_labor_cost_use_manual": True,
                    "l10n_de_labor_cost_manual": 500.0,
                }
            ]
        )
        line = invoice.invoice_line_ids.filtered(
            lambda l: l.display_type == "product"
        )
        self.assertAlmostEqual(line.l10n_de_labor_cost_net, 500.0, places=2)
        # Tax proportional: 190 * (500/1000) = 95
        self.assertAlmostEqual(line.l10n_de_labor_cost_tax, 95.0, places=2)

    def test_credit_note(self):
        """Credit note → labor amounts are positive (line-level convention)."""
        invoice = self.env["account.move"].create(
            {
                "move_type": "out_refund",
                "partner_id": self.partner_35a.id,
                "invoice_line_ids": [
                    Command.create(
                        {
                            "product_id": self.product_labor.id,
                            "quantity": 1,
                            "price_unit": 1000.0,
                            "tax_ids": [Command.set(self.tax_19.ids)],
                        }
                    )
                ],
            }
        )
        line = invoice.invoice_line_ids.filtered(
            lambda l: l.display_type == "product"
        )
        # price_subtotal/price_total are positive on lines
        self.assertGreaterEqual(line.l10n_de_labor_cost_net, 0)
        self.assertGreaterEqual(line.l10n_de_labor_cost_gross, 0)

    def test_mixed_tax_rates(self):
        """Invoice with 19% and 7% lines → correct per-line tax attribution."""
        invoice = self._create_invoice(
            lines=[
                {
                    "product_id": self.product_labor.id,
                    "quantity": 1,
                    "price_unit": 1000.0,
                    "tax_ids": [Command.set(self.tax_19.ids)],
                },
                {
                    "product_id": self.product_labor.id,
                    "quantity": 1,
                    "price_unit": 500.0,
                    "tax_ids": [Command.set(self.tax_7.ids)],
                },
            ]
        )
        lines = invoice.invoice_line_ids.filtered(
            lambda l: l.display_type == "product"
        )
        line_19 = lines.filtered(lambda l: l.price_unit == 1000.0)
        line_7 = lines.filtered(lambda l: l.price_unit == 500.0)

        # Line 19%: tax = 190, labor tax = 190
        self.assertAlmostEqual(line_19.l10n_de_labor_cost_tax, 190.0, places=2)
        # Line 7%: tax = 35, labor tax = 35
        self.assertAlmostEqual(line_7.l10n_de_labor_cost_tax, 35.0, places=2)

        # Invoice total: 1000 + 500 = 1500 net, 190 + 35 = 225 tax
        self.assertAlmostEqual(
            invoice.l10n_de_labor_cost_net, 1500.0, places=2
        )
        self.assertAlmostEqual(
            invoice.l10n_de_labor_cost_tax, 225.0, places=2
        )

    def test_toggle_off(self):
        """Toggle off → fields computed but not shown."""
        invoice = self._create_invoice(
            partner=self.partner_normal,
            lines=[
                {
                    "product_id": self.product_labor.id,
                    "quantity": 1,
                    "price_unit": 1000.0,
                    "tax_ids": [Command.set(self.tax_19.ids)],
                }
            ],
        )
        self.assertFalse(invoice.l10n_de_show_labor_cost)
        # Fields are still computed even when toggle is off
        self.assertAlmostEqual(
            invoice.l10n_de_labor_cost_net, 1000.0, places=2
        )

    def test_partner_default(self):
        """Partner flag → invoice auto-sets show_labor_cost."""
        invoice = self._create_invoice(
            partner=self.partner_35a,
            lines=[
                {
                    "product_id": self.product_material.id,
                    "quantity": 1,
                    "price_unit": 100.0,
                }
            ],
        )
        self.assertTrue(invoice.l10n_de_show_labor_cost)

        invoice2 = self._create_invoice(
            partner=self.partner_normal,
            lines=[
                {
                    "product_id": self.product_material.id,
                    "quantity": 1,
                    "price_unit": 100.0,
                }
            ],
        )
        self.assertFalse(invoice2.l10n_de_show_labor_cost)

    def test_category_default(self):
        """Category default propagates to new products."""
        categ = self.env["product.category"].create(
            {
                "name": "Test Category",
                "l10n_de_labor_cost_pct": 80.0,
            }
        )
        product = self.env["product.template"].create(
            {
                "name": "Test Product",
                "categ_id": categ.id,
            }
        )
        self.assertAlmostEqual(product.l10n_de_labor_cost_pct, 80.0)

    def test_discount_handling(self):
        """Discount already reflected in price_subtotal."""
        invoice = self._create_invoice(
            lines=[
                {
                    "product_id": self.product_labor.id,
                    "quantity": 1,
                    "price_unit": 1000.0,
                    "discount": 10.0,
                    "tax_ids": [Command.set(self.tax_19.ids)],
                }
            ]
        )
        line = invoice.invoice_line_ids.filtered(
            lambda l: l.display_type == "product"
        )
        # price_subtotal = 1000 * (1 - 0.10) = 900
        self.assertAlmostEqual(line.l10n_de_labor_cost_net, 900.0, places=2)
        # tax on 900 at 19% = 171, labor tax = 171
        self.assertAlmostEqual(line.l10n_de_labor_cost_tax, 171.0, places=2)

    def test_zero_subtotal(self):
        """Zero subtotal → no division error."""
        invoice = self._create_invoice(
            lines=[
                {
                    "product_id": self.product_labor.id,
                    "quantity": 0,
                    "price_unit": 1000.0,
                    "tax_ids": [Command.set(self.tax_19.ids)],
                }
            ]
        )
        line = invoice.invoice_line_ids.filtered(
            lambda l: l.display_type == "product"
        )
        self.assertAlmostEqual(line.l10n_de_labor_cost_net, 0.0)
        self.assertAlmostEqual(line.l10n_de_labor_cost_tax, 0.0)

    def test_line_without_product(self):
        """Line without product → percentage defaults to 0."""
        invoice = self._create_invoice(
            lines=[
                {
                    "name": "Custom service",
                    "quantity": 1,
                    "price_unit": 500.0,
                    "tax_ids": [Command.set(self.tax_19.ids)],
                }
            ]
        )
        line = invoice.invoice_line_ids.filtered(
            lambda l: l.display_type == "product"
        )
        self.assertAlmostEqual(line.l10n_de_labor_cost_pct, 0.0)
        self.assertAlmostEqual(line.l10n_de_labor_cost_net, 0.0)

    def test_percentage_constraint(self):
        """Values outside 0-100 raise ValidationError."""
        with self.assertRaises(ValidationError):
            self.env["product.category"].create(
                {
                    "name": "Invalid",
                    "l10n_de_labor_cost_pct": 150.0,
                }
            )
        with self.assertRaises(ValidationError):
            self.env["product.category"].create(
                {
                    "name": "Invalid Neg",
                    "l10n_de_labor_cost_pct": -10.0,
                }
            )
