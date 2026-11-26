---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Our PM wrote this for the next sprint. Can you rewrite it so the devs can actually pick it up?

---
**Maintenance reminders**
Author: Rafael (Product)

Fleet managers keep missing preventive maintenance because they only see it on the web portal. We want drivers to get a push notification in the app when their vehicle's maintenance is due, so they can warn the manager.

- Notification goes out 3 days before the due date.
- Tapping it opens the vehicle's maintenance screen in the app.
- Managers can turn reminders off per vehicle in the web portal (Vehicle settings page).
- Only for clients on the Premium plan.
- See mockup: https://figma.com/file/abc123/maintenance-reminders (shows the notification 7 days before).

Backend can use a nightly job to check due dates and send via Firebase, we already have FCM for the alerts feature.
Deadline: end of November, Boa Vista asked for it.
