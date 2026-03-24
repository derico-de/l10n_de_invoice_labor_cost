===================================================
Germany - Invoice Labor Cost Disclosure (§35a EStG)
===================================================

.. |badge1| image:: https://img.shields.io/badge/maturity-Beta-yellow.png
    :target: https://odoo-community.org/page/development-status
    :alt: Beta
.. |badge2| image:: https://img.shields.io/badge/licence-AGPL--3-blue.png
    :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
    :alt: License: AGPL-3
.. |badge3| image:: https://img.shields.io/badge/github-OCA%2Fl10n--germany-lightgray.png?logo=github
    :target: https://github.com/OCA/l10n-germany/tree/18.0/l10n_de_invoice_labor_cost
    :alt: OCA/l10n-germany

|badge1| |badge2| |badge3|

This module allows separate disclosure of labor costs (Lohnkosten) on invoices
as required by §35a EStG (Einkommensteuergesetz) for German tax purposes.

In Germany, private customers can deduct 20% of labor costs (up to 1.200 EUR/year)
for Handwerkerleistungen (craft/trade services) and haushaltsnahe Dienstleistungen
(household-related services) directly from their income tax liability. For this
deduction to be recognized by the Finanzamt, invoices **must** separately disclose
the contained labor cost amount including the VAT portion attributable to labor.

A typical required note on the invoice looks like:

    *Im Rechnungsbetrag von 1.500,00 EUR sind 900,00 EUR Lohnkosten enthalten.*
    *Darin enthaltene Arbeitskosten (netto): 756,30 EUR*
    *Darin enthaltene Umsatzsteuer: 143,70 EUR*

**Table of contents**

.. contents::
   :local:

Configuration
=============

Product Category Configuration
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Set a default labor cost percentage for entire product categories:

* Go to *Inventory > Configuration > Product Categories*
* Set the **Labor Cost Percentage Default** field (0-100%)
* All new products in this category will inherit this percentage

Product Configuration
~~~~~~~~~~~~~~~~~~~~~

Set or override the labor cost percentage on individual products:

* Go to the product form
* Under *General Information*, find the **§35a Labor Cost** group
* Set the **Labor Cost Percentage** field (0-100%)

Partner Configuration
~~~~~~~~~~~~~~~~~~~~~

Flag partners who should receive §35a labor cost disclosure by default:

* Go to the partner form > *Accounting* tab
* Enable **§35a Labor Cost Disclosure**
* New invoices for this partner will automatically have the disclosure enabled

Usage
=====

* Create a customer invoice with products that have labor cost percentages configured
* The **§35a Labor Cost Disclosure** toggle in the *Other Info* tab controls whether
  the disclosure appears on the PDF
* Optionally enable the labor cost columns on invoice lines (via column chooser)
  to see per-line labor cost breakdown
* For lines with non-standard labor/material split, enable **Manual Labor Cost**
  on the line and enter a fixed amount
* The PDF invoice will show a bordered §35a note with the labor cost breakdown
  after the totals section

Known issues / Roadmap
======================

* Annual summary report for customers (Jahresbescheinigung §35a)
* Integration with XRechnung / Factur-X for structured e-invoice XML
* Configurable §35a note text template
* Batch update tool to retroactively set labor percentages on existing products

Bug Tracker
===========

Bugs are tracked on `GitHub Issues <https://github.com/OCA/l10n-germany/issues>`_.
In case of trouble, please check there if your issue has already been reported.
If you spotted it first, help us to smash it by providing a detailed and welcomed
`feedback <https://github.com/OCA/l10n-germany/issues/new>`_.

Credits
=======

Authors
~~~~~~~

* Derico

Contributors
~~~~~~~~~~~~

* Maik Derstappen <md@derico.de> (https://derico.de)

Maintainers
~~~~~~~~~~~

This module is maintained by the OCA.

.. image:: https://odoo-community.org/logo.png
   :alt: Odoo Community Association
   :target: https://odoo-community.org

OCA, or the Odoo Community Association, is a nonprofit organization whose
mission is to support the collaborative development of Odoo features and
promote its widespread use.

This module is part of the `OCA/l10n-germany <https://github.com/OCA/l10n-germany/tree/18.0/l10n_de_invoice_labor_cost>`_ project on GitHub.

You are welcome to contribute. To learn how please visit https://odoo-community.org/page/Contribute.
