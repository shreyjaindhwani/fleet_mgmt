# Copyright (c) 2026, test and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = get_columns()
	data = get_data(filters)
	return columns, data


def get_columns():
	return [
		{
			"fieldname": "name",
			"label": _("Request ID"),
			"fieldtype": "Link",
			"options": "Maintenance Request",
			"width": 155,
		},
		{
			"fieldname": "vehicle",
			"label": _("Vehicle"),
			"fieldtype": "Link",
			"options": "Vehicle",
			"width": 140,
		},
		{
			"fieldname": "vehicle_status",
			"label": _("Vehicle Status"),
			"fieldtype": "Data",
			"width": 120,
		},
		{
			"fieldname": "issue_type",
			"label": _("Issue Type"),
			"fieldtype": "Data",
			"width": 135,
		},
		{
			"fieldname": "priority",
			"label": _("Priority"),
			"fieldtype": "Data",
			"width": 95,
		},
		{
			"fieldname": "status",
			"label": _("Request Status"),
			"fieldtype": "Data",
			"width": 120,
		},
		{
			"fieldname": "odometer_reading",
			"label": _("Odometer (km)"),
			"fieldtype": "Float",
			"width": 115,
		},
		{
			"fieldname": "service_date",
			"label": _("Service Date"),
			"fieldtype": "Date",
			"width": 110,
		},
		{
			"fieldname": "next_service_due_date",
			"label": _("Next Service Due"),
			"fieldtype": "Date",
			"width": 125,
		},
		{
			"fieldname": "cost",
			"label": _("Cost"),
			"fieldtype": "Currency",
			"width": 110,
		},
	]


def get_data(filters):
	req_filters = {}
	if filters.get("vehicle"):
		req_filters["vehicle"] = filters.vehicle
	if filters.get("status"):
		req_filters["status"] = filters.status
	if filters.get("priority"):
		req_filters["priority"] = filters.priority

	requests = frappe.get_list(
		"Maintenance Request",
		filters=req_filters,
		fields=[
			"name",
			"vehicle",
			"issue_type",
			"priority",
			"status",
			"odometer_reading",
			"service_date",
			"cost",
		],
		order_by="reported_on desc",
	)

	vehicle_names = list({r.vehicle for r in requests if r.vehicle})
	vehicle_map = {}
	if vehicle_names:
		vehicles = frappe.get_all(
			"Vehicle",
			filters={"name": ["in", vehicle_names]},
			fields=["name", "status", "next_service_due_date"],
		)
		vehicle_map = {v.name: v for v in vehicles}

	data = []
	for req in requests:
		veh = vehicle_map.get(req.vehicle, {})
		data.append(
			{
				"name": req.name,
				"vehicle": req.vehicle,
				"vehicle_status": veh.get("status", ""),
				"issue_type": req.issue_type,
				"priority": req.priority,
				"status": req.status,
				"odometer_reading": float(req.odometer_reading or 0),
				"service_date": req.service_date,
				"next_service_due_date": veh.get("next_service_due_date"),
				"cost": float(req.cost or 0),
			}
		)

	return data
