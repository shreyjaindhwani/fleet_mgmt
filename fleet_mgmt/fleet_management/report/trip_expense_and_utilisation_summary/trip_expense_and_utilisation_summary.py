# Copyright (c) 2026, test and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = get_columns()
	data, expense_totals = get_data(filters)
	chart = get_chart(expense_totals)
	return columns, data, None, chart


def get_columns():
	return [
		{
			"fieldname": "trip",
			"label": _("Trip ID"),
			"fieldtype": "Link",
			"options": "Trip",
			"width": 150,
		},
		{
			"fieldname": "vehicle",
			"label": _("Vehicle"),
			"fieldtype": "Link",
			"options": "Vehicle",
			"width": 140,
		},
		{
			"fieldname": "planned_start",
			"label": _("Planned Start"),
			"fieldtype": "Datetime",
			"width": 150,
		},
		{
			"fieldname": "status",
			"label": _("Status"),
			"fieldtype": "Data",
			"width": 130,
		},
		{
			"fieldname": "distance_travelled",
			"label": _("Distance (km)"),
			"fieldtype": "Float",
			"width": 115,
		},
		{
			"fieldname": "fuel",
			"label": _("Fuel"),
			"fieldtype": "Currency",
			"width": 105,
		},
		{
			"fieldname": "toll",
			"label": _("Toll"),
			"fieldtype": "Currency",
			"width": 100,
		},
		{
			"fieldname": "parking",
			"label": _("Parking"),
			"fieldtype": "Currency",
			"width": 100,
		},
		{
			"fieldname": "other",
			"label": _("Other"),
			"fieldtype": "Currency",
			"width": 100,
		},
		{
			"fieldname": "total_expense",
			"label": _("Total Expense"),
			"fieldtype": "Currency",
			"width": 125,
		},
	]


def get_data(filters):
	trip_filters = {"status": ["!=", "Cancelled"]}
	if filters.get("vehicle"):
		trip_filters["vehicle"] = filters.vehicle
	if filters.get("from_date") and filters.get("to_date"):
		trip_filters["planned_start"] = ["between", [filters.from_date, f"{filters.to_date} 23:59:59"]]
	elif filters.get("from_date"):
		trip_filters["planned_start"] = [">=", filters.from_date]
	elif filters.get("to_date"):
		trip_filters["planned_start"] = ["<=", f"{filters.to_date} 23:59:59"]

	trips = frappe.get_list(
		"Trip",
		filters=trip_filters,
		fields=["name", "vehicle", "planned_start", "status", "distance_travelled"],
		order_by="planned_start desc",
	)

	trip_names = [t.name for t in trips]
	expenses_by_trip = {}
	expense_totals = {"Fuel": 0.0, "Toll": 0.0, "Parking": 0.0, "Other": 0.0}

	if trip_names:
		exp_filters = {"parent": ["in", trip_names], "parenttype": "Trip"}
		if filters.get("expense_type"):
			exp_filters["expense_type"] = filters.expense_type

		expenses = frappe.get_all(
			"Trip Expense",
			filters=exp_filters,
			fields=["parent", "expense_type", "amount"],
		)
		for exp in expenses:
			bucket = expenses_by_trip.setdefault(
				exp.parent, {"Fuel": 0.0, "Toll": 0.0, "Parking": 0.0, "Other": 0.0}
			)
			etype = exp.expense_type if exp.expense_type in bucket else "Other"
			amt = float(exp.amount or 0)
			bucket[etype] += amt
			expense_totals[etype] += amt

	data = []
	for t in trips:
		exp = expenses_by_trip.get(t.name, {"Fuel": 0.0, "Toll": 0.0, "Parking": 0.0, "Other": 0.0})
		total = exp["Fuel"] + exp["Toll"] + exp["Parking"] + exp["Other"]
		if filters.get("expense_type") and total == 0:
			continue
		data.append(
			{
				"trip": t.name,
				"vehicle": t.vehicle,
				"planned_start": t.planned_start,
				"status": t.status,
				"distance_travelled": float(t.distance_travelled or 0),
				"fuel": exp["Fuel"],
				"toll": exp["Toll"],
				"parking": exp["Parking"],
				"other": exp["Other"],
				"total_expense": total,
			}
		)

	return data, expense_totals


def get_chart(expense_totals):
	return {
		"data": {
			"labels": ["Fuel", "Toll", "Parking", "Other"],
			"datasets": [
				{
					"name": _("Expenses"),
					"values": [
						expense_totals["Fuel"],
						expense_totals["Toll"],
						expense_totals["Parking"],
						expense_totals["Other"],
					],
				}
			],
		},
		"type": "bar",
		"colors": ["#2563eb"],
	}
