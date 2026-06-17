# Copyright (c) 2026, ramzi and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class OperatorClient(Document):
	def validate(self):
		self.validate_unique_fields()

	def validate_unique_fields(self):
		for fieldname, label in (
			("commercial_register", "Commercial Register"),
			("tax_id", "Tax ID"),
		):
			value = (self.get(fieldname) or "").strip()
			if not value:
				continue

			duplicate = frappe.db.get_value(
				"Operator Client",
				{
					fieldname: value,
					"name": ["!=", self.name],
				},
				"name",
			)
			if duplicate:
				frappe.throw(
					_("{0} {1} already exists in Operator Client {2}").format(
						_(label), frappe.bold(value), frappe.bold(duplicate)
					),
					title=_("Duplicate {0}").format(_(label)),
				)
