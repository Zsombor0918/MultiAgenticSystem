# Jev workerbeállítások Kiro és Codex használatához

**2026. december 23. · `feature/jev-worker-backend` · Kiindulópont `34465da`**

Az orchestrator továbbra is Kiro (KAS). Az új választó a következő automatikus `spawn_run` hívásokra vonatkozik. A már felvett feladat a sorban is megtartja a backendjét és a saját három modellbeállítását. Az eddigi konfiguráció külön bekapcsolás nélkül működik tovább.

## Telepítés és használat

1. A [telepítési sorrend](README.md#rebuild-from-pinned-sources) szerint alkalmazd a patcheket tiszta forrásra, fordítsd le a webes felületet, és telepítsd az aktív Crew-környezetbe. Frissítsd a Studio appot és annak előnézetes telepítőjével a célprojekt AI-DLC fájljait is. A repó frissítése önmagában nem telepíti a változásokat. A szokásos indítás marad **Kiro Crew: Start**.
2. Maradjon `agent.acp_backend=kas`. A meglévő Jevhez szükséges az aktív `model.route`, a `tool_args` hozzájárulás és a `decisions.model_route_derive=true`. Minden feladat besorolásához legyen `decisions.bucket=100`. A kapcsoló sem a szülő beállításait, sem a hozzájárulásokat nem írja át. Az AI-DLC célmappához engedélyezd az ellenőrzött projekthookokat a Crew-ban. A meglévő indító ellenőrzi a Kiro és a Codex bejelentkezést. A `codex-acp` adapternek is elérhetőnek kell lennie.
3. A Jev **Model for the turn's difficulty** paneljén az **Automatic workers** mezőben válaszd a **Kiro** vagy a **Codex** értéket. Töltsd ki a **Simple**, **Medium**, **Complex** mezőket. Codexnél mindegyikhez válassz a modell által hirdetett effortok közül. Ments az **Apply worker settings** gombbal. Az aktív értéket a felület külön jelzi.
4. A Kiro és a Codex közötti váltás megőrzi a másik oldal mentett értékeit. A **Use existing Crew settings** mentése törli az új workerbeállításokat, és visszaállítja a korábbi viselkedést. A chat saját modelljei változatlanok maradnak.

A választás minden megfelelő, szülőtől induló Crew-sablonra érvényes, az AI-DLC-n kívül is. Explicit modell, effort vagy backend, saját Crew-tag, `keep` vagy `light` esetén az eredeti szabályok érvényesülnek. A globális `role_models.subagent` vagy `role_efforts.subagent` rögzítés ütközését a rendszer jelzi. A Studio továbbra is csak az agentet, a projektkönyvtárat és a feladatot küldi.

## Mi változott?

| Elkülönített patch | Hatás |
| --- | --- |
| [Crew 0.13.0](crew-worker-routing-0.13.0.patch) | A `decisions.worker_routing` beállítás a meglévő Jev-besorolást és a Crew indítási útját használja. A Codex-katalógust prompt nélküli, rövid életű ACP-kapcsolat kéri le a Kiro szülő mellett. |
| [Dashboard](crew-worker-ui-0.13.0.patch) | Új mezők a meglévő választóban. Egy konfigurációs írás menti az aktív backendet és a két modellkészletet. |
| [Studio 2.0.1 és AI-DLC 2.11.3](studio-worker-binding-2.0.1.patch) | A specialista saját munkamenetét a meglévő foglaláshoz és a Crew futásazonosítójához köti. Tartalmazza a 376 fájlos manifestet és a Bun-alapú ellenőrzéseket. |

A célmodellről Jev feladatonként egyszer dönt. A Crew a saját providerindításakor adja át a modellt és Codex esetén a `reasoning_effort` értéket. Az első prompt előtt és a válasz végén összeveti a választást a munkamenet visszajelzésével. Hiányzó besorolás, másik backend, elutasított modell, hiányzó effort vagy észlelt modellváltás esetén az automatikus futás hibával zárul. A Codex-adapter által közölt modellváltásokat a Crew strukturált értesítésként is fogadja.

A Codex-specialistának a saját profilját és a munkamenethez tartozó sikeres `userPromptSubmit` visszajelzést is meg kell kapnia. A Crew a meglévő mappaengedélyt használja ehhez. A Studio a feladat teljes szövegének lenyomatát, a szerepet, a szülőt, a projektet, a futást és a sikeres hosteseményt is ellenőrzi. Az új útvonalon hiányos válasz vagy sikeresen lezárt eszközhívás nélküli specialista nem adhat sikeres eredményt. A review elfogadásához friss, megfelelően aláírt, a host ellenőrzése óta változatlan fájl kell. Az implementáció helyességét a stage ellenőrzései, a tesztek és a review igazolják. A worker befejezése nem ad emberi jóváhagyást.

## Felhős ellenőrzés

A [Kiro Crew](https://github.com/kirodotdev/KiroCrew/tree/b8a44bd879d692b8dcc04ae2601f90c4abc7df06) és a [Studio](https://github.com/warren830/kirocrew-app-aidlc/tree/8b3881d4737399c3394d8d187f102a5c95d6e528) tiszta forrásán az összes patch sorrendben felment. Az érintett fájlok bájtra egyeztek a tesztelt példánnyal. A dashboard build és a Python wheel elkészült. A csomagban ellenőriztem az új UI-t és a modellválasztó kódját.

| Ellenőrzés | Eredmény |
| --- | --- |
| Crew célzott regresszió | 1350 sikeres teszt, köztük a visszaváltás, a sorba állítás, a hibás effort, az észlelt modellváltás és a megszakadt válasz ellenőrzése. |
| Dashboard | 120 sikeres teszt. A választó mentette az effortot, és visszaváltott Kiróra. A tesztfuttató React `act()` figyelmeztetéseket is adott. |
| Studio és AI-DLC | 294 sikeres, 1 kihagyott teszt a kis- és nagybetűt megkülönböztető fájlrendszer miatt. A developer, a reviewer, az emberi jóváhagyások, az ismételt és a hibás completion is szerepelt. |
| Indító | 5 sikeres teszt |
| Külön Codex sandbox-teszt | 12 sikeres, 8 előkészítési hiba ugyanazon felhős korlát miatt |

A 12 backend–kategória–szerepkör kombinációban a teszt helyettesítette Jev válaszát és a szolgáltatót. A KAS-hoz külön helyi ACP-tesztpartner futott. Külön próbában a valódi Crew kontextusépítő és hookfuttató betöltötte a reviewert, a Bun hook a megfelelő munkamenethez kötötte, majd a Studio elfogadta a tesztfájlt és a szimulált hosteseményt.

A valódi `@agentclientprotocol/codex-acp@2.3.0` és `@openai/codex@0.166.0` 50 modell–effort párt adott vissza az elkülönített próbában. A helyi HTTP-tesztvégpont három fő kérésben megkapta a `gpt-6.1-sol` modellt rendre `low`, `medium` és `high` értékkel. Ez az adapterig és a kimenő kérésig igazolja az átadást. A szolgáltató tényleges modelljét és a fiók jogosultságait csak hitelesített próba tudja ellenőrizni.

### Korlátok

A felhőben a Codex `session/new` közben az `AGENTS.md` beolvasásakor a Bubblewrap `Failed to create NETLINK_ROUTE socket: Operation not permitted` hibát adott. A külön HTTP-próba eldobható profiljában `project_doc_max_bytes=0` volt. A termékben nincs ilyen módosítás. A nyolc natív engedélykérést vizsgáló esetet a helyi gépen kell újrafuttatni.

A Trust mód és a normál engedélykérések továbbra is a Crew és a szolgáltató saját szabályait követik. A Codex egyes hívásokat maga kezel, ezért a KAS `PreToolUse` ellenőrzése nem terjed ki minden Codex-műveletre. A [korábbi izolációs mérés](WORKER_BACKEND_P0.md) korlátai fennállnak. Az integráció a jelentett modellváltásokat látja, a szolgáltatón belüli, nem közölt változásokat nem tudja kimutatni. Hitelesített, végig élő futás nem történt.

## Minimális helyi átvétel

1. Egy eldobható Studio-projektben jegyezd fel a Kiro szülő modelljét és munkamenetét. Ments egy teljes Kiro-beállítást. Indíts egy rövid, fejlesztőt és reviewert igénylő feladatot. A következő emberi jóváhagyásnál ellenőrizd, hogy a folyamat megvárja a válaszodat.
2. Ugyanebben a Kiro-beszélgetésben válts Codexre, majd egy új feladatnál ellenőrizd a tényleges fájlváltozást, a teszteredményt és a review fájlt. A Crew `subagents/<run-id>/state.json` rekordjában a `backend` és a `provider` legyen `codex`. A `worker_tier` szerinti `requested_model` és `resolved_model` egyezzen, a `reasoning_effort` feleljen meg a mentett párnak. Az auditban futásonként egy `SUBAGENT_COMPLETED` szerepeljen.
3. Válts Kiróra. Az új worker `kas` értéket és a korábban mentett Kiro-modellt kapja. A szülő backendje és saját modellbeállítása végig maradjon változatlan. Ha normál módban egy művelet engedélykérést ad, utasítsd el egy külön próbában, és ellenőrizd, hogy hiányzó eredményre nem született sikeres review.

## Reprodukció

A [telepítési leírásban](README.md) szereplő függőségekkel, külön tesztkönyvtárakban, Bash alatt futtatható. A két CLI elérési útja mutasson a kipróbálandó verzióra.

```bash
cd "$CREW_SOURCE"
export PYTHONPATH="$CREW_SOURCE/src"
export CODEX_PATH="$(command -v codex)" CODEX_ACP_BIN="$(command -v codex-acp)"
python -m pytest -q -o addopts='' -rs \
  test/test_{decisions_model_route_derived,dashboard_chat_tool_calls,acp_codex_harness,codex_advertised_models,codex_effort_pair_model_switch,codex_observer_spec_hooks,codex_session_mcp_projection,codex_session_mcp_tool_refusal,codex_usage,subagent_run_loop,crew_fired_spec_hooks}.py \
  test/test_{api_models_cold_start_cache,models_cold_probe,session_backend_model_list,spawn_backend,decisions_model_route,decisions_model_route_apply,subagent_completion_meta,codex_external_sandbox,codex_known_limitation_notice}.py \
  test/test_{acp_backend_failover,session_sharing,mediated_request_provenance,subagent_spawn_approval_parked,mcp_managed_caller_identity}.py \
  test/test_{decisions_config,decisions_config_api,claude_harness_notices,codex_compaction,codex_native_subagent_cards}.py \
  test/test_{subagent_state_write_model,subagent_prompt_hooks,subagent_prompt_non_interactive,subagent_spawn_host_pin,context_native_prompt_once}.py
(cd website && ./node_modules/.bin/vitest run src/pages/settings/decisionsCard*.test.tsx)
python -m pytest -q -o addopts='' -rs test/test_codex_inner_sandbox_approval.py

cd "$STUDIO_SOURCE"
python -m pytest -q -rs tests/test_{payload_crew_reviewer_flow,payload_crew_reviewer_preflight,sessions,manifest,installer,payload_host_notice,payload_engine_questions,approval_waits}.py

cd "$MAS_REPO"
python3 -m unittest -q tests/test_startup.py
```

Frissítéskor először a változatlan alappatcheket, majd a három külön workerpatchet ellenőrizd az új forráson. A Studio payload újragenerálásakor tartsd meg a forrás adatait és a 8-as állapotverziót. Ha egy upstream kiadás már kezeli az adott részt, a megfelelő patch csak a hozzá tartozó tesztek lefutása után hagyható el.
