// Copyright (c) 2026, ramzi and contributors
// For license information, please see license.txt

frappe.query_reports["Sales Detail"] = {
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
			fieldname: "operator",
			label: __("Operator"),
			fieldtype: "Link",
			options: "Operator",
		},
		{
			fieldname: "operator_client",
			label: __("Operator Client"),
			fieldtype: "Link",
			options: "Operator Client",
		},
		{
			fieldname: "account_manager",
			label: __("Account Manager"),
			fieldtype: "Link",
			options: "Sales Partner",
		},
		{
			fieldname: "sales_person",
			label: __("Sales Person"),
			fieldtype: "Link",
			options: "Sales Partner",
		},
		{
			fieldname: "product_type",
			label: __("Product Type"),
			fieldtype: "Link",
			options: "Operator Product Type",
		},
	],
};
