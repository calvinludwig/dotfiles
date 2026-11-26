---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

turn this into a ClickUp task, it's from the support channel:

"hey, client Transportes Rio Doce says the fuel report export (the excel one) shows every refuel twice when they pick more than one vehicle in the filter. one vehicle works fine. started after last thursday's deploy I think. they need it for month close on friday"

I'm pretty sure it's the join with vehicle_groups we added in the FuelReport Livewire component, a vehicle in 2 groups gets duplicated. haven't checked.
