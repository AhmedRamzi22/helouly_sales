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
		{"label": _("Client"), "fieldname": "operator_client", "fieldtype": "Link", "options": "Operator Client", "width": 200},
		{"label": _("Territory"), "fieldname": "territory", "fieldtype": "Link", "options": "Territory", "width": 140},
		{"label": _("Market Segment"), "fieldname": "market_segment", "fieldtype": "Link", "options": "Market Segment", "width": 150},
		{"label": _("Transactions"), "fieldname": "txn_count", "fieldtype": "Int", "width": 110},
		{"label": _("Total Qty"), "fieldname": "total_qty", "fieldtype": "Float", "width": 120},
		{"label": _("Total Amount"), "fieldname": "total_amount", "fieldtype": "Currency", "width": 160},
	]


def get_data(filters):
	conditions = "ot.docstatus = 1 AND ot.posting_date BETWEEN %(from_date)s AND %(to_date)s"
	if filters.get("operator_client"):
		conditions += " AND ot.operator_client = %(operator_client)s"
	if filters.get("territory"):
		conditions += " AND oc.territory = %(territory)s"
	if filters.get("market_segment"):
		conditions += " AND oc.market_segment = %(market_segment)s"

	return frappe.db.sql(
		f"""
		SELECT
			ot.operator_client AS operator_client,
			oc.territory AS territory,
			oc.market_segment AS market_segment,
			COUNT(ot.name) AS txn_count,
			SUM(ot.total_qty) AS total_qty,
			SUM(ot.total_amount) AS total_amount
		FROM `tabOperator Transaction` ot
		LEFT JOIN `tabOperator Client` oc ON oc.name = ot.operator_client
		WHERE {conditions} AND ot.operator_client IS NOT NULL AND ot.operator_client != ''
		GROUP BY ot.operator_client, oc.territory, oc.market_segment
		ORDER BY total_amount DESC
		""",
		filters,
		as_dict=True,
	)


def get_chart(data):
	top = data[:10]
	return {
		"data": {
			"labels": [d.operator_client for d in top],
			"datasets": [{"name": _("Total Amount"), "values": [flt(d.total_amount) for d in top]}],
		},
		"type": "bar",
	}


def get_report_summary(data):
	return [
		{"label": _("Total Amount"), "value": sum(flt(d.total_amount) for d in data), "datatype": "Currency", "indicator": "Green"},
		{"label": _("Active Clients"), "value": len(data), "datatype": "Int"},
		{"label": _("Total Qty"), "value": sum(flt(d.total_qty) for d in data), "datatype": "Float"},
	]
