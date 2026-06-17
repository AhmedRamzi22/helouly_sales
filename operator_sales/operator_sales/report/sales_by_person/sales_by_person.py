# Copyright (c) 2026, ramzi and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import flt


def execute(filters=None):
	filters = frappe._dict(filters or {})

	columns = get_columns()
	data = get_data(filters)
	chart = get_chart(data)
	report_summary = get_report_summary(data)

	return columns, data, None, chart, report_summary


def get_columns():
	return [
		{"label": _("Person"), "fieldname": "person", "fieldtype": "Link", "options": "Sales Partner", "width": 200},
		{"label": _("Direct Amount"), "fieldname": "direct_amount", "fieldtype": "Currency", "width": 150},
		{"label": _("Direct Qty"), "fieldname": "direct_qty", "fieldtype": "Float", "width": 110},
		{"label": _("Direct Txns"), "fieldname": "direct_count", "fieldtype": "Int", "width": 100},
		{"label": _("Indirect Amount"), "fieldname": "indirect_amount", "fieldtype": "Currency", "width": 150},
		{"label": _("Indirect Qty"), "fieldname": "indirect_qty", "fieldtype": "Float", "width": 110},
		{"label": _("Indirect Txns"), "fieldname": "indirect_count", "fieldtype": "Int", "width": 100},
		{"label": _("Total Amount"), "fieldname": "total_amount", "fieldtype": "Currency", "width": 160},
		{"label": _("Total Qty"), "fieldname": "total_qty", "fieldtype": "Float", "width": 110},
	]


def get_conditions(filters):
	conditions = "ot.docstatus = 1 AND ot.posting_date BETWEEN %(from_date)s AND %(to_date)s"
	return conditions


def get_data(filters):
	conditions = get_conditions(filters)

	# Direct: the person is the sales_person (they closed the deal themselves)
	direct_rows = frappe.db.sql(
		f"""
		SELECT
			ot.sales_person AS person,
			SUM(ot.total_amount) AS amount,
			SUM(ot.total_qty) AS qty,
			COUNT(ot.name) AS cnt
		FROM `tabOperator Transaction` ot
		WHERE {conditions} AND ot.sales_person IS NOT NULL AND ot.sales_person != ''
		GROUP BY ot.sales_person
		""",
		filters,
		as_dict=True,
	)

	# Indirect: the person is the account_manager over a sale closed by someone else
	indirect_rows = frappe.db.sql(
		f"""
		SELECT
			ot.account_manager AS person,
			SUM(ot.total_amount) AS amount,
			SUM(ot.total_qty) AS qty,
			COUNT(ot.name) AS cnt
		FROM `tabOperator Transaction` ot
		WHERE {conditions}
			AND ot.account_manager IS NOT NULL AND ot.account_manager != ''
			AND ot.account_manager != ot.sales_person
		GROUP BY ot.account_manager
		""",
		filters,
		as_dict=True,
	)

	agg = {}

	def row(person):
		return agg.setdefault(
			person,
			{
				"person": person,
				"direct_amount": 0.0,
				"direct_qty": 0.0,
				"direct_count": 0,
				"indirect_amount": 0.0,
				"indirect_qty": 0.0,
				"indirect_count": 0,
				"total_amount": 0.0,
				"total_qty": 0.0,
			},
		)

	for r in direct_rows:
		d = row(r.person)
		d["direct_amount"] = flt(r.amount)
		d["direct_qty"] = flt(r.qty)
		d["direct_count"] = int(r.cnt or 0)

	for r in indirect_rows:
		d = row(r.person)
		d["indirect_amount"] = flt(r.amount)
		d["indirect_qty"] = flt(r.qty)
		d["indirect_count"] = int(r.cnt or 0)

	for d in agg.values():
		d["total_amount"] = d["direct_amount"] + d["indirect_amount"]
		d["total_qty"] = d["direct_qty"] + d["indirect_qty"]

	data = list(agg.values())

	if filters.get("person"):
		data = [d for d in data if d["person"] == filters.person]

	data.sort(key=lambda d: d["total_amount"], reverse=True)
	return data


def get_chart(data):
	top = data[:10]
	labels = [d["person"] for d in top]
	return {
		"data": {
			"labels": labels,
			"datasets": [
				{"name": _("Direct"), "values": [d["direct_amount"] for d in top]},
				{"name": _("Indirect"), "values": [d["indirect_amount"] for d in top]},
			],
		},
		"type": "bar",
		"barOptions": {"stacked": 1},
	}


def get_report_summary(data):
	# Revenue counts each transaction once (every txn has exactly one sales_person),
	# so the direct totals are the true revenue. Indirect is an attribution overlay.
	revenue = sum(d["direct_amount"] for d in data)
	indirect = sum(d["indirect_amount"] for d in data)

	return [
		{"label": _("Revenue (by Sales Person)"), "value": revenue, "datatype": "Currency", "indicator": "Green"},
		{"label": _("Indirect Attributed"), "value": indirect, "datatype": "Currency", "indicator": "Blue"},
		{"label": _("People"), "value": len(data), "datatype": "Int"},
	]
