// Copyright (c) 2026, ramzi and contributors
// For license information, please see license.txt

frappe.query_reports["Sales by Package"] = {
	filters: [
		{
			fieldname: "from_date",
			label: __("From Date"),
			fieldtype: "Date",
			default: frappe.datetime.add_months(frappe.datetime.get_today(), -12),
			reqd: 1,
		},
		{
			fieldname: "to_date",
			label: __("To Date"),
			fieldtype: "Date",
			default: frappe.datetime.get_today(),
			reqd: 1,
		},
		{
			fieldname: "product_type",
			label: __("Product Type"),
			fieldtype: "Link",
			options: "Operator Product Type",
		},
		{
			fieldname: "operator",
			label: __("Operator"),
			fieldtype: "Link",
			options: "Operator",
		},
	],
};
