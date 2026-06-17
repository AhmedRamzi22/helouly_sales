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
		{"label": _("Product Type"), "fieldname": "product_type", "fieldtype": "Link", "options": "Operator Product Type", "width": 200},
		{"label": _("Package"), "fieldname": "operator_package", "fieldtype": "Link", "options": "Operator Package", "width": 220},
		{"label": _("Total Qty"), "fieldname": "qty", "fieldtype": "Float", "width": 120},
		{"label": _("Total Amount"), "fieldname": "amount", "fieldtype": "Currency", "width": 170},
		{"label": _("Avg Rate"), "fieldname": "avg_rate", "fieldtype": "Currency", "width": 130},
	]


def get_data(filters):
	conditions = "ot.docstatus = 1 AND ot.posting_date BETWEEN %(from_date)s AND %(to_date)s"
	if filters.get("product_type"):
		conditions += " AND oi.product_type = %(product_type)s"
	if filters.get("operator_package"):
		conditions += " AND oi.operator_package = %(operator_package)s"
	if filters.get("operator"):
		conditions += " AND ot.operator = %(operator)s"

	return frappe.db.sql(
		f"""
		SELECT
			oi.product_type AS product_type,
			oi.operator_package AS operator_package,
			SUM(oi.qty) AS qty,
			SUM(oi.amount) AS amount,
			SUM(oi.amount) / NULLIF(SUM(oi.qty), 0) AS avg_rate
		FROM `tabOperator Item` oi
		INNER JOIN `tabOperator Transaction` ot ON ot.name = oi.parent
		WHERE {conditions}
		GROUP BY oi.product_type, oi.operator_package
		ORDER BY amount DESC
		""",
		filters,
		as_dict=True,
	)


def get_chart(data):
	# Re-aggregate to product_type level for the chart
	by_type = {}
	for d in data:
		by_type[d.product_type] = by_type.get(d.product_type, 0) + flt(d.amount)
	items = sorted(by_type.items(), key=lambda kv: kv[1], reverse=True)[:10]

	return {
		"data": {
			"labels": [k for k, _v in items],
			"datasets": [{"name": _("Total Amount"), "values": [v for _k, v in items]}],
		},
		"type": "bar",
	}


def get_report_summary(data):
	packages = {d.operator_package for d in data if d.operator_package}
	return [
		{"label": _("Total Amount"), "value": sum(flt(d.amount) for d in data), "datatype": "Currency", "indicator": "Green"},
		{"label": _("Total Qty"), "value": sum(flt(d.qty) for d in data), "datatype": "Float"},
		{"label": _("Distinct Packages"), "value": len(packages), "datatype": "Int"},
	]
