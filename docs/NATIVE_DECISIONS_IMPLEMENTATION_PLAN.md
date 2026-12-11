# AI-DLC közös specialistadelegálás – megvalósítási terv

**Állapot, 2026-12-11.** A jóváhagyott közös dispatch megvalósult; a calculator élő próba emberi tervjóváhagyással, delegált implementációval és független review-val lezárult. A ténylegesen kipróbált szerepek, költség és korlátok az [integrációs eredményben](../integrations/aidlc-crew/README.md#calculator-worker-pilot-2026-12-11) szerepelnek. Az alábbi szöveg az eredeti tervet és kiinduló állapotát őrzi.

## Kiinduló állapot és bizonyíték

- A használt környezet Crew **0.13.0**, Studio **2.0.1**, csomagolt AI-DLC **2.11.3**; a futtató launcher a `.runtime/kirocrew-venv` környezetre mutat. A 0.14.3-as külön venv nem az aktív launcher célja. Verziók és telepítési eljárás: [`integrations/aidlc-crew/README.md`](../integrations/aidlc-crew/README.md).
- A Crew név szerinti, modellpin nélküli workerjeit a verziózott [`crew.patch`](../integrations/aidlc-crew/crew.patch) a Crew natív `model_route_derive` útvonalára engedi. A routing Haiku 5.5 / Sonnet 5.5 / Opus 5.5 kategóriapinek a helyi konfiguráció részei; a Jev által választott és a KAS által ténylegesen kiszolgált modellt külön kell igazolni. A router- és PostToolUse-regressziós futás eredményét, korlátait és a korábbi élő próbát az [`integrációs napló`](../integrations/aidlc-crew/README.md) és a [`reviewer-pilot bizonyíték`](../integrations/aidlc-crew/LIVE_REVIEWER_FIXES.md) rögzíti.
- A `domain-design` reviewer már a Crew `spawn_run` eszközével futott, a visszaérkező review-val eljutott az emberi jóváhagyási kapuig. A pilotban Jev `complex` besorolást adott, de a kiválasztott, ténylegesen szolgált modell nem bizonyított. A worker completionje tévesen `HUMAN_TURN` eredetet kapott; ezt a pilot nem tekintette elfogadható bizonyítéknak.
- A [`studio-2.0.1.patch`](../integrations/aidlc-crew/studio-2.0.1.patch) meglévő review-kéréshez kötött run-foglalást, Crew run ID egyeztetést, strukturált completion-ellenőrzést és egyszeri verdict-átadást tartalmaz. Ezt kell általánosítani, nem új delegálási vagy jóváhagyási rendszert építeni.
- A pinned patch-ek offline regressziós eredményei, a patch-sorrend és a friss környezetben még nem igazolt telepítési lépések a [`telepítési jegyzőkönyvben`](../integrations/aidlc-crew/README.md#evidence-and-limits) vannak. Ezek nem bizonyítják a következő, több specialistás élő futást.

## Tervezett működés

Az AI-DLC marad a workflow, a szerepkiosztás, a brief, a projektjogosultságok és a jóváhagyási kapuk gazdája. Amikor a meglévő AI-DLC stage/protokoll egy specialistát delegálásra jelöl ki, az orchestrator a Crew `@kirocrew-core/spawn_run` eszközét használja. A `model` és `backend` mezőt elhagyja, így a már beállított natív Jev-modellválasztás érvényesül. A Crew admission receiptjéből kapott run ID-t a meglévő Studio session- és auditkötéshez kell kapcsolni. A Crew strukturált, sikeres completionje után az AI-DLC a saját stage/protokoll-szabályai szerint olvassa és értékeli az eredményt, majd ugyanazon a workflow-n és a meglévő emberi kapun folytatja.

Az `inline` munkát továbbra is az orchestrator végezze. A protokollok határozzák meg a specialisták sorrendjét és artefaktumait; az általánosítás csak a worker indítását, azonosítását és eredmény-visszaadását közösíti. Wave/swarm párhuzamosság, effortválasztás és backendenkénti routing nincs a tervben.

## 1. Megbízható üzeneteredet és HUMAN_TURN javítása

**Cél:** a worker gépi completionje ne számítson emberi üzenetnek, de egy valódi emberi válasz továbbra is hitelesen teljesíthesse a meglévő jóváhagyási feltételeket.

1. A Crew 0.13.0 turn/queue útvonalán kell azonosítani azt a már rendelkezésre álló, belső eredetjelölést, amely megkülönbözteti a dashboard emberi küldését a `subagent` completiontől. A vizsgálandó forrás a `dashboard/chat_turn/queue_drain.py`, `dashboard/chat_turn/turn_locals.py`, `dashboard/chat_turn/turn_spec_hooks.py` és a hook-payloadot összeállító `hook_runtime/script_hooks.py`. Az eredet a Crew által ellenőrzött turn-adatból származzon; a hívó által küldhető `_meta` mező önmagában nem hiteles forrás.
2. A lehető legkisebb Crew-patch adja tovább ezt az eredetet a Studio által használt prompt-hook payloadban. A meglévő `HUMAN_TURN_META_KEY`, hook-végrehajtás és turn-kezelés maradjon meg. Worker completion, host notice és más automatikus folytatás legyen nem emberi eredetű; hiányzó/ismeretlen eredet ne emelhető emberi döntéssé.
3. Az AI-DLC Studio adapterben (`payload/aidlc-kiro/.kiro/hooks/aidlc-kiro-adapter.ts`, a verziózott Studio patchben) csak az ellenőrzött emberi eredet rögzítsen `HUMAN_TURN`-t. Automatikus esemény a meglévő nem emberi `HOST_TURN`/eredetkezelési ágon maradjon, és ne kapjon emberi döntési jogosultságot. A jóváhagyási token, stage guard, audit, írhatósági határ és `review --verdict` ellenőrzések nem lazíthatók.

**Elfogadás:** a worker completion után nincs új `HUMAN_TURN`; egy valódi, sessionhöz kötött emberi válasz továbbra is a meglévő approval kapun halad át; hamisított vagy hiányzó eredetjelölés nem ad emberi jogosultságot.

## 2. A reviewer-dispatch közös specialistadelegálássá bővítése

1. **A meglévő AI-DLC topológia marad a döntési forrás.** Kövesd végig a `directive` / stage protocol mezőit (`lead_agent`, `support_agents`, `mode`, pipeline-kapcsolatok és kész állapotok). Csak a normál, ténylegesen delegálásra kijelölt specialistát indítsd Crew-val. Ne alakítsd át a koordinátori inline feladatot mesterséges workerré, és ne találj ki szerep-hozzárendelő táblázatot az AI-DLC helyett.
2. **A reviewer mechanizmus legyen közös hívási út.** A meglévő `skills/aidlc/SKILL.md`, `stage-protocol-reviewer.md` és stage protokollok a megfelelő ponton a managed `spawn_run` hívásra mutassanak. A közös dispatch/receipt-kezelés kapja meg az AI-DLC által már kiválasztott agentet, rövid briefet és a regisztrált intent `cwd`-jét. A `spawn_run` meglévő 5000 karakteres taskkorlátja, az aktív szülősession, az engedélyezett `cwd`-gyökerek és a pontos tool-azonosító maradjon érvényben.
3. **A run és az eredmény kötése maradjon szigorú.** Általánosítsd a mostani reviewer-foglalás → admission receipt/run ID → host `role="subagent"` és `meta.subagentCompletion` ellenőrzés → egyszeri AI-DLC completion útvonalat. A completionnek ugyanahhoz a szülőslothoz, intenthez, agenthez, futáshoz és eredeti workflow-kéréshez kell tartoznia. Hiányzó, hibás, ismételt vagy eltérő run ID esetén a workflow várjon vagy hibázzon biztonságosan; a verdikt vagy stage-lépés ne fogadható el kézi nyugta alapján.
4. **A worker brief őrizze meg a stage szerződését.** A már jóváhagyott terv, az elvárt feladat, az engedélyezett bemenet/kimenet és az AI-DLC által megadott artifact útvonal kerüljön a briefbe. A Code Generationnél mérd meg a tényleges briefet a 5000 karakteres határhoz. Ha nem fér el, csak az AI-DLC meglévő, jóváhagyott artefaktumára mutató, fingerprinttel ellenőrzött fájlátadást használd; ne foglalj le másik generikus kontextus- vagy feladat-keretrendszert.
5. **A profil- és hookjogosultságokat a workerben is igazold.** A Crew projektből töltött KAS agentprofil nem feltétlenül adja át a `resources`, `allowedTools`, `toolsSettings` és `includeMcpJson` mezőket. Az effektív workerprofil, aktív AI-DLC szabályok, hookok, fájlhozzáférés és workflow-kötés legyen ellenőrzött. Az orchestrator `spawn_run` jogosultsága pontosan erre az eszközre terjedjen ki; a többi `@kirocrew-core/*` eszközt és a meglévő PreToolUse/plan-approval guardokat továbbra is tiltsa.
6. **A szokásos specialistákat a saját protokolljuk mentén vezesd át.** Elsőként egy szekvenciális, normál reverse-engineering munkafolyamatot válassz két AI-DLC által kijelölt specialistával (például analyst → architect, ha ezt a kiválasztott topology rendeli), majd a domain-design reviewerrel ellenőrizd a review-kérést. Ezután azonos közös hívási utat használd a további szokásos specialisták stage-hívóhelyein. A hullám/swarm csoportmunkát, párhuzamos indítást és worktree-orchestrationt hagyd későbbi feladatnak.

## Várhatóan érintett fájlok

| Hely | Tervezett változás |
| --- | --- |
| Crew `dashboard/chat_turn/{queue_drain,turn_locals,turn_spec_hooks}.py`, `hook_runtime/script_hooks.py` | Belső turn-eredet minimális továbbítása a hookba; a konkrét hunkot az implementáció előtti forrás-összevetés határozza meg. Verziózott helye: [`crew-posttooluse-input.patch`](../integrations/aidlc-crew/crew-posttooluse-input.patch) vagy a meglévő Crew patch, ne legyen párhuzamos telepítési út. |
| Studio `payload/aidlc-kiro/.kiro/hooks/aidlc-kiro-adapter.ts` | A hiteles eredet alapján `HUMAN_TURN` és automatikus `HOST_TURN` szétválasztása. |
| AI-DLC `skills/aidlc/SKILL.md`, `aidlc-common/protocols/stage-protocol-reviewer.md`, kijelölt stage protocolok | A már kiosztott specialisták közös `spawn_run` használata és rövid, protokollhű brief. Csak az igazolt normál hívóhelyek módosuljanak. |
| AI-DLC `hooks/aidlc-kiro-adapter.ts`, meglévő reviewer-dispatch/log és `tools/aidlc-crew-review.ts` / `tools/aidlc-log.ts` / közös logika | Managed tool felismerése; a meglévő request/run/completion kötés közös használata; sem új review-állapotgép, sem kézi verdict út ne készüljön. |
| Studio `backend/studio/{crew_reviewer,sessions,reconciler}.py` | Csak ha a jelenlegi strukturált completion csatorna nem általánosítható lokális módosítás nélkül; a host hiteles completionje és az AI-DLC audit maradjon a bizonyíték forrása. |
| `.kiro/agents/aidlc.json` és AI-DLC hook/protokoll konfiguráció | Csak a pontos managed `spawn_run` toolengedély és a meglévő hookok együttes, per-tool ellenőrzése után. Teljes Crew szerver vagy approval-korlát ne kerüljön általánosan engedélyezésre. |

A változásokat a meglévő `integrations/aidlc-crew/crew.patch`, `crew-posttooluse-input.patch` és `studio-2.0.1.patch` frissítéseiként kell rögzíteni. Új csomag, telepítő, általános delegálási keretrendszer vagy párhuzamos completion-csatorna nem indokolt.

## Sorrend és minimális ellenőrzés

1. **Eredetjelölés.** Először a Crew belső forrásából bizonyítsd az emberi és automatikus turn különbségét. Egy-egy célzott Crew/Studio regresszió fedje le a worker completion → nem emberi eseményt, a valódi emberi approvalt és a hamisított `_meta` elutasítását. Futtasd a már létező releváns hook-/chat-turn- és adapterteszteket.
2. **Közös futásút.** A reviewer implementációból emeld ki a legkisebb közös dispatch és completion kötést. Teszteld a pontos toolengedélyt a tiltott testvértoolokkal, valamint a hiányzó/eltérő/duplikált run ID és sikeres completion esetét. Ellenőrizd, hogy a sikeres visszaadás a meglévő AI-DLC pipeline állapotot folytatja. Használd a Studio `test_payload_crew_reviewer_flow.py`, `test_payload_crew_reviewer_preflight.py`, `test_sessions.py` és a Crew meglévő hook/tool tesztjeit; csak a feltárt regressziókra adj saját tesztet.
3. **Stage-ek átvezetése.** Egy kiválasztott, kis kockázatú normál folyamatban ellenőrizd a topology szerinti specialistaválasztást, a sorrendet, a brief méretét, a célfájlokat és a változatlan emberi kaput. Az upstream AI-DLC teszteket és Studio payload-regressziókat használd újra; ne növeld a saját teszteket puszta darabszámért.
4. **Ellenőrzött telepítés.** A pinned Crew 0.13.0 és Studio 2.0.1 tiszta forrásán alkalmazd a frissített patch-eket a dokumentált sorrendben, majd hasonlítsd byte-ra a telepített érintett fájlokat és ellenőrizd a payload manifestet. A működő környezeten kívüli elkülönített telepítés az első választás. A gateway a normál **Kiro Crew: Start** útvonalon fusson.
5. **Egyetlen normál élő integrációs próba.** Egy jóváhagyott, ártalmatlan, kódmódosítás előtti AI-DLC issue-val indíts egy normál workflow-t, amelyben az AI-DLC topology legalább két szokásos specialistát és domain-design reviewert választ. Az orchestrator indítson minden workert a `spawn_run`-nal, külön workerindítási emberi jóváhagyás nélkül; a már létező workflow- és tulajdonosi jóváhagyási kapuk maradjanak érvényben. Állj meg a kért emberi jóváhagyásnál, ne kezdj implementációt.

Az élő próba elfogadási bizonyítéka egy összefűzött, session/run ID-hoz kötött nyom legyen: Crew toolhívás és admission; Jev besorolás/döntés és kiválasztott modell; a KAS által ténylegesen szolgált modell; Crew run ID és elérhető usage/kreditforrás; strukturált completion visszaérkezése; AI-DLC audit/pipeline/review-kérés egyezése; nem emberinek jelölt automatikus completion; majd szabályosan megnyitott emberi kapu. A konfigurációs pin vagy a `resolvedModel` önmagában nem bizonyítja, hogy melyik modell szolgált.

## Kockázatok és megállási feltételek

- Ha a Crew turn adatából nem lehet megbízható eredetet levezetni, vagy csak caller-controlled meta marad, ne fogadd el `HUMAN_TURN`-ként; állj meg és a kódszintű adatút alapján pontosítsd a javítást.
- Ha a Studio csak a worker teljes promptját vagy tetszőleges auditírást adná át, ne lazíts a guardokon; csak a szűken kötött, már létező AI-DLC artifact és request adható tovább.
- Crash/timeout esetén a Crew spec-hook viselkedése nem feltétlenül fail-closed. A terv nem tekinti ezt megoldott írási izolációnak; a worker tényleges hook- és fájljogosultságának igazolása kötelező.
- Ha a pontos `spawn_run` engedély nem működik a többi Crew MCP eszköz tiltása és az AI-DLC hookok megtartása mellett, állj meg; ne adj általános szerver-hozzáférést.
- A reviewer-pilotnál a kiválasztott modell és a kreditszám nem volt teljesen igazolható. Élő futás előtt legyen meg az elfogadott tesztbrief és költségkeret; az alábbi terv nem tekinti a korábbi pilotot modellrouting-átvételnek.

## Telepített konfiguráció és élő ellenőrzés

Az eszköz hívását és a worker indítását a Crew két natív ellenőrzése kezeli. Az operator grant csak az `@kirocrew-core/spawn_run` azonosságot engedélyezi, és az AI-DLC PreToolUse továbbra is fut. A `hooks.auto_approve_subagent_spawn` a gateway összes egyéb jogosult workerindítására is vonatkozik. A worker eszközjóváhagyási policy és az AI-DLC emberi gate-ek külön érvényesülnek.

Az 5. pont korábbi, csak tervezésig tartó próbája helyett a [kalkulátor próba](NEXT_STEP.md) a jóváhagyott implementációt és annak független Code Generation review-ját méri. A ténylegesen szolgált modellek és kreditek az élő futás elfogadási bizonyítékai.
