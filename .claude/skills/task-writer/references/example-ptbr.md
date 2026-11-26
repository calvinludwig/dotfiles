# Calibration example

A real size S mobile task, about 630 words, which is about as long as a task should get. Its first version had 1,500 words and the same content: the "no fix, don't adjust" rule appeared four times (how-to, acceptance criteria, edge cases, QA), the 30 s rule four times, QA repeated the acceptance criteria, and Dependencies repeated the manual path. Use it to judge length and density, not as a template for other kinds of task.

---

## [Mobile] Ajustar data e hora do tablet pela hora GNSS do modem IoSat (CC200A)

**Tipo:** Feature · **Tamanho:** S, um comando AT + parse da RMC (vira M se o `+QGNSS` não solicitado complicar o sender)

### Contexto
No modo Guardian (IoSat IDP), a hora do tablet nunca é ajustada. O ajuste só roda com contador do terminal, e no Guardian a fonte é sempre `gpio` (`counter_source_provider.dart:28`). Com o relógio errado, contadores, histórico e comandos ficam com a data errada.

O CC200A não tem comando de relógio (`+CCLK`, `+QLTS`). A hora vem do GNSS do modem: `AT+QGNSS=60,30,"RMC"` (manual §4.1.31) responde `+QGNSS: <frase RMC>` e `OK`. Na RMC, o campo 1 é a hora UTC (`hhmmss.sss`), o campo 2 é o status (`A` válida, `V` sem fix) e o campo 9 é a data (`ddmmyy`).

### Primeiro passo: validar no aparelho
O manual não confirma três coisas: se a linha traz a data (o único exemplo, em `iosat_command_sender_test.dart:234`, está cortado depois do status), se o modem repete a linha sozinho a cada 30 s e quanto o comando demora para responder (o sender espera 5 s). Adicionar um card "GNSS (AT+QGNSS)" em `iosat_debug_page.dart` que envia o comando e mostra as linhas brutas. Rodar num aparelho com fix e colar uma linha real aqui. **Se a linha não trouxer data e hora, parar e avisar o lead.**

### Escopo
**Inclui:** o card de debug, o envio do `AT+QGNSS` ao conectar, o ajuste da hora do sistema (Android e Windows) a cada `+QGNSS:` válida e a troca de `changeTime(Counter)` por `changeTime(DateTime)`.
**Fora do escopo:** fuso horário, hora do GPS do tablet, posição GNSS do modem, outros modos de comunicação.

### Critérios de aceite
- [ ] Uma linha `+QGNSS` real foi colada na task, e está confirmado se o modem a repete sozinho.
- [ ] Ao conectar em modo Guardian, e ao reconectar a porta, o app envia `AT+QGNSS=60,30,"RMC"`. Se o modem não repetir a linha, o app reenvia no `refresh` de 30 s.
- [ ] Toda `+QGNSS:` com RMC de status `A` (talker `$..RMC`) ajusta a hora pela data e hora da própria frase, tanto como resposta quanto quando chega sozinha.
- [ ] Com status `V` ou com a frase vazia, cortada ou malformada, a hora não muda e nenhuma exceção sobe.
- [ ] As regras do `SystemTimeService` continuam: só ajusta se a diferença for maior que 30 s, e no máximo uma vez a cada 30 s.
- [ ] Se o `AT+QGNSS` der `ERROR` ou timeout, fica só um log. A fila de envio e a leitura de mensagens seguem normalmente.
- [ ] Uma `+QGNSS:` que chega no meio de outro comando, e o `OK` depois dela, não viram resposta desse comando.
- [ ] Fora do Guardian, o ajuste pelo contador do terminal funciona como hoje.

### Notas técnicas
- Comando no `IosatAtCommandBuilder`, como `querySignal`. Parse no `IosatAtResponseParser`, como `_qscnPattern`.
- `IosatCommandSender._afterUnsolicitedInfoLine` já reconhece `+QGNSS:` e descarta a linha. Expor num stream, como `_signalController`.
- Enviar no `IosatConnectionStateHandler`, onde está o `pollTick`.
- Montar com `DateTime.utc(...)` para não aplicar o fuso duas vezes. Ajustar `CounterController.onCounterReceived` e o fake `test/services/system_time_service.dart`.
- Não usar o `<timestamp>` do `AT+QEVNT`: é a hora do último evento, não a atual.
- Só os flavors `vt7`, `vt7Pro` e `aosp` têm a permissão `SET_TIME`. No `dev`, o ajuste falha e vai para o log, o que é aceitável.
- Manual: `docs/iosat/Quectel_CC200A-LB_AT_Commands_Manual_V1.0.0_Preliminary_20231108.pdf`, no repositório smartfleet-web.

### Definição de pronto
Testes unitários do parse (com a linha real), do stream no sender (o teste de `iosat_command_sender_test.dart:234` continua verde), do envio ao conectar e do `changeTime(DateTime)`. QA num VT7 com visão do céu e no Windows: com o relógio adiantado 10 min, a hora é corrigida em até cerca de 30 s depois do fix. Com 10 s de diferença, não muda.
