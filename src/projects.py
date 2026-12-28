"""Connect local estimate questions to cleared project photographs.
The examples illustrate types of jobs. They do not assign a job to a city.
"""
# Photo stem, preview width/height, original width/height, heading, copy, related service.
examples = {
    "tree-removal": ("roof", 540,405,1200,900,
        "How do you remove a tree beside a roof?",
        "A trunk beside a porch leaves little room for branches to fall. Show Robert the roof, the trunk and the available ground space in one photo taken from a safe distance. Ask whether branches will need to be lowered in sections.",
        "#request", "Request a tree removal estimate"),
    "tree-trimming": ("canopy", 540,405,1200,900,
        "Can I keep the shade and clear the fence?",
        "The project photo shows bare upper limbs before and after pruning. When you request an estimate, point out where you want clearance and which part of the yard you want shaded. That gives Robert a specific goal to assess.",
        "#request", "Request a pruning estimate"),
    "stump-grinding": ("evergreen", 320,426,668,890,
        "Can a grinder reach a raised bed?",
        "A retaining wall or step can limit access even when the gate is wide. Show Robert the height of the bed and the narrowest turn along the path. Mention nearby irrigation and whether you plan to replant.",
        "/tree-removal/", "Plan removal and grinding together"),
    "emergency-tree-service": ("gate-before", 320,240,890,668,
        "What if a fallen tree blocks the gate?",
        "Use a different exit if you can do so safely. Stay away from the trunk, branches and wires. Call 911 for immediate danger. When you call Robert, give the nearest cross streets and say which entrances are blocked. No photo is needed.",
        "tel:+15053010830", "Call Robert at 505-301-0830"),
    "albuquerque": ("sideyard", 540,378,1200,840,
        "How do you remove a tree from a narrow side yard?",
        "For a tree between a stucco wall and a fence, describe the route to the street. A photo of the gate and the nearest corner helps Robert plan how to carry wood out without crossing a neighbor’s lot.",
        "/tree-removal/", "Get a tree removal estimate"),
    "rio-rancho": ("fence", 540,405,1200,900,
        "How do you clear brush along a fence?",
        "Branches can collect between fences after high winds. For debris lying safely on the ground, describe which side you can access and how far it is to the driveway. Ask for a separate price if you also need standing branches trimmed.",
        "/yard-cleanup/", "Plan brush and debris pickup"),
    "service-area": ("hillside", 540,719,668,890,
        "Can equipment reach a hillside lot?",
        "In the East Mountains, a steep gravel approach can affect equipment access. Mention the driveway grade, any tight turns and where a truck can turn around. Ask Robert to confirm travel and availability for your location.",
        "/tree-trimming/", "Plan a trimming visit"),
}
