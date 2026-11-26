---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

preciso de uma task pro time: os motoristas usam o app pra preencher o checklist pré-viagem, mas no campo sem sinal o app trava e perde tudo. quero que o checklist funcione offline e sincronize quando voltar a internet.

backend: vou criar POST /api/v2/checklists/sync, auth Bearer (o mesmo token do app), recebe um array de checklists:
{ "checklists": [ { "client_uuid": "...", "vehicle_id": 123, "answered_at": "2026-11-03T08:12:00-03:00", "answers": [ { "question_id": 9, "value": "ok" } ] } ] }
responde 200 com { "results": [ { "client_uuid": "...", "status": "created" | "duplicate" | "rejected", "error": "..." } ] }
o processamento é síncrono, max 50 checklists por request. client_uuid é pra idempotência. o endpoint antigo POST /api/v1/checklists continua existindo pros apps velhos.

no app: salvar local, mostrar quantos pendentes, tentar sync quando voltar conexão e quando abrir o app.
