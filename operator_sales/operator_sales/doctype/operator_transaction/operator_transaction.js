// Copyright (c) 2026, ramzi and contributors
// For license information, please see license.txt

frappe.ui.form.on("Operator Transaction", {
	setup(frm) {
		frm.set_query("operator_package", "items", function (doc, cdt, cdn) {
			const row = locals[cdt][cdn];
			return {
				filters: {
					operator_product_type: row.product_type,
				},
			};
		});
	},
	validate(frm) {
		calculate_totals(frm);
	},
});

frappe.ui.form.on("Operator Item", {
	product_type(frm, cdt, cdn) {
		// Clear the package when product type changes so it must match the new filter
		frappe.model.set_value(cdt, cdn, "operator_package", null);
	},
	operator_package(frm, cdt, cdn) {
		const row = locals[cdt][cdn];
		// Product Type must be chosen before selecting a package
		if (row.operator_package && !row.product_type) {
			frappe.model.set_value(cdt, cdn, "operator_package", null);
			frappe.msgprint(__("Please select Product Type before Operator Package."));
		}
	},
	qty(frm, cdt, cdn) {
		calculate_amount(frm, cdt, cdn);
	},
	rate(frm, cdt, cdn) {
		calculate_amount(frm, cdt, cdn);
	},
	items_remove(frm) {
		calculate_totals(frm);
	},
});

function calculate_amount(frm, cdt, cdn) {
	const row = locals[cdt][cdn];
	frappe.model.set_value(cdt, cdn, "amount", flt(row.qty) * flt(row.rate));
	calculate_totals(frm);
}

function calculate_totals(frm) {
	let total_qty = 0;
	let total_amount = 0;

	(frm.doc.items || []).forEach((row) => {
		row.amount = flt(row.qty) * flt(row.rate);
		total_qty += flt(row.qty);
		total_amount += flt(row.amount);
	});

	frm.set_value("total_qty", total_qty);
	frm.set_value("total_amount", total_amount);
}
