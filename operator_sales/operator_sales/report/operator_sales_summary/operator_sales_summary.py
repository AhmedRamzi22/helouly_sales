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
		{"label": _("Operator"), "fieldname": "operator", "fieldtype": "Link", "options": "Operator", "width": 220},
		{"label": _("Transactions"), "fieldname": "txn_count", "fieldtype": "Int", "width": 120},
		{"label": _("Total Qty"), "fieldname": "total_qty", "fieldtype": "Float", "width": 130},
		{"label": _("Total Amount"), "fieldname": "total_amount", "fieldtype": "Currency", "width": 170},
	]


def get_data(filters):
	conditions = "ot.docstatus = 1 AND ot.posting_date BETWEEN %(from_date)s AND %(to_date)s"
	if filters.get("operator"):
		conditions += " AND ot.operator = %(operator)s"

	return frappe.db.sql(
		f"""
		SELECT
			ot.operator AS operator,
			COUNT(ot.name) AS txn_count,
			SUM(ot.total_qty) AS total_qty,
			SUM(ot.total_amount) AS total_amount
		FROM `tabOperator Transaction` ot
		WHERE {conditions} AND ot.operator IS NOT NULL AND ot.operator != ''
		GROUP BY ot.operator
		ORDER BY total_amount DESC
		""",
		filters,
		as_dict=True,
	)


def get_chart(data):
	top = data[:10]
	return {
		"data": {
			"labels": [d.operator for d in top],
			"datasets": [{"name": _("Total Amount"), "values": [flt(d.total_amount) for d in top]}],
		},
		"type": "donut",
	}


def get_report_summary(data):
	return [
		{"label": _("Total Amount"), "value": sum(flt(d.total_amount) for d in data), "datatype": "Currency", "indicator": "Green"},
		{"label": _("Total Qty"), "value": sum(flt(d.total_qty) for d in data), "datatype": "Float"},
		{"label": _("Operators"), "value": len(data), "datatype": "Int"},
	]
