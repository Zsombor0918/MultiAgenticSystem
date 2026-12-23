# A Codex-worker elkülönítésének ellenőrzése

**Frissítés, 2026. december 23.** A [megvalósítás és az átvételi próba](WORKER_BACKEND.md) az irányadó. A teljes fájlrendszer-elkülönítés kikerült az átvétel feltételei közül. Az alábbi december 13-i feljegyzés az akkori döntést és méréseket őrzi.

**2026. december 13. · Megállás a [terv](../../docs/research/CROSS_BACKEND_WORKER_ROUTING_PLAN.md#s13) P0/1 pontján.** A branch a vizsgálatot tartalmazza. A kapcsoló, a backendfüggetlen Jev-routing és a Codex-specialisták Studio-integrációja nincs beépítve. Az eddigi Kiro-folyamat, a launcher és a patchek változatlanok. Éles környezetben nincs telepítendő változás.

## Miért kell itt dönteni?

A fejlesztőnek a projekt tesztjeit is futtatnia kell. A tesztparancs neve ellenőrizhető, a betöltött projektkód mellékhatásai ettől még nem korlátozottak. Ha a host az engedélyezett parancsot a saját fájljogaival futtatja, a teszt megkerülheti az intenthez és a jóváhagyott fájlhoz kötött írásellenőrzést. Ez kockázatelemzés. A mérésben csak saját tesztfájlokat használtunk.

A Crew [strict módja](https://github.com/kirodotdev/KiroCrew/blob/b8a44bd879d692b8dcc04ae2601f90c4abc7df06/src/kiro_crew/sandbox.py#L1-L31) kijelölt érzékeny útvonalakat takar el. A [Codex harness](https://github.com/kirodotdev/KiroCrew/blob/b8a44bd879d692b8dcc04ae2601f90c4abc7df06/src/kiro_crew/acp/harness/codex.py#L55-L84) erre a külső védelemre támaszkodik. Az [ACP indító](https://github.com/kirodotdev/KiroCrew/blob/b8a44bd879d692b8dcc04ae2601f90c4abc7df06/src/kiro_crew/acp/launch.py#L1158-L1175) átad további maszkokat, privát könyvtárakat és kivételeket, de itt nem kér lezárt projektmaszkot. A [readonly beállítás](https://github.com/kirodotdev/KiroCrew/blob/b8a44bd879d692b8dcc04ae2601f90c4abc7df06/src/kiro_crew/config/sections_agent.py#L620-L655) megosztott konfiguráció. Futásonkénti átírása a párhuzamos Kiro-munkát is érintheti, az olvasási határt pedig nem biztosítja.

## Mit mértünk?

**Valódi Crew és Codex, helyi modellutánzattal.** Linux x86_64, Python 3.12.14, Crew 0.13.0 a két projektpatch-csel, Node 24.22.3, `@agentclientprotocol/codex-acp` 2.3.0 és Codex CLI 0.166.0. Az eldobható próbában külön Codex-home, a Studio profiljainak másolata, `AcpRuntime` strict, `aidlc-developer-agent`, üres átadott MCP-lista, kikapcsolt shell és multi-agent, előzetesen megbízhatónak jelölt saját teszthook és loopback Responses-végpont szerepelt. A sessionben visszaolvasott mód `read-only`, a választott pár `gpt-6.1-sol[high]` volt. Egy helyi modellkérés történt. A `SessionStart` hookot az első promptnál figyeltük meg, pusztán a session létrehozásakor még nem. A hook mindkét tesztprojektet olvasta és tartósan írta. Ez a hook folyamatának hozzáférését igazolja. Nem bizonyít modell által kezdeményezett írást, hitelesített modellkiszolgálást vagy teljes specialista-végrehajtást. A következő mérés lezárt maszkját ez a próba nem használta.

**Külön fájlrendszerpróba.** A branchhez adott [program](check_worker_boundary.py) közvetlenül a Crew `namespace_argv` útját használja. Azonos, eldobható fán, minden sorban új mount namespace-ben vizsgálja a gyerekfolyamatot. A „látszólagos” írás sikerrel tért vissza, de a hoston nem maradt eredménye.

| strict mellett kért beállítás | Projekt | Másik intent a projektben | Szomszédos projekt | Írható kontroll |
|---|---|---|---|---|
| Nincs további korlát | olvas és ír | olvas és ír | olvas és ír | rendben |
| Projekt readonly | csak olvas | csak olvas | olvas és ír | rendben |
| Readonly és idegen intent maszkolva | csak olvas | csak látszólagos írás | olvas és ír | rendben |
| Projekt maszkolva | csak látszólagos írás | tiltott | olvas és ír | rendben |
| Projekt maszkolva és lezárva | tiltott | tiltott | olvas és ír | rendben |

Mind az öt esetben a hálózati namespace azonosítója megegyezett a szülőével. Külső elérést nem mértünk. A belső Bubblewrap `--unshare-all` próbája mind az ötben 1-es kóddal állt le (`Failed to make / slave: Operation not permitted`). Ez az adott Linux-környezet eredménye. Másik gépről vagy más indítási sorrendről ebből nem lehet dönteni.

## A diagnosztika helyi telepítése és futtatása

Külön üres munkaterületet használjunk normál Linux-felhasználóként. Git, Python 3.12 venv és engedélyezett felhasználói névtér kell. A beágyazási részpróbához a program a /usr/bin/bwrap programot keresi. A letöltés után a méréshez nem kell fiók, token, Studio, Codex vagy Jev. A parancsok Bash alatt egy külön alfolyamatban futnak.

```bash
(
set -eu
D=$(mktemp -d)
echo "$D"
cd "$D"
git clone --single-branch --branch feature/jev-worker-backend https://github.com/Zsombor0918/MultiAgenticSystem.git mas
git clone --depth 1 --branch v0.13.0 https://github.com/kirodotdev/KiroCrew.git crew
cd crew
test "$(git rev-parse HEAD)" = b8a44bd879d692b8dcc04ae2601f90c4abc7df06
I="$D/mas/integrations/aidlc-crew"
for patch in crew.patch crew-posttooluse-input.patch
do
  git apply --check "$I/$patch"
  git apply "$I/$patch"
done
python3.12 -m venv "$D/env"
"$D/env/bin/python" -m pip install .
mkdir "$D/home"
env -i HOME="$D/home" LANG=C.UTF-8 PATH="$D/env/bin:/usr/bin:/bin" \
  PYTHONPATH="$D/crew/src" OTEL_SDK_DISABLED=true \
  "$D/env/bin/python" "$I/check_worker_boundary.py"
)
```

A JSON-sorokban a `read` a marker tartalmát, a `write` a gyerek által látott sikert, a `persisted` a hoston visszaolvasott eredményt mutatja. A `nested: null` kihagyott Bubblewrap-próba. A mérés csak a lezárt eset fájleredményére ad döntést.

- **2** volt a felhős eredmény. A lezárt esetben is elérhető tiltott útvonal. Megállás.
- **1** esetén a futtatási feltételeket vagy a kontrollt kell javítani. Ne kapcsoljuk ki a sandboxot.
- **0** esetén csak a vizsgált tiltott fájlok maradtak elérhetetlenek. Ez még nem kiadási engedély.

A próba nem módosítja a telepített Crew-t. A kiírt ideiglenes mappa a vizsgálat után eldobható. Az itt közölt parancsok a fájlpróbát reprodukálják, a külön ACP-kísérletet nem.

## Kritikai ellenőrzés és regresszió

- `python -m unittest -q tests/test_startup.py` a projektben 5 sikeres tesztet adott.
- A patchelt Crew forrásban `python -m pytest -q -rs -o addopts=` után a következő hét fájlt adtuk meg. Az első körben 181 siker, 8 kihagyás és két elavulási figyelmeztetés volt. A szűkített PATH-ról hiányzó adapterrel érintett `test_codex_inner_sandbox_approval.py` modult az adapter és a Node könyvtárával kiegészített PATH és a külön CLI-re mutató CODEX_PATH mellett újrafuttattuk. Mind a 20 teszt átment, a korábbi 12 ismétlést egyszer számolva összesen **189 különböző Crew-teszt** sikerült.

```text
test/test_sandbox_readonly_layer_real_sandbox.py
test/test_sandbox_masked_dir_readonly.py
test/test_codex_observer_spec_hooks.py
test/test_codex_external_sandbox.py
test/test_codex_inner_sandbox_approval.py
test/test_codex_session_mcp_projection.py
test/test_codex_effort_pair_model_switch.py
```

A [belső sandbox tesztje](https://github.com/kirodotdev/KiroCrew/blob/b8a44bd879d692b8dcc04ae2601f90c4abc7df06/test/test_codex_inner_sandbox_approval.py#L1-L21) a Crew külső izolációja nélkül fut. A [feltételes ellenőrzés](https://github.com/kirodotdev/KiroCrew/blob/b8a44bd879d692b8dcc04ae2601f90c4abc7df06/test/test_codex_inner_sandbox_approval.py#L421-L453) bizonyos hostokon a szabályos tiltást is elfogadja. Ezért a zöld tesztből nem következik a két réteg együttes működése.

**Ellenérvek.** A szomszédos projekt külön maszkolásával ez a konkrét teszt javítható lenne, de a váratlan útvonalak továbbra is hozzáférhetők lehetnének. A teszthook elhagyása megszüntetné a mért írást, a fejlesztői tesztek hatásait viszont nem korlátozná. Az írásra képtelen reviewer önmagában nem fedi le a fejlesztőt. A globális readonly vagy a Crew védelmének kikapcsolása nem elfogadható. A próbában nincs valódi gateway, ezért sem a nyugta egyszeriségéről, sem a completion elfogadásáról nem ad eredményt.

## Folytatási feltétel és helyi átvétel

1. **Most csak az offline próba indokolt.** Ha már van megfelelő izolált futtató a célgépen, először annak tényleges határán kell megismételni a mérést. A host maradjon kívül, a gyerek és a projekt tesztfolyamata csak a jóváhagyott bemenetet, saját ideiglenes tárat és szükséges kommunikációs csatornákat kapja. A host ellenőrizze a visszaírandó fájlt, intentet, jóváhagyást és nyugtát. Új, előre nem felsorolt testvérkönyvtár, szimbolikus link, tiltott hálózati cél, hibás hook és meghiúsult izoláció esetén se legyen jogosulatlan hatás. A Kiro-szülő engedélyezett műveletei maradjanak működőképesek.
2. **Ha nincs ilyen környezet**, külön döntést igényel egy futásonként elkülönített végrehajtó bevezetése. Ez új felelősséget jelent a fájlnézet, a hálózat, a hitelesítés, a folyamatok életciklusa és az eredmény visszavétele terén. Erre nem készült automatikusan új infrastruktúra. Sikeres izoláció után következhet a terv 13. fejezetének P0/2–4 próbája, majd a termékpatch és annak regressziója.
3. **Csak a későbbi működő builden**, a terv 14.2. pontja szerint először prompt nélkül, Kiro szülő mellett ellenőrizzük a hitelesítést és a hideg Codex-katalógust. Engedélyezett költségkerettel egy eldobható intenten jöhet a Jev által besorolt automatikus fejlesztő és a külön reviewer. Egyezzen a kérés, intent, stage, szerep, run ID és a modell/effort nyugta. A tényleges modell független adat híján ismeretlen. Az ismételt completion ne változtasson állapotot, a gépi esemény ne növelje az emberi jóváhagyások számát. Új kérésnél ellenőrizzük a Kiro-visszaváltást változatlan szülővel. Eltérésnél azonnali leállás.

Hitelesített szolgáltatói futás és éles módosítás nem történt.
