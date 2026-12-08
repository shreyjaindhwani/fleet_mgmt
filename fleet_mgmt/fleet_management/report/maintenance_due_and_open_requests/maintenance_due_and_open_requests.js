// Copyright (c) 2026, test and contributors
// For license information, please see license.txt

frappe.query_reports["Maintenance Due and Open Requests"] = {
	filters: [
		{
			fieldname: "vehicle",
			label: __("Vehicle"),
			fieldtype: "Link",
			options: "Vehicle",
		},
		{
			fieldname: "status",
			label: __("Request Status"),
			fieldtype: "Select",
			options: "\nOpen\nIn Progress\nCompleted\nCancelled",
		},
		{
			fieldname: "priority",
			label: __("Priority"),
			fieldtype: "Select",
			options: "\nLow\nMedium\nHigh\nCritical",
		},
	],
};
