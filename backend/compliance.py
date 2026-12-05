def assess(item):
    if not item["applicable"]:
        return "not_applicable"
    if not item["material"]:
        return "not_material"
    if item["value"] is None:
        return "missing_disclosure" if item["search_confirmed"] else "not_found_needs_check"
    limit = item.get("max_allowed")
    if limit is not None and item["value"] > limit:
        return "potential_non_compliance"
    return "disclosed"
