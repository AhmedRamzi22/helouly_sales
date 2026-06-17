# Copyright (c) 2026, ramzi and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class OperatorTransaction(Document):
	def validate(self):
		self.validate_items()
		self.calculate_totals()

	def validate_items(self):
		for row in self.items:
			if row.operator_package and not row.product_type:
				frappe.throw(
					_("Row {0}: Please select Product Type before Operator Package.").format(row.idx)
				)

			if row.operator_package and row.product_type:
				package_product_type = frappe.db.get_value(
					"Operator Package", row.operator_package, "operator_product_type"
				)
				if package_product_type != row.product_type:
					frappe.throw(
						_(
							"Row {0}: Operator Package {1} does not belong to Product Type {2}."
						).format(row.idx, row.operator_package, row.product_type)
					)

	def calculate_totals(self):
		total_qty = 0
		total_amount = 0

		for row in self.items:
			row.amount = flt(row.qty) * flt(row.rate)
			total_qty += flt(row.qty)
			total_amount += flt(row.amount)

		self.total_qty = total_qty
		self.total_amount = total_amount
