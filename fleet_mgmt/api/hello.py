import frappe


@frappe.whitelist(allow_guest=True)
def hello(name: str = "World"):
	"""Return a greeting message."""
	return f"Hello, {name}!"
