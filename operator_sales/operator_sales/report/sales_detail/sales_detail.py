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
		{"label": _("Transaction"), "fieldname": "transaction", "fieldtype": "Link", "options": "Operator Transaction", "width": 130},
		{"label": _("Date"), "fieldname": "posting_date", "fieldtype": "Date", "width": 100},
		{"label": _("Operator"), "fieldname": "operator", "fieldtype": "Link", "options": "Operator", "width": 150},
		{"label": _("Client"), "fieldname": "operator_client", "fieldtype": "Link", "options": "Operator Client", "width": 150},
		{"label": _("Account Manager"), "fieldname": "account_manager", "fieldtype": "Link", "options": "Sales Partner", "width": 150},
		{"label": _("Sales Person"), "fieldname": "sales_person", "fieldtype": "Link", "options": "Sales Partner", "width": 150},
		{"label": _("Product Type"), "fieldname": "product_type", "fieldtype": "Link", "options": "Operator Product Type", "width": 150},
		{"label": _("Package"), "fieldname": "operator_package", "fieldtype": "Link", "options": "Operator Package", "width": 180},
		{"label": _("Qty"), "fieldname": "qty", "fieldtype": "Int", "width": 90},
		{"label": _("Rate"), "fieldname": "rate", "fieldtype": "Currency", "width": 120},
		{"label": _("Amount"), "fieldname": "amount", "fieldtype": "Currency", "width": 140},
	]


def get_data(filters):
	conditions = "ot.docstatus = 1 AND ot.posting_date BETWEEN %(from_date)s AND %(to_date)s"
	if filters.get("operator"):
		conditions += " AND ot.operator = %(operator)s"
	if filters.get("operator_client"):
		conditions += " AND ot.operator_client = %(operator_client)s"
	if filters.get("account_manager"):
		conditions += " AND ot.account_manager = %(account_manager)s"
	if filters.get("sales_person"):
		conditions += " AND ot.sales_person = %(sales_person)s"
	if filters.get("product_type"):
		conditions += " AND oi.product_type = %(product_type)s"

	return frappe.db.sql(
		f"""
		SELECT
			oi.parent AS transaction,
			ot.posting_date AS posting_date,
			ot.operator AS operator,
			ot.operator_client AS operator_client,
			ot.account_manager AS account_manager,
			ot.sales_person AS sales_person,
			oi.product_type AS product_type,
			oi.operator_package AS operator_package,
			oi.qty AS qty,
			oi.rate AS rate,
			oi.amount AS amount
		FROM `tabOperator Item` oi
		INNER JOIN `tabOperator Transaction` ot ON ot.name = oi.parent
		WHERE {conditions}
		ORDER BY ot.posting_date DESC, ot.name
		""",
		filters,
		as_dict=True,
	)


def get_chart(data):
	# Monthly amount trend
	by_month = {}
	for d in data:
		key = d.posting_date.strftime("%Y-%m") if d.posting_date else "—"
		by_month[key] = by_month.get(key, 0) + flt(d.amount)
	months = sorted(by_month.keys())

	return {
		"data": {
			"labels": months,
			"datasets": [{"name": _("Amount"), "values": [by_month[m] for m in months]}],
		},
		"type": "line",
	}


def get_report_summary(data):
	return [
		{"label": _("Line Items"), "value": len(data), "datatype": "Int"},
		{"label": _("Total Amount"), "value": sum(flt(d.amount) for d in data), "datatype": "Currency", "indicator": "Green"},
		{"label": _("Total Qty"), "value": sum(flt(d.qty) for d in data), "datatype": "Float"},
	]
