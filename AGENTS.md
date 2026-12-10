# AGENTS.md

see `docs/project-info.md` for projekt details

Working Project Folder: /opt/Investalo_Trading-Platform

## Project state and navigation

- 10.12.2026: Managed Bitget account installation on
  feat/m1-bitget-worker-provisioning. Additive032 authorizes exact managed
  account roles while preserving the pilot logins. The host timer prepares
  personal invited owners' Live custody, a Demo assignment retains native
  identity/provenance attestation, and each worker gets private mounts and
  one durable journal. No user start proof is generated. See
  docs/bitget-managed-workers.md for scoped release steps.

- 10.12.2026: locally verified Bitget live monetary recovery records the
  native before-image before POST. Restored attempts read original detail,
  fills, USDT wallet, positions and complete bills with GETs. The settlement
  records confirmed margin, fees, realized PnL and native account funding
  once. Migration 028 and the separate worker-bound journal writer are
  tested in isolated PostgreSQL. Production continues with the read-only
  H1 observer. The actual dedicated Start/Pause path, operative H1 worker
  and first real order approval remain open. See docs/bitget-live-trading-core.md.

- 10.12.2026: Bitget pilot direct Futures Read-Write key setup active
  (PR149, de57b0f, migration 026). Verified private mTLS and unauthenticated
  Passkey boundaries. Production H1 observation is also active (PR150,
  d4660fc, migration 027), with a separate signer and read-only broker
  requests. Seven live contracts and 4,200 public candles verified.
  Signed state waiting_for_futures_key, execution disabled. Pilot key
  and capital still pending at acceptance. Demo running with original
  journal prefix and all 59 checked private file hashes preserved. The
  restored live outbox verifies original native executions in tests.
  Actual margin/funding, live journal publication, trading worker and
  passkey start remain open. On future rollouts retain the running
  observer and its private mounts. See docs/bitget-live-h1-observer.md.

- 10.12.2026: The pilot requested direct Bitget Futures Read-Write key
  setup. Migration 026 binds the new encrypted key mode to the existing
  pilot account and the exact passkey-locked mutation. The same key verifies
  Classic identity, IP and USDT-M Wallet via GET. Existing Read-only
  credentials can be upgraded with a new approval and the same UID/parent.
  Key setup and order activation retain separate authority. See
  docs/bitget-live-futures-key.md.

- 09.12.2026: Bitget Echtgeld precedes FTMO. The pilot read-only connector
  verifies Classic UID, IP whitelist and USDT-M wallet before existing
  Passkey/AEAD storage. Migration 025 stores user/account capital for future
  CBT baskets. Planning retains existing and pending basket reservations.
  Production rollout complete on 09.12.2026 at 20:04 CET. API and Cockpit
  replaced, one private read executor added, six other service identities
  unchanged. TLS/API health, mTLS, original journal prefix, 35 private
  files and running Demo verified. Personal read-key and budget acceptance
  pending. For the local account/order core see docs/bitget-live-trading-core.md.

- 07.12.2026: PR142 merged at `e086f1e` and deployed. Demo and real-money
  trading are the two product modes. The public Compose chain drops Paper
  preview. Historical Paper data and isolated checks are retained. Only
  Cockpit and API were replaced. HTTPS, private API readiness, retired Paper
  config, and the signed running Demo worker were verified. Real-money
  activation requires its own approval. See docs/project-info.md.
- 10.12.2026: The continuous Bitget Echtgeld branch adds Demo-style coin
  and basket limit selection, an explicit Passkey start/pause, repeat H1
  cycles and one native stop per owned contract. Migration031 marks only
  newly prepared continuous proofs; pilot proofs keep their narrow scope.
  The original signed journal prefix still restores. Overlapping native
  close orders and market fills need one complete wallet/bill proof and
  an atomic journal event. See docs/bitget-live-trading-core.md.
- 06.12.2026: User management before FTMO. Admin Settings → Benutzerverwaltung
  uses database-backed Admin/Member platform groups and personal tenant scopes.
  Admins create or revoke one-time invitations and assign groups. The existing
  pilot is the intended first admin. Production requires separately approved
  activation and Authelia SMTP for first MFA registration.
  See docs/user-management.md.
- Current phase: local M1 implementation, approved in Q31.
- PR136 mergedd4ca92a verified. User reports LINK third native buy and
  missing card fields again. Actual120LINK/quote920.116/two buy bills;
  native272@8.266121323531 vs exact8.26612132352941… differs by only
  .000000000432USDT in whole-position cost. Old single reported-unit
  checks block observe8428. Shared native_average_matches retains native
  unit, permits additional drift only within existing4 cash quanta and
  always caps at one tick; same entry/exit/baseline/funding/settlement/stop
  comparison. Actual quantities/quote/margin/cash/fees/identity stay strict,
  ledger averages never replaced.101 pinned cases100+final1, build and
  actual original-copy recovery/full final no-net restore green.
  Worker-only rollout complete: exactly one original recover_entry8429,
  no new attempt; eight genuine H1 catchups -> Running/execution true8439.
  Fresh original Cockpit UID10002/HMAC/all native card matches verified:
  LINK272/stage3/margin1124.1925/frozen3333.30349287/next7.284/
  activation8.680; BNB1.23/stage1 and XRP1641/stage2 unchanged.
  Seven other IDs/images/private hashes/control/key1/1/technical8/original
  prefix retained, all eight overlays, TLS200/anonymous401. Original
  browser reload acceptance pending; no fabricated session/order/signal.
  Preserve shared comparator and compatible forward replay images after
  actual recovery. See docs/bitget-demo-native-rounding.md; private
  receipts infra/local/demo-link-third/probe-*/rollout-*/final-acceptance.json.
- PR135 merged36c1741 verified during active work (prior PR134/main61ffdab).
  Internal-average fix is on main; native-principal follow-up separate.
  User confirms LINK card and reports missing
  fresh entries/XRP add-on despite RSI. Actual prepare8406/cancel8407:
  margin baseline validates all owned positions; LINK internal36-digit
  weighted average trips native HTTP exponent30 before any POST.
  Own bounded internal-average validator/text keeps exact ledger values
  for before-position intent evidence and whole-account margin capture;
  strict native number/text/grid/price comparisons unchanged. Old valid
  intent digests byteidentical.79 pinned Python/final image build green.
  Actual copied full journal restore plus original unsent8406 read-only
  capture confirms native LINK152/XRP636; no order/grant/original write.
  Worker-only rollout complete, Running/execution true at21:55UTC04Dec;
  seven other IDs/images/private hashes/key1/1/control/technical8 and
  original journal prefix preserved; all eight overlays, TLS200/read401.
  Actual natural22:00UTC H1 -> BNB1.23@473.12, own margin290.9688;
  one attempt8412/settled recover_entry8413, Running8415. No forced entry.
  Additional XRP second-stage blocker proved from original state: paid
  isolated funding.93101496 is wrongly required as fresh principal by
  admission, although native EntryFill already uses own committed capital.
  Admission now uses same native-only basis/4quantum tolerance; actual
  funding/equity/reserves/liquidation and old research policy unchanged.
  67 affected capital/entry cases green in aggregate66+final1; final build/
  actual no-net original replay confirm XRP stage2 admitted with unchanged
  funding debit. Final worker-only rollout22:05UTC retains BNB/LINK/XRP/
  seven other IDs/images/private hashes/control/key1/1/technical8/prefix.
  XRP actual second fill awaits next original fresh H1; no expired replay.
  Preserve compatible recover_entry/native_stop_exit decoder and exact
  original journal/consumers. See docs/bitget-demo-owned-average.md;
  private receipts infra/local/demo-owned-average/probe-*/rollout-*.
- PR133 merged0b3b306 verified. User reports missing LINK card fields;
  actual second native buy87 adds to65 ->152, not three first stages.
  Actual order priceAvg8.598 rounded, quoteVolume748.014 gives exact VWAP
  and position8.738611842106. Strict old average matcher blocks journal
  at65; worker blocked/order_reconciliation, no repeated POST.
  Own additive recover_entry binds original attempt/baseline/native ID/
  update/quantity/fee, refines unresolved price only from exact quote,
  proves full native cash/fees/margin/funding atomically. Only post-fill
  fully isolated negative target funding supported; other cases unknown.
  True fresh market source before delayed recovery; actual source clocks
  preserve entry then funding phase. Native initial-margin check uses
  actual own committed principal; proven past funding stays deducted in
  isolated equity/maintenance, no restoration/old halt clearing.
  Unchanged unknown polls no longer exhaust bounded journal.
  94 final pinned Python incl9 recovery/ledger tests and worker build green.
  Actual no-net copied prefix/recovery/full restore confirms LINK152/two/
  margin664.1345/next8.167/funding IDs27/no artificial halt/exits, SOL/XRP
  unchanged. Worker-only rollout complete; seven other IDs/images/private
  hashes/control/key1/1/technical8 retained. Actual recover_entry8268 once,
  no new attempt; native H1 catchup -> Running/execution true8281.
  Fresh original Cockpit-UID projection/TLS200/anonymous reads401 verified.
  LINK152/stages2/664.1345/frozen3333.30349287/next8.167; SOL8.7/XRP636
  stages1 unchanged, all waiting_rsi. Original browser acceptance pending.
  Private receipts infra/local/demo-link-reconciliation/rollout-*.
  Preserve all eight overlays,
  native journal/consumers/technical8 and only compatible forward images
  after new financial event. See docs/bitget-demo-entry-recovery.md.
- PR132 merged15f47ea verified; user accepts cards and requests native
  trailing protection plus activation/current unlevered gain. Own full
  position pos_loss/fill_price/Market mirrors exact kernel, modify without
  cancel/lowering, durable HMAC pending-before-POST/GET-only recovery.
  Actual native plan/child/bills/wallet proof books additive native_stop_exit
  in journal/7; never another host sell while native stop unresolved.
  After such financial event only compatible new worker images may replay.
  126 pinned Python/final9 Native/48 Node/typecheck/two builds green.
  Cockpit+worker rollout done; six other IDs/images/key1/1/private hashes/
  technical8/current journal prefix retained, eight overlays preserved.
  Actual stale latched AVAX exit914 reproduced offline; fresh quote fix
  and original5s admission reuse (no TTL renewal), CPU1. Actual ordinary
  reduce-only exit924 confirms92.7AVAX@6.602, fee-.36720324, pricePnL26.1414,
  released margin292.51004814. Final image/no-net copied full restore confirms
  closed1/net25.00072650/only XRP636@.9203, unchanged copied hash.
  Worker Running; XRP636 open, activation.9664.
  No native plan yet (XRP unprotected; AVAX already due before installation);
  first actual native SL placement/modify/execution acceptance remains
  signal-dependent. No fabricated signal/order/session for acceptance.
  Private receipts infra/local/demo-native-stops/rollout-*.
  See docs/bitget-demo-native-stops.md.
- PR131 mergedf0ef2c1 verified. User confirms working RSI and two actual
  automatic Long/isolated2x Demo entries AVAX92.7/XRP636 on20261129.
  Native journal restoration corroborates both confirmed first stages:
  average6.32/.9203, own margin292.932/292.6554; actual frozen range
 3333.30349287 each. First strategy fill acceptance DONE; later actual
  add-ons/trailed exits remain signal-dependent acceptance.
  Own signed read-only basket projection/cards add margin/frozen full
  budget/last-stage95% floor/RSI gates/exact active kernel stop and net
  cycle estimate incl.actual fees/funding + declared adverse exit costs.
  Percent denominator is actual cycle stage margin. No fabricated
  native stop order/guaranteed execution; pending estimates stay unknown.
  Original Control GET/current actor/key/epoch, private UID10003/GID10002/
 640/HMAC/domain/fresh30s reader; same native quantity/average/tick matching
  before cards. No financial reducer/journal-schema/order change.
 83 pinned Python/47 Node/full typecheck/two builds green; actual restored
  projection -> pinned browser parser green, only interop IDs synthetic.
  Cockpit+display-only worker rollout complete; six other services/images/
  original private hashes/key1/1/technical8/current journal prefix retained.
  Actual restore Running, current signed projection read by Cockpit UID,
  TLS200/control+account anonymous401. Private before/active/image receipts
  infra/local/demo-basket-positions/rollout-*. First acceptance script
  used wrong receipt field revision vs sequence; read-only final check
  corrected without repeating deployment/restart. Preserve eight overlays
  and compatible current worker state. See docs/bitget-demo-basket-positions.md.
- PR130 merged7121439, GH/fetch verified. User reports Dashboard RSI503
  while automatic Demo remains running. Actual keyless monitor confirms
  seven assets; installed private HTTP result router wrongly sends signal
  schema through wallet validator. Actual local ASGI/mTLS reproduces503.
  Own strict demo_signal_view and exact readonly response branch fix this;
  no wallet validator relaxation, order grant or rounded RSI comparisons.
  Unknown/nulls, exact seven symbols/public fields/UTC H1 clocks and
  unrounded36-digit Wilder values checked.121 pinned Python/30 Node green,
  final Executor build and actual keyless7->Python->TS projection green.
  Necessary executor-only rollout completed; seven other service IDs/images
  including active H1 worker retained, original private hashes/key1/1/
  technical8 unchanged, running native journal prefix preserved.
  TLS200/signals+account anonymous401/actual private mTLS405 verified.
  Automatic Demo remains active. Original browser RSI acceptance pending;
  no operator session or strategy order created by the fix.
  Private receipts infra/local/demo-h1-signals/response-fix-*.
  See docs/bitget-demo-h1-signals.md.
- PR129 merged6016037, GH/fetch verified. User explicitly requests full
  operative H1 worker/strategy integration. Own daemon installed20261125;
  original live Control1/all7/ceiling3, same020/Trading AEAD/current actor/
  epoch/key, only scoped RO control directory/derived key, no browser/session
  fabrication. Native plan preserves unknown Market max under approved Q50,
  real own-margin×2/full stages; current grant policy also in margin/funding.
  Native indicators progress without backdating money; actual observed day
  basis fixes native midday fill halts, old profiles unchanged. Original
  consumer/unknown-before-POST/GET-only recovery/exact reduce-only exits.
  Settings/profit epochs preserve open budgets.12 once-only native settings
  attempts confirmed by GET; transient read failure recovered.196 pinned
  Python/12 Node/full typecheck/final builds green. Actual public7-source
  market valid. Eight overlays now required incl.demo-h1-worker.
  Rollout renews Cockpit/adds own worker; six other running IDs/images,
  original private hashes/key active1/1/technical8 retained. TLS200/control
  anonymousGET+POST401. UID10003/readonly/no hostport/lognone worker.
  Actual warmup300 complete, journal13; running/execution true/waiting H1
  at20261125 15:56:09.873UTC. Actual restart15:57:15.685UTC returns running,
  journal/receipt byteidentical13. Auto Demo ACTIVE, no strategy order at
  that acceptance. Never force an entry or claim a fill before native proof.
  Preserve own native journal/consumers/profiles on fixes; after actual
  orders no rollback to older incapable worker, pause buys/manage positions.
  Private receipts infra/local/demo-h1-worker/rollout-*.
  See docs/bitget-demo-h1-worker.md.
- PR128 merged0d07c13, GH/fetch verified. User explicitly authorizes auto
  Demo and saves original signed Dashboard Start1 at20261125 13:20:31CET,
  seven candidates/ceiling3/fixed2x. Own durable consumer verifies original
  HMAC/actor/key/clock, monotonic control with immutable accepted markers,
  O_EXCL/fsync/readback per-command spend before POST; pause blocks buys,
  exact owned reduce-only exits allowed. Shared dispatcher/consumer intent
  decoder, no forged session/auth_time or technical20USDT grant reuse.
  Own read-only020 worker SQL/AEAD adapter checks current restricted LOGIN/
  actual actor/epoch/reauth/account/key.151 pinned cases84+67/final build/
  six package hashes green.020 installed under explicit start authorization
  after fixture/preflight/full private DB backup;001–019 immutable.
  Actual original Start1 -> restricted LOGIN/AEAD/three native GETs succeeds.
  User explicitly extends missing grant/Market max/pre-fill costs/older
  pending scope exception to automatic Demo only. Approved policy binds own
  account/key; startup missing grant stays unknown, other blockers strict.
  Actual approved native startup20261125 12:36:55.818UTC confirms flat and
  equity9999.91047862USDT, grant unknown/no blockers. Seven running IDs/images/
  original private hashes/technical8 unchanged, no order. Private receipts/
  backup under infra/local/demo-h1-worker/start-inspect-*. Ongoing H1 worker/
  operative control handoff/heartbeat and native strategy grid/margin/funding
  policy wiring still IN_PROGRESS. Auto Demo NOT active; do not claim it is.
  See docs/bitget-demo-worker-authorization.md.
- PR127 mergede28075e, GH/fetch verified. Native startup producers on
  feat/m1-demo-native-start-source: original Trading AEAD/actor/key snapshots/
  UID-parent-rights-IP, shared account mutex/PID/1s quota/110ms GET pacing/
  original5s cohort; fixed identity/wallet/full positions GETs only. Known
  flat single-USDT capital -> original BrokerFlatAccount; missing collateral/
  amounts remain blockers, no zero inference/foreign position adoption.
  No order admission/grant. Shared existing candle parser yields native
  trade+mark H1 frames, max3/110ms/4.5s, original300-hour window/hash/fetched
  time and24-hour slices; no cache of actor/credentials.13 new/133 affected
  pinned cases green in aggregate (wide132 + final35 incl. actor/HMAC).
  Final Executor build/four packaged source hashes/imports without net/
  mounts/keys green. Actual packaged keyless Demo probe14GET/seven symbols/
  300 hour pairs/4200 native candles valid, end20261124 21UTC; no private
  account/order acceptance claimed. Dispatcher default off; no deployment/
  actual private read/order. Original durable strategy consumer and ongoing
  worker remain IN_PROGRESS. Read-only audit retains original private hashes/
  all7 running IDs/images/technical8. See docs/bitget-demo-native-start-source.md.
- PR126 merged69dffe6, GH/fetch verified. Own current-time native worker
  bootstrap on feat/m1-demo-worker-bootstrap: flat current account/original
  wallet+position clocks, native-only first partial-day basis; old research/
  Paper midnight schemas retained. Scoped first-day admission avoids fake
  midnight cash; subsequent exact midnight binding. Journal/7 persists
  original account source +300 indicator-only H1 frames in24-hour commits;
  cash/quotes/fees/fills/profits unchanged during warmup. Original window/
  progress/full restore/lost ACK resumes next batch, current actor/key guard.
  First fresh close retains own-margin×2/native floor.13 new/295 affected
  pinned Python cases green across269+26 runs. Final Executor build/five
  packaged source hashes/bootstrap+worker imports without net/source/keys
  green; dispatch default off. Native producer/strategy consumer/ongoing
  worker remain IN_PROGRESS; no native financial genesis/order fabricated.
  See docs/bitget-demo-worker-bootstrap.md.
- Merged Dashboard control rolled out: only Cockpit renewed with tested image,
  six other running IDs/images unchanged. Original six overlays plus
  compose.demo-h1-control.yaml retained; preserve all seven on future rollouts.
  TLS200/control GET+POST/account/signals/all5 technical POST anonymous401/
  private mTLS405. Demo key active1/1/original private hashes/technical8/two
  attempts unchanged. Private before/active/rollback-image receipts in
  infra/local/demo-h1-control. Original Dashboard acceptance pending;
  worker_state not_installed truthful, no automatic Demo activation.
- PR125 mergeda2f35c6, GH/fetch verified. Own compact Dashboard control on
  feat/m1-demo-dashboard-control: existing original Session/private pilot/
  current API role+Trading metadata, strict GET/POST/Origin/CSRF, immutable
  original handle across awaits. Own signed private intent file with CAS/
  single Cockpit writer/fsync/rename/readback; persists candidates/3–7 ceiling
  and start/pause, invalidates old start on actor/epoch/connection/key change.
  No credentials/session tokens saved. Start reports requested, not running;
  worker_state not_installed/execution false, not a broker approval. Pause
  retains saved settings; status-only recovery after unknown POST.11 new/
  41 affected pinned Node cases and full typecheck green; own default-off
  Cockpit-only control overlay, no migration/dependency/native request/order/
  service change. Final pinned Cockpit build and packaged actual Next GET/
  POST default-off checks without network/source/credential mounts green.
  Read-only audit retains original private hashes/all7 running IDs/images/
  technical8. H1 worker/native admission/
  strategy consumer remain IN_PROGRESS. See
  docs/bitget-demo-dashboard-control.md.
- PR124 mergedc25c767, GH/fetch verified. Own joint order/funding recovery on
  feat/m1-demo-order-funding-recovery: complete original native order/bills/
  account proof, exact persisted attempt baseline, cumulative order clock,
  current actor/key and one journal settle_order_funding commit. Supports
  terminal buy/exit with funding on other owned baskets and full own close
  with concurrent target funding. Full close records exact net cash/PnL/
  gross funding; original debit pool stays explicitly unallocated. Gross
  payments bound possible wallet cost only; Q44 own profit must cover any
  possible overrun, otherwise cost decision remains pending (no presumed
  budget breach). Q45 actual-wallet-spend retained. No fabricated wallet/isolated
  split or target buy margin. Target funding on buys/partial exits remains
  pending absent independent capital allocation evidence. Journal/6 stores
  all hashed bill IDs + original financial coverage atomically; full restore/
  lost ACK GET-only/no resend, no old/2–/5 adoption; technical8 separate.
  20 new/454 distinct affected pinned Python cases green in aggregate:
  wide453 + final88 incl. unknown-pool reserve decision. Real journal/restore/
  AEAD/HMAC/native packet/reducers, synthetic actor/broker/consumer. Final
  pinned Executor build/import/ten packaged source hashes green without
  network/source mounts/credentials. Read-only
  audit: original private hashes/all7 running container/image IDs unchanged,
  technical8. Default dispatch off; no actual order/service change. Original
  H1 worker/start-pause/native admission and unresolved target allocation
  remain IN_PROGRESS; no automatic Demo activation. See
  docs/bitget-demo-order-funding-settlement.md.
- PR123 merged8d78526, GH/fetch verified. Own native monetary funding on
  feat/m1-demo-basket-native-funding: original read-only scope permits only
  wallet/positions/complete bills GETs, cannot receive order approval/POST.
  Actual contract_settle_fee amounts + signed cumulative position funding +
  wallet excluding UPL prove actual cash versus isolated changes. Quantity/
  cycles/stages/principal/leverage unchanged; gross paid and net funding
  distinct. Native-only BrokerFundingBasket tracks wallet funding cost,
  counted once in own reserve without imaginary restoration backing; legacy
  basket layout/rate settlements retain old behavior. Journal/5 persists
  original continuous window and all hashed bill IDs in one atomic command,
  actual recognition/native settlement clocks separate, complete order
  financial snapshot end retained (never later pagination/recognition time).
  Whole product/counters/cash mismatches/foreign activity/incomplete pages
  do not advance cursor.22 new/434 distinct affected pinned Python cases
  green in aggregate: wide433 + final68 including mixed gross/net case.
  Real files/restore/AEAD/HMAC, synthetic actor/native ports. Final pinned
  Executor build/import/eleven packaged source hashes green without network/
  mounts/credentials. Read-only audit
  retains all original private hashes/all7 running container/image IDs and
  technical journal8. Default dispatch off; no actual account/order/service
  change. Original strategy start/pause/worker and combined pending-order
  funding recovery remain IN_PROGRESS; no automatic Demo activation. See
  docs/bitget-demo-basket-funding.md.
- PR122 mergedeada41c, GH/fetch verified. Own Basket reduce-only exits on
  feat/m1-demo-basket-native-exits: shared single pending entry/exit book,
  exact owned remainder/cycle/fixed2x, fresh5s strategy stop; no RSI/buy-budget
  admission for exit. Ordinary exits cannot settle liquidation. Own ivx
  intent/exit-purpose, native Market sell/reduceOnlyYES, original clientOid
  GET-only recovery even missing ACK ID. Durable baseline/attempt before POST;
  before cash/margin/funding/fees/PnL must match owned ledger. Complete native
  sell bills + wallet excluding UPL + allocated-margin release + whole product
  confirm actual PnL/fees/remaining or flat. Unknowns/foreign activity remain
  pending; terminal partial books actual fraction, preserves remainder;
  full confirmed close resets only next-cycle RSI confirmation. Journal/4
  full entry+exit replay, no automatic old/2-/3 adoption, actual technical8
  separate.20 new/351 distinct affected pinned Python cases green; real
  IO/restore/AEAD/HMAC, synthetic actor/native/consumer ports. Final pinned
  Executor build/import/six packaged source hashes green without network/
  source mounts/credentials; default dispatch off. Read-only audit:
  original private hashes and all7 running container/image IDs unchanged,
  technical8. Native strategy admission/funding/worker/start-pause issuer
  remain IN_PROGRESS; automatic trading not activated. See
  docs/bitget-demo-basket-exits.md.
- PR121 merged7f69226, GH/fetch verified. Own native margin producer on
  feat/m1-demo-basket-margin-reconciliation: fixed signed wallet/positions/
  full bills GETs, exact before-image persisted in attempt_with_margin,
  native allocated-margin delta corroborated with account occupied margin/
  cash excluding UPL/order fees/position fees and unchanged other baskets.
  No aggregate marginSize or qty×VWAP/2 used as a substituted debit; latter
  only sanity check. Unknowns/funding/adjustments/transfers remain pending;
  final actor/credential guard retained. Every nonempty bill cursor incl.
  short page continues until empty terminal; max8/30day/110ms/source5s.
  Journal/3 owns durable baseline/clock/digests and full restore;
  no auto adoption /2, actual technical8 untouched.16 new/331 distinct
  affected pinned cases green in aggregate; wide330 had one inconsistent
  Other-Basket fixture, corrected with final77 cases incl. native clock skew.
  Final pinned Executor build/packaged import+source hashes green, default
  dispatch off. Read-only audit: all original private hashes and seven running
  container/image IDs unchanged; technical8 retained. No new dependency/migration/
  frontend/operative route/native order/running service change.
  Actual admission/max/strategy issuer/consumer/full exits+funding worker
  and original Dashboard start remain IN_PROGRESS. See docs/bitget-demo-basket-margin.md.
- PR120 merged97241f9, GH/fetch verified. User explicitly requests operative
  automatic Demo start via Dashboard and current RSI. On
  feat/m1-demo-start-readiness add own authenticated public Demo H1 monitor:
  seven candidates/300 completed contiguous bars/shared Decimal Wilder,
  current bar excluded, original source times/hour cache and per-asset unknown.
  Original Read/session/actor/metadata/mTLS/current Trading snapshots before/
  after; no broker decrypt/account mutex/order authority. Actual launcher
  account_read retained. UI threshold distance/first confirmations/H1 clock,
  existing positions never invent last-buy from average. Dashboard explicitly
  says auto not started; disabled button is status only, not operative grant.
  13 new/87 affected pinned Python and11 new/40 Node cases green; source BTC
  keyless GET proves RSI44.9084789 at20261124 13UTC close60403.5.
  Full pinned typecheck/final two builds green. Packaged keyless collector
  confirms all7 and actual Python→TS output; synthetic contract identity only,
  no native account authorization claim. Signals also actual Node mTLS tested.
  Authorized rollout2db8a86 completed: Cockpit+Executor renewed/five unchanged,
  all6 overlays/flags, credential active1/1 and all original private hashes
  identical; technical journal8/two dispatches retained. TLS200/new signals
  and account/five technical POSTs anonymous401/actual private mTLS405.
  Healthy/UID10003/readonly/no ports/log none/restarts0. Private receipts in
  infra/local/demo-h1-signals/rollout-*. Original Dashboard acceptance asked/
  pending, no fabricated OIDC/context or deployment order.
  Actual margin/admission/own strategy
  issuer/consumer/full worker including exits+funding still IN_PROGRESS.
  See docs/bitget-demo-h1-signals.md; do not claim activated automatic trading.
- PR119 mergede6e5b46, GH/fetch verified. Own native Basket Market bridge
  on feat/m1-demo-basket-native-orders: separate7-symbol/fixed2x/own-margin
  sizing, stable ivb clientOid, Market buy/no price/no force/NO reduce.
  Own approval/packet domain, actual Trading AEAD/HMAC/current credential/
  native identity checks, journal unknown prefix before POST and GET-only
  restart; ACK never books fill. Whole-product quantity/profile/weighted
  average checks (native reported unit capped at frozen tick).
  Native ID+created digest/update clock persist in pending observation;
  Basket journal/2 rejects automatic /1 adoption. Original technical8
  ledger untouched. Stage margin evidence separately source/order/quantity/
  freshness bound; no marginSize or qty×price inference as native cash.
  18 new/263 distinct pinned Python cases green; actual encrypted files/
  HMAC/journal/full restore, native/actor/consumer/margin ports synthetic.
  First wide run had one missing worker test source path, corrected with
  final38 Native+Worker cases green. Executor includes Trading source;
  pinned build/packaged import green. No dependency/migration/frontend/
  running service change, new actual native call/order or installed route.
  Default off; operative native admission/margin source, own strategy
  issuer/consumer, worker/original Dashboard start follow. Preserve six
  overlays and actual original technical revision8. See docs/bitget-demo-basket-native-orders.md.
- PR118 mergedfa7f922, GH/fetch verified. Own H1 Basket journal on
  feat/m1-demo-basket-journal folds exact original H1 book from flat genesis.
  Separate Demo/profile/UUID/header/command/hashchain and external minimum
  receipt; original Capital/Paper/technical journals unchanged.
  Persist/fsync attempt before injected sender; no fill from ACK, no resend
  after marker/restart/unknown ACK. Native observation requires original
  recorded attempt. Unsent preparation may cancel without stage, ID retained;
  attempted exposure cannot discard. Original30s H1 signal never renewed.
  Private600/UID/nlink/exclusive writer/RLock/PID/inode/generation guards,
  unknown write stops state/receipt; full original-prefix replay before recovery.
  Actual file/thread/child-exit tests, synthetic send/auth/Broker ports only.
  22 new/177 distinct pinned Python cases/82 subtests green in117.84s.
  No operative sender, strategy grant issuer, Dashboard route, native request
  or deployment. Preserve technical revision8 and six overlays. Next native
  source/order/current credential+actor/own original strategy consent and
  actual stage margin debit reconciliation. See docs/bitget-demo-basket-journal.md.
- PR117 merged89a511c, GH/fetch verified. Technical native BTC roundtrip
  complete; next H1 bridge on feat/m1-demo-h1-basket-entries.
  Own immutable broker-entry reducer uses original H1 RSI/capital admission,
  fixed basket2x/stage own-margin×leverage and full quantity floor.
  Actual terminal quantity/VWAP/confirmed stage margin/signed fee feed the
  shared economic core, not Paper full-fill simulation. Pending cumulative
  partials/unknown fee/margin/position/rebate stop further entry planning;
  terminal partial consumes one stage, unfilled cancellation no stage and
  command cannot be reused. Market slippage/overrun and between-tick VWAP
  remain truthful, no post-dispatch stale-signal denial. Native max requires
  explicit splitting rather than shrinking a stage.21 new pinned cases:
  all5 real RSI stages/manual6, actual last-fill drop, capacity,6/8 warning
  buys, partial/duplicate/unknown/actual unsafe evidence. Combined155 distinct
  pinned Python cases/69 subtests green in104.71s.
  Pure domain state only; durable own Basket journal/native source/order
  adapter/original Dashboard strategy start follow. No operative runtime
  or actual broker request added. Preserve original technical revision8
  outbox/consents and all six overlays. See docs/bitget-demo-h1-basket-entries.md.
- Own BTC Demo close on feat/m1-demo-market-close continues confirmed
  original opening. Own close prepare/submit HMAC/consent purposes and
  exact journal-filled quantity, fresh full native quantity/entry/profile/
  all5 pending checks. Same outbox/once consumer/unknown-before-POST;
  at most one close attempt, no opening rearm or journal rewrite.
  Growing close notional is allowed only for reduce_long; open cap unchanged.
  GET-only original clientOid recovery handles missing reduce-only ACK ID;
  latest selects unambiguous newest dispatch across open/close.
  Fresh original3-GET settlement shows fees/wallet/count/source; filled +
  matched + known flat collateral required for completed close. Partial/
  unknown remain visible. Local actual ASGI/Node mTLS and AEAD/journal
  tests use synthetic native/actor ports. Native closing awaits original
  Dashboard consent; no operator session/context fabrication.
  173 distinct affected Python/75 pinned Node/full typecheck/final two
  production builds green. Actual original journal still revision4;
  necessary Demo-test rollout follows. Before-close old image rollback
  only; after close journal commands preserve state and use compatible fix.
  Final actual launcher closure test catches old3-action forwarding list;
  production closure now uses exact own Market TARGETS, rejects unknown/
  uninstalled actions. Actual ASGI close runs through same launcher closure;
  focused70 launcher/HTTP/Market cases green, Executor rebuilt. Necessary
  executor-only correction completed after first rollout; original journal4 retained.
  Rollout complete: first Cockpit+Executor/five unchanged, final0ad9681
  Executor-only/six unchanged. Original6 overlays, key active1/1 and all
  journal/registry/consent filehashes identical, revision4/open only.
  TLS200/all5 anonymous POST401/private mTLS405; transient initial readiness
  probe subsequently verified, active private receipt completed without
  redeployment. Healthy Cockpit, readonly UID10003/no ports/log none/restarts0.
  PR117 prepared; original Dashboard close/observe requested, native close
  acceptance pending. No deployment broker order or fabricated session.
  User original close subsequently succeeded: complete fill and flat
  confirmed. Read-only original journal/checkpoint hashchain revision8:
  prepare2/dispatch2/ack2/observation2, consumed grants2. Exactly0.0003BTC
  open61425.7/fee-0.01105662, reduce_long close61207/fee-0.01101726.
  Actual observe+fresh settlement completed3822ms/native200/00000/no error.
  No native request or ledger rewrite by acceptance audit; concrete equity
  value not reported, no synthetic PnL/cash attestation. Technical roundtrip
  DONE; next operative H1/own-margin×leverage/basket integration READY.
  See docs/bitget-demo-market-close.md.
- User reaffirms Q42 on2026-11-24: every planned basket-stage amount is
  own-capital margin; order notional = stage capital × fixed basket leverage,
  quantity floored to native grid. Existing capital/Paper entry_quantity
  implements this. Do not divide stage amounts by leverage or reuse the
  separate technical20USDT-notional test sizing for strategy orders.
  Actual test18.42771USDT notional/2 =9.213855USDT margin before costs was
  intentional. Fees/funding remain separately budgeted. See
  docs/bitget-demo-small-test-policy.md.
- PR116 mergedc336f86, GH/fetch verified. User confirms first actual BTC
  Demo Market open and native screenshot:0.0003BTC, isolated/one-way2x,
  filled average61425.7USDT, reported signed fee-0.01105662USDT, position
  match confirmed. Read-only durable journal/checkpoint hashchain verified:
  revision4, exactly prepare1/dispatch1/ack1/observation1 and consumed
  grant1; last observation matches all user values. Actual private observe
  completed2132ms/native200/00000/no error. No new broker request, order,
  state rewrite or service change during this acceptance audit.
  Single opening acceptance DONE; next READY is exact owned-position
  reduce-only Market close with separate confirmation, retained once-only
  journal and actual flat/fee/balance reconciliation. Automatic H1 basket
  execution follows the completed open/close test; live remains disabled.
- PR115 merged3ae310e, GH/fetch verified. First original user Market action
  fails before executor entry: own diagnostic absent, original preview
  completed11 GETs/3641ms/native200/00000, all three state children empty,
  journal0. Installed Next16.4.5 derives initURL from internal HOSTNAME/port
  behind public Caddy; own Market route and consent signer incorrectly
  compared request.url.origin with public origin. Remove that comparison,
  retain fixed browser Origin/same-origin/CSRF/exact path+query+hash/current
  session/actor/metadata and canonical public signed origin. Regression
  reproduces503 before fix and passes prepare/submit/observe after fix,
  including forged browser headers.73 affected pinned Node cases/full
  typecheck/final Cockpit build green. Cockpit-only authorized rollout
  of861091d completed; six other IDs, Demo active1/1 and empty test journal
  unchanged. TLS200/all3 anonymous POST401/private mTLS405 checked,
  all six overlays and private before/active/rollback receipts retained.
  PR116 prepared; native test acceptance needs original Dashboard request.
  Small-host builds: final768MiB heap/typecheck23.5s with no concurrent heavy
  checker succeeded; prior512MiB build with concurrent checker stalled
  during typecheck94min before reporting the already-corrected test type.
- PR114 merged563d49c, GH/fetch verified. User explicitly requests actual
  Demo test start. Own operative Next/private mTLS prepare/submit/observe
  routes, original Session/CSRF/current API role/metadata/private material
  guards, separate short prepare/observe domains and exact Market consent.
  Original11-GET native source/5s/max3/110ms and actual fresh Trading store/
  AEAD retained. Source-only authorized GET decrypt precedes POST consumer;
  persistent consume precedes POST-bound lease and unknown journal prefix.
  Own UID10003 original registry/outbox/consumer state, partial bootstrap
  terminal, max16 preparations, exactly one attempted test, GET-only latest
  recovery across restarts. Actual fill/fee/position projection; no ACK fill
  inference or resend. Both own flags default off. 134 pinned Python/72 Node/
  full typecheck green; actual local ASGI/mTLS with real pacing and files/
  AEAD; actor/DB port/native replies synthetic. Own private state directories
  prepared; no actual credentials/session/broker call fabricated.
  User-approved necessary rollout follows builds; actual test requires the
  user's original Dashboard session. Preserve new market-test overlay
  alongside all five existing overlays once activated. See
  docs/bitget-demo-market-runtime.md.
- Operative Market rollout of199b1fc completed under explicit Demo-test
  start authorization. Both final pinned images/source hash verified; only
  Cockpit/Executor renewed, five service IDs unchanged. Original five
  overlays+market-test retained, both own test flags1. Cockpit healthy,
  Executor readonly/UID10003/no hostport/log none/restarts0; Demo active1/1.
  TLS200/account+market anonymous401/all3 POST anonymous401/private mTLS405.
  Private before/active/rollback-image receipts retained under
  infra/local/demo-market-test/rollout-*. No broker order by deployment.
  Original user Dashboard prepare→once submit→observe requested; actual
  private/native acceptance pending. Do not invent operator OIDC/session
  context or automatically repeat an unconfirmed POST.
- PR113 mergedac1246b, GH/fetch verified. User explicitly approves the small
  technical Demo exception and chooses Market, also for future strategy.
  Own BTCMarketIntent/grid/preview preserves unknown maxMarketOrderQty;
  1% planning buffer/base-quantity floor, estimated20USDT/2x, no guaranteed
  realized cap. Own Market consent kind/audience/URI rejects Limit/Read/Key
  tokens. Exact Market POST has no price/force; distinct journal codec,
  unknown-before-POST/no resend and actual worse-price/partial fills survive
  restore. Native admission still requires original current actor/key/
  UID/parent/quota/time,10k/flat, all5 empty complete pending families and
  isolated/one-way/2x BTC; only approved unknown grant/max/costs/older scope
  accepted. Original source5s/cohort5s/max3/paced110ms/11GETs retained.
  Dashboard requests own btc-market preview and labels estimates correctly.
  215 pinned Python/27 Node/typecheck/final Cockpit+Executor builds green;
  actual unchanged pinned Node→Python→consumer→AEAD/journal→synthetic ACK.
  Public native Demo probe0.0003BTC/18.38613USDT/9.193065 margin, market max
  still unknown; exactly2 keyless GETs. Single Frontend build512MiB/one worker
  completed on small host. Synthetic private broker/actor only, actual local
  mTLS/AEAD/registry journal. No operative order
  routes/registry/consumer installed, deployment or actual order. Next
  operative original-context source/issuer, persistent setup, submit/observe
  route and actual single Demo test. See docs/bitget-demo-btc-market-test.md
  and docs/bitget-demo-small-test-policy.md; D-151 supersedes pending D-150 policy.
- PR112 mergeddc879b3, GH/fetch verified. Own BTC-test BFF/Python consent
  implemented: original POST/Origin/CSRF/session + independent live role/
  metadata before/after awaits, body16KiB/10s, admission8 before awaits.
  Own kind/audience/URI,15s exact body/intent/outbox/credential binding.
  Issuer validates original independently supplied context and two current
  Trading snapshots without decrypting; durable consumer precedes AEAD/POST.
  BTC-only/open-from-zero/fixed2x/20USDT; old Read/Key domains preserved.
  197 distinct pinned Python/23 Node/typecheck/Executor build/import green;
  actual unchanged Node packet→Python issuer→consumer→AEAD/outbox→synthetic ACK.
  Synthetic auth/actor/native replies only; no operative routes, native orders,
  frontend rebuild, migration/key/dependency/service change. Native accountguard/
  registry/handlers still need installation; unknown grant/max/costs/older scope
  remain binding. Concrete bounded technical-test exception proposed for user
  decision only, not implemented/activated. See docs/bitget-demo-btc-order-consent.md
  and docs/bitget-demo-small-test-policy.md.
- PR111 mergedbf5ddbe, GH/fetch verified; user requests small BTC Demo test.
  Grant fix rolled out with verified packaged image/source, only Executor
  recreated, six other services unchanged. Original five overlays/env and
  private rollback/before/active receipts retained in infra/local/demo-btc-grant-source.
  TLS200/all3 anonymous variants401/private mTLS405, active key1/1 unchanged.
  Original fresh Dashboard read completed:11 GETs/3952ms/native200/00000,
  grant_source=unconfirmed; user confirms Bonus/native max still unknown.
  Neither native account source supplied grant; no numeric zero inferred.
  DurableDemoOrderConsumer adds actual O_EXCL/fsync/readback consumption of
  a trusted issuer's exact approval before dispatcher AEAD. Private original
  root/UID/inode/PID/actor checks, concurrency/restart/partial-file denial.
  185 pinned Python cases and Executor build green; synthetic consent/native
  replies only. No operative issuer/accountguard/registry/HTTP route installed,
  no order. Public Demo limits still empty, generic maker/taker rates present;
  native max/personal costs/older scope remain open. See docs/bitget-demo-order-consumer.md.
- PR110 mergeda532e07, GH/fetch verified. User's original BTC preview at
  20261123 12:23:39 confirms isolated/one-way/2x matches, all5 pending zero.
  Grant remains unknown in wallet list; native max/costs/older scope still open.
  On fix/m1-demo-btc-grant-source, reconcile documented grant from the already
  guarded BTC single-account GET with wallet list. Missing list value can use
  confirmed BTC value; conflicting known values reject whole report, positive
  grant remains collateral blocker, both absent stay unknown. Shared wallet
  checks unchanged; no extra GET/clock renewal/public fields/order authority.
  Private source enum only.176 pinned Python cases and Executor build green,
  no frontend rebuild; rollout completed above, native fallback acceptance open.
  See docs/bitget-demo-btc-test-preview.md.
- PR108 mergedad32086, verified ancestor of current branch
  feat/m1-demo-btc-test-preview. User confirms manual BTC profile preparation.
  New Dashboard/Portfolio BTC preview over existing session/metadata/mTLS/
  Trading AEAD: BTC-only config, full positions/all5 pending families, two
  fixed public Demo market GETs without keys. Max3/paced110ms/original5s
  guards retained;11 initial GETs. Exact20USDT-notional/2x preview only,
  explicit missing wallet fields/native max; no write/outbox/order authority.
  167 Python/47 pinned Node/typecheck green; actual synthetic ASGI/Node mTLS,
  original Python→TS report interop on Host Node26.13.0 also green.
  Final pinned Cockpit/Executor builds green. Actual public Demo market probe
  valid:0.0003BTC/18.4557USDT-notional/9.22785USDT margin, native maximum unknown.
  PR109 merged6d741a3, GH/fetch/ancestor and packaged source hashes verified.
  User confirms merge after announced deployment; rollout completed with
  exact tested Cockpit/Executor image IDs, original5 overlays/env retained.
  Only two services recreated, five other running container IDs unchanged;
  Cockpit healthy/restarts0, executor readonly/no host ports/no logs/restarts0.
  Public TLS200/all3 anonymous account variants401/actual private mTLS405;
  Demo credential still active/revision1/storage1. Private original-image
  rollback/before/active receipts in infra/local/demo-btc-test-preview/rollout-*.
  Original private BTC read completed:11 GETs/4044ms/native200/00000,
  user confirms visible actual proposal0.0003BTC/61482.7 limit/
  18.44481 notional/9.222405 margin. All5 pending families zero in report.
  First BTC isolated/Hedge/2x; later user preview confirms one-way/2x matches.
  Grant is unconfirmed (visible Bonusguthaben); native maximum also unknown.
  No inferred zero/limit, costs/older scope/order grant remain open; no order.
  Frontend optimization reported432.8min on small host; evaluate builder
  resource pressure/off-host build before bigger Frontend work.
  See docs/bitget-demo-btc-test-preview.md.
- PR107 merged1dcf8a3. User retry proved startup serial latency failure:
  XRPUSDT after tenth GET,5265ms, native200/00000; no rights/key failure.
  Fix on fix/m1-demo-startup-read overlaps seven configs/five order families
  with at most3 workers, paced starts110ms, actual fresh actor/storage guards
  before/after every GET and unchanged source/cohort5s. Identity/wallet/positions
  still precede parallel reads; paginated families stay sequential internally.
  Joined/cancelled workers cannot publish partial results; stable report order.
  Second original retry: normal_plan parse/13 GETs/4371ms/native200/00000;
  private fixed shape proves entrustedList:null,endId:null. Startup-only
  adapter accepts exactly these two null fields as empty terminal page,
  preserves original source clock and prior orders; missing/extra/cursor
  variants still reject. Old _pages/Read contract unchanged.
  All15 GETs subsequently reached5246ms: remove the config/pending group
  barrier with one continuous queue, still max3 workers and stable projection.
  161 pinned offline tests green, including actual barrier/event coverage,
  latency/revocation/duplicate/restore.
  Final Executor build green; necessary fix rolled out with actual mTLS405,
  healthy Cockpit and unchanged other container IDs, original overlays retained.
  Rollout within existing explicit startup deployment approval;
  Original user startup read now completed:15 native GETs/4551ms/200/00000,
  private diagnostic completed/no error. User confirms visible report:
  per-coin Cross/Hedge/10x (BTC isolated) differs from target isolated/one-way/2x.
  Unknown coupon/grant/assetMode now maps to wallet_unknown instead of
  asserting wallet_collateral; actual nonzero amounts/union remain blocked.
  Older-order scope/costs/execution flags remain false.
  No frontend/Key/DB/order change.
- PR106 merged30ccdbe, user explicitly approved startup rollout. Tested images
  recreated only Cockpit/Trading-executor; five other running services unchanged.
  TLS200/both anonymous read401/actual private mTLS405, active key1/1 intact.
  Private deployment receipts in infra/local/demo-startup-check/rollout-*.
  User startup read failed; private numeric stage/count/timing diagnostics
  deployed as necessary rollout fix; retry proves serial cohort timeout, see fix above.
  Own disabled order core and public BTC preview on feat/m1-demo-order-dispatch:
  existing registered outbox + actual sealed Trading provider, exact injected
  durable order consumer/account guard required; no operative grant adapter
  or HTTP/BFF order route. Unknown-before-POST, no resend, GET-only recovery,
  retained partial fills/unknown fees. Public Demo maxOrderQty actually empty:
  preview-only grid preserves unknown;20USDT notional/2x proposed technical test.
  No native orders, actual outbox setup, budget/strategy/migration change.
  149 pinned offline cases green, including actual child-exit/restore and AEAD.
  Final pinned Executor build green; no frontend rebuild or order activation.
  See docs/bitget-demo-order-dispatch.md.
- 20261122 Demo startup inspection on feat/m1-demo-startup-check: manual
  Dashboard/Portfolio check over original session/Trading AEAD/mTLS, numeric
  cache bypass. Fixed identity/wallet/positions/seven configs/five pending
  families; monotonic bounded pagination, source5s/cohort5s, GET spacing110ms.
  Original user-declared10k/flat initial test comparison, per-coin2x/isolated/
  one-way/single settings and unknowns/counts shown. No native/raw IDs/secrets.
  Current official native pending window3months: page completion is not older
  coverage. Report flags pending_scope/costs/execution always false.
  50 pinned Node/53 Python including actual synthetic Node/ASGI mTLS and AEAD
  green; typecheck/full Compose/pinned Cockpit+Executor builds green.
  No orders/native whole-account acceptance. Rollout approved/completed;
  actual startup failure diagnosis pending. Dispatcher/exact
  small approved test and H1/five-buy/3-basket wiring follow.
  See docs/bitget-demo-startup-check.md.
- PR104 mergedbfd32ae; user explicitly approved and completed Demo sync rollout
  20261122. Both sync flags active, Cockpit healthy and executor running with
  zero restarts; public TLS200/account anonymous401, actual private mTLS wrong
  MAC403. Existing Demo credential active/revision1/storage1 unchanged.
  Preserve compose.demo-account-sync.yaml alongside Public/Paper/Demo-Trading/
  Admin-Mail overlays on future deployments. Private deployment-before/active
  receipts in infra/local/demo-account-sync; old image tags unavailable,
  documented rollback disables sync overlay using default-off tested images.
  Native wallet/position acceptance still awaits valid Dashboard session.
  See docs/bitget-demo-account-sync.md.
- Demo account sync on feat/m1-demo-account-sync: own default-off read purpose
  over existing private Trading mTLS/018 AEAD. Original session/current actor/
  epoch/metadata before and after reads and numeric-only25s cache; private
  fixed three signed Demo GETs, UID/parent/rights/IP and5s cohort guards.
  Same native registration limiter, no retry/orders/migration/dependencies.
  Dashboard/Portfolio USDT equity/available/UPL/locked and full positions,
  source time,30s visible-tab refresh and manual update; unknown stays unknown.
  60 pinned Node/42 Python cases, typecheck/full Compose validation and final
  pinned Cockpit+Demo executor builds green.
  Native probe stopped before HTTP at expired original registration session;
  no invented auth/session and no actual balance acceptance claimed.
  Production rollout completed; user confirms funded10k Dashboard read.
  See docs/bitget-demo-account-sync.md.
- PR102 merged20e3885, actual Demo Trading registration completed20261121.
  Own account active/revision1/storage1, encrypted envelope present; matching
  completed019 audit and native200/00000 accepted, UID/parent both match.
  Six failed attempts retained. Required UI rights: Futures Orders + Holdings
  and Spot Trade RW (coow/cpow/stow); Margin Trade off. Earlier key lacked cpow.
  Private original manifest had displayed account UID as native Demo UID and
  parent0. Fresh strict native receipt proved its parent equals user-confirmed
  account UID. With empty account/target UID registry and failed original
  command verified, operator backed up original and changed only broker_uid/
  parent_uid. Signing/KEK/mTLS/actor/account unchanged, no DB rewrite or replay.
  Private identity-corrections backup/applied receipt retained. Own executor
  restarted; actual mTLS405, API/Cockpit healthy/restarts0. User confirms success.
  Diagnostics37 pinned offline cases remain green; no runtime code/migration
  change this step. Attachments excluded from Git/Docker build context.
  Next native whole-account/cost/latency/quota acceptance before Demo orders;
  registration itself gives no order/account-balance acceptance.
  See docs/bitget-demo-trading-runtime.md.
- Admin SMTP/email on feat/m1-admin-email-settings, user-requested regular
  confirmation (chat exception declined). Own explicit single-admin manifest
  and SMTP AEAD key, current OIDC/UID/tenant/epoch/owner + fresh MFA/SameOrigin/
  CSRF; no broad Owner-admin grant. Approved-host implicit TLS465/public DNS
  pin/AUTH, no retries. Durable pending/8-digit code10min/5 tries/epoch-bound
  verified receipt; manual original600s Passkey issuer reads real24h proof.
  25 pinned Node/3 offline mocked issuer cases/typecheck/pinned build green.
  Actual private UID10002 setup and native provider TLS220 verified, no login/
  email/password/ticket/DB/service/dependency/broker activation. Real issuer
  denial probe rejected by auto-review as potentially issuing/sending tickets;
  not executed, no bypass. Actual issue requires explicit user authorization.
  PR99 merged055e624; user explicitly approved public Admin rollout and first
  ticket/email after actual code confirmation. SMTP overlay active; healthy
  Cockpit, public TLS200/admin401/Demo401 checked, existing Paper/Demo retained.
  PR100 merged; private before/active receipts retained. User completed actual
  SMTP setup/email code; current epoch-bound verified proof read offline.
  First real600s ticket issued and SMTP handoff acknowledged20261121 under
  explicit user request. Private ticket/pending-to-ack receipt retained; no
  token/password/code exposed. Helper Docker stdin corrected with --interactive,
  exact delivery ACK required;4 offline cases plus actual offline Node passed.
  First failed attempt created no ticket artifacts; user confirms successful
  Passkey registration and subsequent Demo credential registration.
  See docs/admin-email-settings.md.
- PR97 merged7e5bb9a, GH/fetch verified; user explicitly approved Demo rollout.
  Normal001–019 original checksums verified after fresh private backup.
  Exact Demo account/credential LOGIN bound, native executor/private mTLS and
  public API/Cockpit active; retained public+paper-preview overlays.
  Rollout fixes on fix/m1-demo-runtime-rollout: exact SCRAM/TLS HBA entry for
  investalo_demo_trading_credential plus public API_PASSKEY_ORIGIN.
  Healthy API/Cockpit, private no-port/no-log executor; actual mTLS405,
  public TLS-valid page200/start401, six actual API routes reject unauthenticated
  requests. Private rollout-active.json retained. No actual broker keys,
  native Bitget requests or orders. User has no current Passkey and confirms
  email approval not done; chat exception declined. User requests regular email
  confirmation and Dashboard Admin SMTP settings: info@investalo.de,
  mail.all4everyone.de/SSL/user+password, secret to be entered in Dashboard.
  Never attest email approval that did not occur. See docs/bitget-demo-trading-runtime.md.
- PR96 merged4f664f6, GH/fetch verified. IP-009/IP-015 operative Demo runtime
  on feat/m1-demo-trading-runtime composes existing browser/Passkey/mTLS/019018.
  Own create-only private setup prepared for confirmed user UID; user reports
  Demo IP binding unavailable. Explicit unavailable_in_demo accepts only empty
  native whitelist, records no verified IP binding; single_ip/old profiles intact.
  One fixed native identity GET validates UID/parent/allowed RW rights/clock;
  no orders. Own signing/KEK/TLS/restricted DB LOGIN, single process/UID.
  81 pinned Node/10 Python21 subtests plus37 existing PG/transport green;
  typecheck/pinned images/actual UID10002 private identity checked. Normal013–019
  preflight fully rolled back,001–012 retained; private config only, no real keys
  or native HTTP, DB account binding or normal services changed. Concrete
  backup/migrate/bind/overlay rollout requires user production approval after
  merge. See docs/bitget-demo-trading-runtime.md; native account/order/cost
  acceptance and actual Demo dispatcher follow key registration.
- PR95 merged:05a7f0a ancestor of origin/main, GH/fetch verified.
  IP-009/IP-015 on feat/m1-demo-trading-acceptance: own combined isolated
  actual HTTPS/BFF-P256/API/PG018019/AEAD/restricted Python-mTLS executor.
  Fresh synthetic actors/accounts/CA/signing/KEK and own fixed canary intake;
  exact --synthetic-demo-trading/config type rejects old opt-in/schema/keys.
  Separate private roots/networks/services; shared Read/Trading fixture lock.
  Register parallel handle once; actual executor restart; keyless revoke1/1
  to1/2 retains ciphertext/rights. Missing ACK after successful commit retains
  completed/active and never retries. Independent original OIDC/body/JTI/
  final-lock-completion xid/profile/rights/UID/decrypt evidence; Read AES-GCM
  cannot open Trading with same KEK. Actual449 checks (Node246/audit71/host132)
  passed; receiptsha977070ea72698a33cf1b9f261788922cf6a3948b9b25a98727ac9797cab02fa9,
  run eddf1d23-811d-4793-8c47-e16f0f3eb5da.48 pinned guard/transport cases/
  57 subtests and packed Node typecheck green. Original fixture LOGIN binding
  CAS restored; append-only evidence/roots retained, only own containers stopped.
  Fixture001–019/development unchanged; no dependencies/migrations/normal
  services/actual keys/native HTTP/orders/backtests/public/live/AI activation.
  Synthetic original session and broker UID/parent/IP/rights/provenance;
  own actual HTTP adapter server, no physical browser/Next/OIDC/native claim.
  Public runtime fixed false. Next separate operative Trading runtime/private
  identities/native provenance/account/cost/latency/quota setup, then rollout.
  Never remove synthetic guards for real intake. See docs/bitget-demo-trading-acceptance.md.
- PR94 merged:f1b376a ancestor of origin/main, GH/fetch verified.
  IP-009/IP-015 on feat/m1-demo-trading-dashboard: own Trading metadata/
  proof/token/consent/BFF/browser/controller/form/private identity/provider/
  mTLS-client and own page/three Next POSTs over018/019. Original sessions/
  factor/actor/metadata bound before/after awaits; admission before awaits,
  once-only handles exclude body/triple/JWT. Own eight-field canonical rights;
  post-revoke readback preserves exact list. Separate consent/kind/audience/
  paths/identity schema. Both Python listeners select Trading only from exact
  trusted own Application type; Normal/Read defaults unchanged.
  352 new Node/9 new Python;1266 Node+122 Python=1388 distinct cases/79
  Python subtests plus121 TS/Jose/Python assertions green. Pinned Node24.22.2/
  Python3.14.10, actual P256/SSR/files/loopback mTLS/PG/AEAD with synthetic
  keys/identities/API verdicts. Typecheck/pinned Cockpit+check build green.
  Fixture001–019/development unchanged; no normal services/dependencies/
  native keys/broker requests/orders/backtests/public/live/AI activation.
  Runtime fixed false; no combined running Trading BFF/API/PG/Executor or
  physical browser/native claim. Next own combined isolated Trading acceptance,
  operative private/native provenance/account/cost/latency/quota setup, then
  separately approved rollout. See docs/bitget-demo-trading-dashboard.md.
- PR93 merged:3cb3fdc ancestor of origin/main, GH/fetch verified.
  IP-009/IP-015 on feat/m1-demo-trading-api: own default-off Trading
  metadata GET and five proof/consent POSTs over unchanged018/019.
  Exact eight-field projection with canonical native trading rights;
  unknown writes/private fields/foreign profiles/owners deny. Own flags
  independent of Normal/Read; original OIDC/epoch/reauth/nonce/runtime
  LOGIN/factor/metadata/expiry remain bound. Consent commits atomically;
  publication rechecks assertion/expiry after ACK, unknown commit never retries.
  107 new/427 distinct pinned contract/actual ASGI-TestClient/PG cases green.
  API/check/migrate builds; packaged runtime imported without network/secrets/
  source mounts and own routes default off. Fixture001–019/development set
  unchanged; no new migration/dependencies/normal services/frontend/real keys/
  broker requests/orders/backtest/public/live/AI activation.
  Own Trading BFF/browser/private HTTP-executor and operative native
  acceptance follow. See docs/bitget-demo-trading-api.md.
- PR92 merged:f8cd152 ancestor of origin/main, GH/fetch verified.
  IP-009/IP-015 on feat/m1-demo-trading-passkey: own additive019 Trading
  consent/consume/completion ledger plus exact own Python assertion/handle/
  authorization/executor. Shared factor/counter/session helpers retained;
  old Normal/Read domains reject Trading and reverse. Confirmed consume
  precedes trusted provisioning/KEK; actual018 AEAD write and019 post-write
  completion share final lock transaction. Register gains only018 native
  rights, paused keyless revoke retains rights/ciphertext. Unknown commits
  never retry or overwrite completed success; failed tombstones stop executor.
  67 new/206 distinct pinned PG/crypto/executor/regression cases green with synthetic keys/
  identities/factor verdicts. Full rollback019 preflight then fixture-only
  apply;001–018/development set unchanged. No dependencies/normal services/
  real keys/native HTTP/frontend/orders/backtest/public/live/AI change.
  Own Trading API/BFF/browser and operative native acceptance follow;
  public runtime remains false. See docs/bitget-demo-trading-passkey.md.
- PR91 merged:e150da2 ancestor of main7ebb733, GH/fetch verified.
  IP-009/IP-015 on feat/m1-demo-trading-store: additive018 shared immutable
  Demo UID/account registry, own trading rights/profile checks and private
  Create/Read/Rewrap/keyless paused Revoke/CAS/audit functions.
  Old read-owned/passkey/runtime metadata reject trading rows; own metadata
  projects actual rights without UID/IP/provenance/envelope. Own fresh DB
  trading provider rechecks full state/ciphertext/time/PID around decrypt.
  27 new/212 distinct focused pinned cases green, final17 actual PG rerun;
  real PG/crypto/child fork/legacy42 HTTP/API, synthetic identities/keys.
  Full rollback018 preflight then fixture-only apply; sha
  001ea39d3b9aa109c3ee4cb770d503c3371943b638d3cc424e63e0d8fe92e3e7.
  001–017/development set unchanged. No normal services/dependencies/actual
  keys/native HTTP/frontend/orders/backtest/public/live/AI change.
  Own Trading Passkey/Consent/Consume/executor/API/BFF/browser still next;
  metadata alone is no grant. See docs/bitget-demo-trading-store.md.
- PR91 trading-profile checkpoint mergede150da2 into main7ebb733.
  User confirms own Bitget Demo key with Futures/Spot Read-Write.
  IP-009/IP-015 on feat/m1-demo-trading-credential-profile: separate native
  Classic policy requires coow/cpow/stow, permits known reads, rejects other
  writes/UTA/unknown; separate origin schema/MAC, private original-file reader,
  guarded fixed Demo GET and own AEAD spec/purpose/domains.
  Protected shared hooks preserve old read defaults; exact types and AEAD
  forbid old/new conversion. 50 new/160 focused pinned cases/38 subtests green.
  Real files/AES-GCM, synthetic keys/replies. No actual keys/native HTTP/SQL/
  API/BFF/browser/migration/dependencies/service/public/orders/live/AI change.
  Next own persistent trading purpose/UID registry/Passkey/BFF/browser and
  operative native acceptance; old read intake/TTY is unsuitable.
  See docs/bitget-demo-trading-profile.md.
- PR90 setup checkpoint merged9604c46 into main872d198.
  IP-009/IP-015 on feat/m1-demo-access-setup: visible own Demo setup on
  security/credentials, security link retained on unavailable overview API.
  Disabled page explains Demo mode/Passkey/triple and read-only scope.
  Actual public Cockpit/API containers created20261109; compiled Demo route
  absent and actual DB001–012 only. Merge is not deployment.
  Runtime remains false; actual user key mode/rights pending clarification.
  58 focused pinned Node cases/typecheck and Cockpit build green, including
  actual SSR link on overview failure and unavailable HTTP before body access.
  No real key intake/HTTP/DB/migration/service/public/live/AI activation.
  See docs/bitget-demo-dashboard-setup.md for concrete rollout prerequisites.
- PR89 private-probe checkpoint merged5e2df26 into mainc11742a.
  IP-009/IP-015 on feat/m1-bitget-demo-private-probe: explicit operator TTY
  identity probe, actual getpass/no visible fallback/no key args/env/files.
  Own strict private setup/original file and exclusive directory lock,
  ephemeral origin MAC plus existing native provisioner, one fixed signed GET.
  Create-only private per-attempt receipt/fsync/readback with derived hashes/
  timings and false creation/full-account/registration/order authority flags.
  Unknown output may remain but never retries or grants continuation.
  Separate pinned UID10003/readonly/cap-drop/no logging/no ports/no DB mounts
  one-off Compose; explicit opt-in and TTY required, normal services unchanged.
  20 new/135 pinned cases/84 subtests green including actual Linux PTY child/
  getpass/hidden triple/private receipt and real IO/lock failures. Replies are
  synthetic; Compose valid and packaged default rejects offline before intake.
  No actual keys/native HTTP/platform binding/DB/migrations/dependencies/
  frontend/backtest/public/live/AI change. Next privately prepare actual
  Demo key/UID/parent/egress/read rights and run native identity then full
  account/order/cost/latency/shared UID quota acceptance; operative wiring follows.
  See docs/bitget-demo-private-probe.md.
- PR88 native provisioning checkpoint, merged666fed5 into mainc9bd492.
  IP-009/IP-015 on feat/m1-bitget-demo-native-provisioning: callable native
  registration provisioner, private exact-triple/operator-origin HMAC approval,
  original 0700/0400/UID/path/inode/hash reader, fixed signed Demo identity GET.
  Actual UID/parent/single-IP/exact read-rights plus approval/key/clock guards
  before/after network; five-second cohort, short assertion, no retry/fallback.
  Local mutex/PID/one-second interval includes failed sends; shared UID quota
  remains operational. Own revision1 DemoSecretSpec feeds unchanged executor/
  AEAD contracts; origin remains operator attestation, no certified Demo
  creation/native archive/acceptance claim.115 pinned cases/84 subtests green,
  actual files/AES-GCM with synthetic keys/replies. No launcher installation,
  real keys/HTTP/DB/migrations/dependencies/normal services/frontend/backtest/
  public/live/AI change. Next provision trusted actual Demo identities and
  native endpoint/latency/quota/read acceptance, then bound ordertransport.
  See docs/bitget-demo-native-provisioning.md.
- PR87 combined acceptance checkpoint, merged6c0aebd into main68038db.
  IP-009/IP-015 on feat/m1-bitget-demo-local-acceptance: combined isolated
  actual HTTPS/BFF/P256/API/PG015016017/AEAD/restricted Python-mTLS executor.
  Fresh synthetic fixture actor/accounts/CA/signing/KEK, fixed private
  UID10003/no PG env/no arbitrary keys; bounded host-owned one-off services,
  no host ports/external networks, actual readonly/cap/secret/limit checks.
  Register parallel handle once; actual executor restart; revoke1/1→1/2
  retains ciphertext; successful commit followed by missing acknowledgement
  remains completed/active, never retry/rearm/failed rewrite. Independent
  original OIDC/body/JTI/final-lock-completion xid/decryption evidence.
  Actual438 checks (Node241/audit59/host138) passed; receiptsha
  ad5582cdc89fe2c96b10df0a4a044fe75473ca3bc2f816910f7b2f7d1297f040,
  run6a47b6aa-e550-4df2-87c1-6d5f21a98b08.54 pinned Python/35 subtests
  green, including3 own guard cases; pinned Node driver typecheck green.
  Failed private roots retained without success receipt; fixture LOGIN
  binding CAS restored, append-only evidence retained, only own services
  stopped. Fixture001–017/development migration set unchanged before/after.
  Original session and broker key/UID/parent/IP/provenance are synthetic;
  own actual HTTP adapter server, no physical browser/Next/OIDC/native claim.
  No dependencies/migration/normal-service/orders/backtest/public/live/AI
  activation; normal browser availability fixed false. Next trusted native
  Demo key/UID/read provenance and operative wiring, then bound ordertransport.
  See docs/bitget-demo-local-acceptance.md.
- PR86 private identity checkpoint, merged9c70784 into main0c30213.
  Prior PR85 browser code93134bf integrated into maina1d7175; historical
  GH PR record was stale OPEN/CONFLICTING, no forced merge attempted.
  IP-009/IP-015 on feat/m1-bitget-demo-private-identity: own explicit Linux
  original-path/UID/0700/0400/nlink/bounded FD/hash identity reader, exact
  root/file inode continuity and BigInt/nanosecond mutation checks.
  Own32-byte signing authority plus CA/client-EKU/key-match/validity checked.
  Trusted excluded-key fingerprint declaration required; no env fallback/
  provisioning/rotation/global installation. Current API actor independently
  binds original session/context; own server factory composes existing ports
  and fixed-account register/revoke mTLS transport, no JWT-derived identity.
  33 new/914 total pinned Node cases and typecheck/Cockpit build green.
  Actual filesystem+loopback mTLS+P256/Jose/BFF checked; API/receipt/executor
  models remain synthetic, public TLS test canaries never operational.
  Runtime fixed false; no DB/dependencies/services/real keys/broker/orders/
  backtest/public/live/AI change. Next combined isolated running HTTPS/BFF/
  API/PG/Python executor acceptance, then native Demo key/read proof.
  See docs/bitget-demo-private-identity.md.
- PR84 merged: 36adb95 ancestor of main1661ca3, GH/fetch verified.
  IP-009/IP-015 on feat/m1-bitget-demo-browser-flow: own protected Demo
  browser continuation/HTTP/controller/form, exact register-revoke revision1/
  demo-credential-write, own Next POST routes and authenticated Demo page.
  Capacity reserved before awaits; original-session handles rotate once,
  private triple/body/JWT absent from handle/storage, unknown never retries.
  Mandatory trusted intake policy; fixture accepts synthetic data only.
  Actual P256 Request/Response/BFF/Consent/synthetic executor flow and
  React SSR/page/routes checked;101 new,881 total pinned Node green.
  Typecheck/Cockpit pinned build green;001–017/development set unchanged.
  Runtime availability remains fixed false; no real keys/private identity/
  normal services/DB/dependencies/broker/orders/backtest/public/live/AI change.
  Next own private identity/executor wiring and combined isolated running
  HTTPS/BFF/API/PG acceptance, then native Demo key/read proof. In-process
  tests are not physical-browser/native or combined running acceptance.
  See docs/bitget-demo-browser-flow.md.
- PR83 merged: c8bb4a2 ancestor of maincad4e2d, GH/fetch verified.
  IP-009/IP-015 on feat/m1-bitget-demo-metadata-provider: own default-off
  GET /v1/bitget-demo/credential-actions/{account_id} plus own017 readonly
  metadata definer over current restricted runtime actor/owner-trader/epoch/
  original OIDC/reauth checks. Explicit safe projection, no private UID/IP/
  provenance/envelope read; foreign peer denied, paused/revoked retained.
  Own server adapter binds actual getBoundSession/apiRequest to original
  immutable principal; own metadata/factor parsers/five fixed Demo POSTs.
  Signingidentity/private executor still explicitly injected by trusted setup.
  19 new+186 old Node=205 pinned;18 new unit+17 actual HTTP/API/PG+108 old
  API=143 distinct across runs, final36 affected green;348 distinct/54 new.
  Fixture017 only after fully rolled-back DDL/actor/ACL/owner/searchpath
  preflight;001–016/development set unchanged. Prior timing fixture now
  observes successful verification after committed claim; guards unchanged.
  Typecheck/API/check/migration/Cockpit pinned builds; no dependencies/
  running services/real keys/broker/orders/backtest/public/live/AI change.
  Next protected Dashboard and explicit private identity/executor wiring
  with combined isolated acceptance, then native Demo key/read proof.
  See docs/bitget-demo-metadata-provider.md.
- PR82 merged: d4081b7 ancestor of maind1aeaa8, GH/fetch verified.
  IP-009/IP-015 on feat/m1-bitget-demo-bff-flow: own strict Demo metadata/
  proof/receipt/signer and injected BFF P256/UV/consent/current-readback flow.
  Exact own audience/kind/register-revoke paths/revision1/body bytes; opaque
  caller-bound handles contain no triple/JWT, uncertainty never replays.
  Own Node mTLS executor client and default-off DemoCredentialHTTPApplication;
  exact Applicationtype selects immutable Normal or Demo paths in shared
  bounded stdlib/ASGI transport, own result revision1, no request domain switch.
  Normal TS/001–016 unchanged. Trusted metadata/session/key/executor adapters
  injected only; no operative provider or combined API/PG/BFF/Executor proof.
  186 new Node+175 old=361 pinned;8 new actual TLS+38 old transport+27 actual
  Demo PG=73/57 subtests;434 distinct/194 new.111 pinned own TS/Python interop.
  Typecheck/pinned Cockpit+Credentialcheck build; no dependency/migration/
  running services/public flags/real keys/broker/orders/backtest/live/AI change.
  Next own scoped metadata/provider and protected Dashboard entry/combined
  local acceptance, then native Demo key/read proof.
  See docs/bitget-demo-bff-flow.md.
- PR81 merged: 9875525 ancestor of main7b804fd, GH/fetch verified.
  IP-009/IP-015 on feat/m1-bitget-demo-passkey-api: own default-off five
  trusted-BFF prepare/claim/finish/grant/authorize routes over existing015.
  Exact Demo metadata/register-revoke revision1/own receipt kind; request-
  bound original session and nonce/current DB actor/factor/CAS rechecked.
  Claim ACK before BFF verdict; explicit consent/receipt atomically committed,
  publication rechecks expiry after ACK. Unknown actual claim/consent commit
  returns static503/no retry; concurrent claims yield one winner.
  Normal route/ledger/projection domains and001–016 unchanged. API flag
  API_DEMO_PASSKEY_AUTHORIZATIONS only, absent from normal Compose/services.
  52 new (27 contract/25 actual PG/API)+111 existing=163 distinct pinned
  green; final52 own rerun. Pinned API/check builds; fixture checksums/
  development DB retained. No new dependencies/migration/real keys/broker
  requests/running services/UI/orders/backtests/public/live/AI activation.
  Next own BFF verification/consent/signing+private executor transport, then
  protected Dashboard/provider/native Demo acceptance. See
  docs/bitget-demo-passkey-api.md.
- PR80 merged: a3dfce7 ancestor of main5b7ce1e, GH/fetch verified.
  IP-009/IP-015 on feat/m1-bitget-demo-passkey-executor: private own
  DemoPasskeyOnboarding/016 Completionaudit, committed015 consume before
  trusted injected provisioning/KEK; exact own target/IP/spec checks.
  Own executionlock+014 encrypted register/keyless paused revoke+016
  post-write completion in one final transaction; current actor/factor/time/
  allowed metadata delta and same lock xid required. Failed tombstone blocks
  own executor; unknown consume/final commit never retries the command.
  Original003/008/009/014/015 unchanged; old015 metadata guard test scopes
  exact original functions. Trusted provisioning is NOT native Demo key proof.
  Fixture016 only after rolled-back DDL/claims/ACL/owner/searchpath preflight;
  001–015/development DB unchanged, pinned check/migrate builds.
  27 new actual PG/crypto/executor cases+130 existing=157 distinct pinned
  green; final27 own+35 Demo-purpose rerun. Actual post-write expiry/revoke
  rollback/concurrent consume/unknown committed consume and final ack covered.
  sha8ad398d502a6e3aa4960904259370ebbcecfe0677044984e2e9b7c14814b0e21.
  See docs/bitget-demo-passkey-executor.md.
  No real keys/brokerrequests/running services/frontend/orders/backtest/
  public/live/AI activation. Next own protected BFF/Dashboard intake and
  serverprovider, then native Demo-key/UID/parent/IP/rights/read acceptance.
- PR79 merged: 959123b ancestor of main6410e89, GH/fetch verified.
  IP-009/IP-015 on feat/m1-bitget-demo-passkey-purpose: own additive015
  Demo-purpose ledger/metadata/proof entry functions, fixed audience/kind/URIs;
  original006 factor/CAS and passive007/008 receipt/clock helpers retained.
  Explicit consent, signed exact-body assertion, committed once-only consume,
  separate final lock/current actor/epoch/factor/metadata/time rechecks.
  Own Demo JTI uniqueness; no global cross-ledger JTI registry claim.
  Normal007/008/009 and014 store unchanged; no credential write/executor.
  Current final lock requires original metadata; future014 writer needs its
  own post-write completion contract. Fixture015 only after rolled-back
  preflight; 001–014/development DB unchanged, pinned check/migrate builds.
  35 new actual PG/private signed-client cases;199 distinct pinned cases
  green across focused runs, final35 own+31 Store rerun. One old metadata
  test now scopes exact014 function names, new015 helpers checked separately.
  sha044e4be6b7c67c39bd6b9c175e5cc102e51efdd8cee3ef0a64bcf99710271cf8.
  See docs/bitget-demo-passkey-purpose.md.
  No real keys/brokerrequests/running service/frontend/backtest/public/live/AI.
  Next own Demo executor/completion and protected BFF/Dashboard entry,
  then native key/UID/parent/IP/rights acceptance.
- PR78 merged: 054e117 ancestor of maind03a379, GH/fetch verified.
  IP-009/IP-015 on feat/m1-bitget-demo-credential-store: additive014 own
  bitget_demo USDT account mode/immutable Demo-purpose ciphertext table;
  FORCE RLS/fixed definer functions/existing bound credential LOGIN only.
  Actual current actor/membership/epoch/reauth/ready/short expiry checks;
  own register/KEK rewrap/keyless UUID revoke/CAS and atomic append-only audit.
  Keyrevision1 fixed; no key replacement/rebinding or normal-profile conversion.
  Sealed provider reads actual own DB context/spec/storage before/after decrypt.
  31 new actual PG/crypto/provider+18 old Store/PG+180 Crypto/Bitget=229 cases/
  204 subtests pinned green; final31 rerun after explicit UUID revoke interface.
  Full rolled-back014 preflight then fixture-only application;
  sha4158e3232a104b3f16f61ea83f0fbe387e8bbc12021efd67cb46bb9529f7b586.
  001–013 checksums/development DB unchanged; pinned check/migrate builds green.
  SESSION claims/connectionfactory/KEKs remain trusted service boundaries;
  actual Demo passkey purpose/HTTP/Dashboard intake and native key proof next.
  No real keys/brokerrequests/running service/frontend/backtest/public/live/AI
  activation. See docs/bitget-demo-credential-store.md.
- PR77 merged: 114e888 ancestor of main92140a2, GH/fetch verified.
  IP-009/IP-015/IP-016 on feat/m1-bitget-demo-secret-provider: own immutable
  Demo secret spec/full purpose/profile/owner/account/key/UID/parent/IP/provenance/
  revision AES-GCM AAD and separate payload/wrap domains. Existing normal
  real_read_only AAD constructor/bytes/store unchanged; cross-profile decrypt
  denies. Own seal/open/KEK rewrap and bounded fresh sealed provider reread
  original spec/storage/ciphertext/current trusted reader before/after decrypt;
  no cached plaintext, stale/paused/revoked/foreign/forked input rejects.
  18 new real crypto/synthetic-reader cases+19 old store+143 Bitget=180 cases/
  204 subtests pinned green (Python3.14.10/cryptography50.0.2/pytest9.2.0);
  final18 rerun with default image imports. Actual private registered outbox/
  15 synthetic signed replies/revision0 retained. Test image only extended.
  Reader/KEK callbacks remain trusted: actual Demo DB/actor/epoch/purpose/
  passkey provisioning and protected Dashboard entry/native acceptance next.
  User confirms separate Demo-mode key/connection, later separate Live key.
  No actual credential intake/brokerrequests/DB/migration/dependency/running
  services/frontendbuild/backtest/public/live/AI activation.
  See docs/bitget-demo-secret-provider.md.
- PR76 merged: 0c0df27 ancestor of main5db8f43, GH/fetch verified.
  IP-015/IP-016 on feat/m1-bitget-demo-read-transport: separate fixed signed
  Classic Demo identity+14-axis GETs, paptrading1, explicit CA/hostname/TLS/
  no-proxy/no-redirect/size/timeout transport. Original registered scope/CAS
  before secrets/HTTP and every response; provider revision/key/provenance/
  parent/IP/expiry remain exact. Native read-only UID/parent/single-IP/coor+
  cpor gate precedes account queries; 5s cohort/clock limit, no retries.
  22 new synthetic provider/reply/mocked HTTPS cases plus121 prior (143)
  green on Host Python3.14.4. Actual private outbox used; no native requests.
  Provider declaration is NOT native Demo-key proof; purpose-specific secure
  provider/entry, native endpoint/latency/UID-quota acceptance remain next.
  Identity source SHA/decl digest retained privately; no raw reply persistence.
  Old three-path reader unchanged, no writable-key profile/order dispatcher/
  ledger/services/DB/migration/dependency/backtest/public/live/AI activation.
  Native older orderscope/cost/funding acceptance remains required.
  See docs/bitget-demo-read-transport.md.
- PR75 merged: 1825a39 ancestor of maina897926, GH/fetch verified.
  IP-015/IP-016 on feat/m1-bitget-demo-account-registry: original private
  shared-root broker-UID registry independent of tenant/key; immutable full
  binding/outbox/path/device/inode and unique declared account/box/path.
  Short catalog lock/lifetime UID lease/original outbox writer; create-only
  claim/fsync/readback before genesis, no failed-init reset/adoption/rotation.
  Bound access rechecks catalog/locks/roots; drift latches stop, fork use denies.
  29 new actual filesystem/process cases plus92 prior (121) green on
  Host Python3.14.4, including child exit23/unknown full restore/two accounts.
  Original shared root/owner/backup remain trusted; another root or joint
  malicious rollback is not globally detected. No native UID/key proof.
  Existing journal identities unchanged. Native Demo provenance/read transport,
  older order scope/cost/funding acceptance follow. No brokerrequest/credentials/
  ledger/services/DB/migration/dependency/backtest/public/live/AI activation.
  See docs/bitget-demo-account-registry.md.
- PR74 merged: 45bf348 ancestor of main8e6a98a, GH/fetch verified.
  IP-015/IP-016 on feat/m1-bitget-demo-account-reconciliation: separate
  offline14-axis USDT wallet/all positions/seven configs/live+partial/
  three trigger-family cohort. Explicit bounded cursor continuation,
  trusted own original position/cash/reserve declaration plus actual
  locked outbox revision/state binding; partial-canceled quantities retained.
  Unknown orders/fees, foreign normal/trigger orders, native cash/position/
  configuration drift and stale snapshots remain visible; no resets/cancels.
  22 new synthetic cases plus70 previous (92) green on Host Python3.14.4,
  including private actual outbox restore and multi-page continuation.
  Matched snapshot is advisory only: execution/cash ledger/pending-scope
  verification false. Native older/default-window order coverage, UID/key/
  account registry/cost/funding provenance and bound transport remain open.
  No brokerrequest/credentials/financial journal/services/DB/migration/
  dependency/backtest/public/live/AI activation.
  See docs/bitget-demo-account-check.md.
- PR73 merged: 11af70a ancestor of maineac822e, GH/fetch verified.
  IP-016 on feat/m1-bitget-demo-outbox: own bounded offline private
  append-only order journal, exclusive path writer/thread lock/whole CAS,
  original binding/command/digest and unknown-before-send durability.
  Append/fsync/readback plus atomic private minimum receipt; full validated
  restore retains unknown suffix, never rearms/resends or truncates damage.
  Optional separately trusted minimum receipt detects additional rollback.
  22 new actual local filesystem cases plus48 prior Demo/Read cases (70)
  pass on Host Python3.14.4, including actual child exit23/restore, unknown
  fsync/ack-readback, partial/canceled, CAS/concurrent writers and fork/tail.
  Lock protects one original path; global broker-account registry remains
  required. Derived validated evidence only, no native HTTP archive proof.
  No dispatcher/credentials/basket ledger/services/DB/migration/dependency/
  backtest/public/live/AI change. Next full account/normal/trigger-order/
  cash/cost reconciliation, secure Demo provenance, then bound transport.
  See docs/bitget-demo-outbox.md.
- PR72 merged: b956064 ancestor of main4d3b326, GH/fetch verified.
  IP-015/IP-016 on feat/m1-bitget-futures-demo-contract: separate offline
  Classic Demo declaration/unsigned exact Limit-IOC plans, stable command
  clientOid plus full intent digest; own USDT isolated long/fixed2x profile.
  One-way/IOC are proposed Demo adapter variants, no account mode changes.
  Pure unknown-before-send/ack/detail/partial/canceled state and actual
  cumulative quantity/position equality checks; no blind retry/ack-as-fill.
  Demo requires a separately provisioned Demo Key and paptrading1;
  declaration/header alone do not prove UID/key provenance. Classic
  fill-history is documented unsupported in Demo: unknown costs stay unknown.
  24 new synthetic offline cases plus24 unchanged Read cases pass on
  Host Python3.14.4. No HTTP dispatcher/credentials/durable outbox/ledger/
  service/DB/migration/dependency/backtest/public/live/AI change.
  Next own durable outbox/CAS/crash restore, full normal/trigger-order/
  account/cost reconciliation, then secure Demo binding/native acceptance.
  See docs/bitget-futures-demo.md.
- PR71 merged: 1fe9a3f ancestor of main59f8359, GH/fetch verified.
  Next IP-088 checkpoint on feat/m1-futures-recovery-cockpit:
  bounded launcher releases both writers before its interval and fully restores
  the latest published minimum receipt next cycle, including manual API actions.
  Busy acquisition skips capture/commands; post-acquisition failures still stop.
  Obsolete recovery requests reject before full replay; current requests retain
  locked full replay and current actor/cash checks. Recovery BFF8s/client10s,
  other BFF calls5s. Separate synthetic local HTTPS/PG/SSR acceptance overlay,
  protected create-only0700/0600 fixtures; no public/live/AI activation.
  Actual42-check HTTPS/BFF/API/PG/SSR acceptance passed; source/identity/
  contracts declared synthetic, no physical browser/native performance claim.
  Manual revision12 restored by next bounded cycle13; retained booked loss/
  cash/bases/peers/history. Receiptsha
  24466bf194edb5b9758101316db63d9df1961d1e0fa2736bbf9c6456b1b2491c.
  Persisted infra/local/futures-recovery-cockpit/20261115-local; three fixture
  services stopped, normal services not recreated. Pre-restart82 pinned cases/
  25 subtests; final21/7 after restart plus575 Cockpit/typecheck/build green.
  Packaged API module checks passed without source mounts/network.
  Full-replay latency with growing journals remains a production limitation.
  Separate Bitget demo reconciliation/orders follow IP-015/IP-016.
  See docs/futures-recovery-cockpit-acceptance.md.
- PR70 merged: 7649e52 ancestor of main49f92d1, GH/fetch verified.
  IP-088 on feat/m1-futures-paper-recovery: own acknowledged Paper liquidation
  history reconstructed on full replay; fresh full own cash-backed new range,
  preserved peer/manual/cost/deferred-profit reserves, booked losses and bases.
  Additive manual_recovery journal CAS/fsync with exclusive writer, reset only
  target RSI/next cost-budget epoch; source clock/cursor retained, fixed2×.
  Optional shared status/3 with /1-/2/default compatibility; create-only private
  original allocation/journal registry; normal own GET/POST authenticated API
  rechecks restricted runtime LOGIN/RLS/role/epoch/ready/013 before append.
  Active feed writer rejects without shutdown/retry; full minimum-receipt
  restore repairs unknown acknowledgement. Advisory capacity stays unknown
  until next calibrated feed publication. Same private filesystem owner needed.
  Seven new domain/nine actual PG/API cases;172 pinned regression/96 subtests,
  final34 actual Recovery/asset/settings cases rerun;575 Cockpit cases/typecheck
  and pinned API/Cockpit builds passed. API runtime module import checked;
  running services unchanged. API/worker/BFF opt-ins default off. No migration,
  dependencies, native market job, backtest, public/live/AI activation.
  IP-088 native HTTPS/Cockpit acceptance and continuous writer coordination
  remain next; then separate calibrated Bitget demo reconciliation/orders.
  See docs/futures-manual-recovery.md.
- PR69 merged: 06564fa ancestor of main9210f70, GH/fetch verified.
  IP-090 on feat/m1-futures-seven-candidates: explicit sorted native cohort
  AVAX/BNB/BTC/ETH/LINK/SOL/XRP; local_seven_profit_config own economics/3,
  three initially funded full ranges/ceiling7/fixed2×, Q36 gains fund expansion.
  35 market GETs/14 funding-minute GETs; strict complete axes/IDs/grids,
  own source/evidence /2, archive replay retains five-candidate /1 defaults.
  Both launchers derive cohort from trusted own genesis; no old journal reset.
  Seven new cases,178 pinned regression/130 subtests plus43 focused/42
  and final7 new/7 subtests green. Actual restricted PG/HTTP shows seven
  own assets/eligible7/recommendation3/funded3; seven native-profile
  synthetic closures and3→7 then-volume tested. No frontend change/build.
  Native local acceptance complete: two35-GET+one14-GET archive, two
  contract GETs;22h warmup/16:00Z fundingminute/full source+journal restore/
  status revision2/assets7/eligible7/funded3/zero entries or closures.
  Receiptsha afdbd364c1707176efd27b2a4dc3a9b59152c6915a379a0da42eea62d91e3c68.
  Own synthetic private root; no DB/migration/dependency/running-service/
  native-performance/public/live/AI change. Existing five profiles frozen.
  Next IP-088 own manual liquidation recovery/API/Cockpit, then Bitget demo.
  See docs/futures-seven-candidates.md.
- PR68 merged: 70c93cb ancestor of main763717b, GH/fetch verified.
  IP-090 on feat/m1-futures-profit-epochs: explicit own profit/2 Paper plan,
  actual closed-count/net/cash/equity prefix; three new full closures and
  one original full-range surplus per once-only grant. Losses/costs count.
  Additional funded slots to7, then larger future budgets; old open/stopped
  ladders and manual/cost reserves frozen, deferred raises stay reserved.
  Additive own profit_epoch journal command recomputes under CAS, full
  restore/minimumreceipt/unknown-write preserved; no cash credit/risk reset.
  Bound source/account worker checks permission/settings before grant,
  no funding-only/pending-source grants. Existing scoped capacity API shows
  actual funded4 after a real synthetic Paper closing/archived worker/PG path.
  Twelve new cases;224 broad pinned cases/118 subtests and final37 targeted
  cases/11 subtests pass. Six Cockpit contract/SSR cases/typecheck pass;
  only budget label clarified as future-range amount. No new frontend build.
  Explicit local_profit_config/private SHA allocation; fixed default unchanged,
  no imported epochs/new-genesis reset/automatic old journal conversion.
  Seven-candidate3→7/volume flow tested synthetically; native collector still
  five candidates, so this real profile cannot fund6/7 or raise volume early.
  Expand actual candidate pool next, then IP-088 manual recovery/Bitget demo.
  No migration/dependency/market performance/running service/public/live/AI change.
  See docs/futures-paper-profit-epochs.md.
- PR67 merged: 0488d14 ancestor of main9dc351e, GH/fetch verified.
  IP-090 on feat/m1-futures-paper-capacity: own acknowledged Paper cash/
  all remaining regular/manual/cost/restoration reserves/frozen funded ranges
  and archived quotes plus one unsigned current Classic contracts GET.
  Current minimum orders/status/2× and unchanged execution grids constrain
  advisory recommendation; no new entry gate or profit/capital allocation.
  Same atomic status/2 frame as assets/receipt, /1 stays readable and default.
  Normal scoped API recomputes quote/instrument/H1/settings/account freshness;
  strict Cockpit displays actual funded/open/range/free/reserved cash.
  Eight new domain/source/file + two actual PG/HTTP cases;89 focused pinned
  cases/18 subtests pass.574 Cockpit cases/typecheck/pinned build pass.
  Actual native60-check local HTTPS/BFF/API/PG/SSR acceptance complete:
  receiptsha5e3cb1378e4d729d40d040056936483563e7d0a5487ffbc90d634b670a7f347f.
  Three source cohorts, journal2→4, recommendation3/funded3/eligible5,
  zero entries/closures in short acceptance. No performance claim.
  Three isolated test services stopped; normal/public services unchanged.
  Worker opt-in default off, enabled only in private synthetic local overlay.
  Three funded ranges still recommend at most three even with UI ceiling7.
  Current-price minimum is advisory, not future/broker acceptance; additional
  contract response SHA/derived data published, no new raw archive cohort.
  No financial journal/DB/migration/dependency/performance/public/live/AI change.
  Q36 profit epochs and IP-088 manual recovery remain next.
  See docs/futures-paper-capacity.md.
- PR66 merged: 218f36f ancestor of main7ce1be4, GH/fetch verified.
  IP-090 on feat/m1-futures-local-acceptance: explicit local10k USDT/
  three funded ranges/five native Classic candidates/fixed2× profile.
  Current contract grids/status/leverage bind source SHA; fees/maintenance/
  money/insurance/fills remain declared Paper assumptions, no broker claim.
  Dedicated synthetic fixture013 account/session; private no-port Compose
  acceptance connects actual native data/bound CLI/journal/status/HTTPS/
  Next SSR/BFF/API/PG, saved ceiling5→3, full restart, stale display and pause.
  Three new/44 focused pinned cases/15 subtests and pinned Cockpit build pass;
  actual native43-check receiptsha
  1c5c65b52bce453ab2d767baa23a62d995f420e02889c1a71996695030f2525a.
  Journal2→4, zero entries/closures in short acceptance; no performance claim.
  First HTTP-address failure preserved without acceptance receipt.
  No normal/public service, migration, dependency, historical performance,
  broker or AI activation. Capacity API still runtime_ready=false/
  recommendation=null; calibrated capacity/Q36 epochs/IP-088 remain next.
  See docs/futures-local-cockpit-acceptance.md for evidence and local commands.
- PR65 merged: a22199a ancestor of mainf7fb8c6, GH/fetch verified.
  IP-090 on feat/m1-futures-paper-account-binding: explicit private own UUID/
  actor/config/capital allocation, create-only trusted SHA spec, native16–39h
  midnight genesis/warmup and no reinitialization/second published allocation.
  Existing restricted runtime LOGIN, readonly own RLS account/013 settings
  reader, current owner/trader/epoch/reauth/ready checks; no grants or API nonce.
  Bound worker rechecks before commits, additive account_settings accepts only
  the actual latest newer DB revision, no invented intermediates. Open budgets/
  stages/manual/2× unchanged; ceiling7 alone still funds no extra slots.
  Bounded default-off account launcher initializes once/restores minimum receipt;
  no platform account/schema creation or service activation. 22 new cases:
  nine domain/filesystem/launcher and13 actual restricted PG cases.161 broad
  pinned cases/114 subtests pass; final22 new cases/five subtests rerun.
  162 distinct focused cases overall. Historical golden identities retained.
  No migration/dependency/performance/public/live/AI/Compose changes.
  Next own private local runtime/Cockpit acceptance, calibrated capacity reader,
  Q36 profit epochs and IP-088 recovery. API planning runtime_ready=false/
  recommendation=null until capacity publication. No active job.
  See docs/futures-paper-account-binding.md.
- PR64 merged: 5469400 ancestor of main4a50081, GH/fetch verified.
  IP-090 on feat/m1-futures-paper-source-worker: private create-only/fsync/
  readback25-GET market/10-GET minute cohorts, offline native response reparse,
  full hashes/clocks; additive source_warmup/source_batch/source_minute_settlement
  bind archive references/predecessor/pending funding atomically to own journal.
  Full restore rebuilds cursor; fresh quotes after pending funding, no duplicate
  native debits or automatic legacy migration. Unknown archive/journal/status
  write stops; published minimum receipt anchors restart and repair.
  Bounded default-off local launcher restores existing trusted own UUID/genesis,
  cycles1–100, no new wallet/bootstrap or service activation. Closed minute/1h
  funding lag/30s RSI window/open H1 gap/liquidation stops preserved.
  Twelve new/140 focused pinned cases/109 subtests pass including actual archive/
  journal/status IO and two launcher invocations. Historical golden identities
  retained. No migration/dependency/performance/public/live/AI/Compose changes.
  Own account/capital/genesis/013 settings adapter, running local UI acceptance,
  Q36 profit epochs and IP-088 recovery remain open. No active job.
  See docs/futures-paper-source-worker.md.
- PR63 merged: 7aeec8d ancestor of mainda3c467, GH/fetch verified.
  IP-090 on feat/m1-futures-paper-status-publication: compact immutable own
  asset read model + owned atomic/fsync/readback status file after acknowledged
  warmup/batch/exact/minute funding journal commits. Lifetime publisher lock,
  complete receipt/content binding, no full history/keys/trading authority.
  API optional private status root + existing assets opt-in; trusted ID scope,
  readonly same-UID files, no journal lock/replay per HTTP request.
  Recompute quote/H1 freshness, RSI window/account blockers at read time;
  stale positions retained, missing publication null. Publication time never
  refreshes quotes. Unknown write stops publisher/next worker fetch; restart
  requires full journal restore using published minimum_receipt before repair.
  Truncation/fork/foreign/corrupt/future evidence stops. Old golden identities
  retained. Ten new domain/filesystem + three actual PG/HTTP cases;
  128 focused pinned cases/105 subtests pass; final26 affected/14 subtests
  rerun after permission/zero-tick-ceiling review. No migration/dependency/
  performance/public/live/AI/Compose/service activation. Durable source cursor/
  launcher/archive/settings/profit/recovery and running local UI acceptance
  remain IP-090/IP-088. See docs/futures-paper-publication.md.
- PR62 merged: 0f70ff6 ancestor of main4b837f1, GH/fetch verified.
  Q49 CONFIRMED by user; IP-090 on feat/m1-futures-paper-minute-funding:
  own native-minute-mark-open/1 PaperMinuteSettlement, full OHLC/source hash/
  knowledge time/native rate evidence, additive minute_settlement journal.
  Source joins both native cohorts against acknowledged predecessor; worker
  dispatch after both archive guards. Funding-only/no quote-clock refresh,
  same-open midnight basis, isolated signed cash, liquidation latch retained.
  Closed minute requires60s knowledge; original30s RSI window NOT extended.
  Full model receipt required for continuation; exact old contract unchanged,
  golden exact funding head/state remain byte-identical. Passive source record/
  flags/hashes unchanged, original real >2h sample NOT used as Paper commit.
  12 new/115 focused pinned cases/96 subtests pass including full restore,
  unknown-write readback, native mismatch and stale RSI window.
  No migration/dependency/performance/public/live/AI/service activation.
  Durable cursor/archive/launcher/state publication/settings/profit/recovery
  remain IP-090/IP-088. See docs/futures-paper-minute-funding.md.
- PR61 merged: 56c1d41 ancestor of main50a1fa6, GH/fetch verified.
  IP-090 on feat/m1-futures-settlement-source: ten unsigned Classic GETs
  capture five native funding rates and exact-target mark-minute candles.
  Owned create-only/fsync/readback evidence, explicit reference uncertainty.
  Real20261114T16Z capture at18:38Z: ten responses/five rates/five minutes;
  receiptsha84dd622a8905a00351f4ac191654f0f6efdc9a916b8f51bdefe1bf7ee681a9b0.
  First failed directory preserved without receipt; own minute type keeps
  frozen H1/H4 research unchanged. NO exact broker settlement mark claimed.
  Ten new/103 focused pinned cases/82 subtests pass, including real archive IO.
  Q49 was requested at this historical checkpoint; now confirmed and implemented
  in the own model contract above, no conversion into exact PaperSettlement.
  Actual source sample
  exceeds1h funding command lag, no market job/Paper mutation implied.
  Cursor/launcher/publication/settings/profit/recovery remain IP-090/IP-088.
  See docs/futures-settlement-source.md.
- PR60 merged: 0bda3e4 ancestor of main7cc6848, GH/fetch verified.
  IP-090 funding-only checkpoint on feat/m1-futures-paper-funding:
  own settlement command with independent exact-time marks/native rates,
  bounded delayed knowledge, same-mark midnight basis before funding,
  preserved real quote clock/no fills. Durable full-command receipt permits
  scoped source continuation; missing/revised/earlier/next funding still stops.
  Liquidation cannot be erased by newer recovered quotes; reconciliation
  remains separate. Old genesis/state/command identity golden receipt retained.
  18 new/93 focused pinned cases/57 subtests pass after forecast fixture fix.
  Actual Classic source has NO settlement mark; independent valuation is
  injected only, no real valuation collector or complete funding service yet.
  Source cursor/archive/launcher/state publication/013 settings/profit epochs/
  manual recovery remain open. No DB/dependency/performance/public/live/AI
  change. See docs/futures-paper-settlement.md.
- PR59 merged: b6890eb ancestor of main29f6661, GH/fetch verified.
  Q48/IP-090 own selected-asset dashboard on feat/m1-futures-asset-dashboard:
  acknowledged own Paper state -> pure scoped projection -> authenticated
  read-only API -> strict TS contract -> overview/portfolio table.
  H1/Wilder RSI14 with close time, real open quantity/average/2x/stage,
  tick-floored95% last actual fill ceiling, next H1 check and truthful
  rearm/confirmation/price/window/blockers; no forecast purchase.
  9 new domain/4 actual PG+HTTP/6 Cockpit cases;76 distinct focused pinned
  Paper/API cases, final13 new cases rerun;32 Cockpit cases/typecheck and
  pinned Cockpit build pass. Running services unchanged.
  15s visible-tab refresh. API/BFF opt-ins default off; normal launcher has
  no state reader yet. Funding valuation/durable worker publication remain
  necessary before running dashboard acceptance. No migration/dependency/
  performance/public/live/AI changes. See docs/futures-paper-assets.md.
- PR58 merged: cd79977 ancestor of main2cdb9b7, GH/fetch verified.
  IP-090 next local checkpoint on feat/m1-futures-public-feed:
  unsigned Classic25-GET source, five BITGET-prefixed candidates,
  separate exact closed H1 trade/mark axes, individual native quote clocks,
  full bounded history page plus separate funding forecast.
  Guarded own Paper handoff binds the last acknowledged source receipt;
  open exposure stops before unvalued funding, including publication lag.
  Classic history has no settlement mark; no omitted/shifted/fake funding.
  15 new cases;111 focused pinned cases/100 subtests pass, including source/
  journal full restore. Actual current source capture complete:
  infra/local/futures-paper-source/20261114-current-1,25 create-only0600
  canonical responses/58h per axis/580 candles/5 quotes/40 funding/5 forecasts.
  Receiptsha dabfaf047fc545357e095670190c1b1df28dcb300375417639c351ee9cfebfeb.
  No market performance/DB/dependencies/public/live/AI activation.
  Complete funding valuation, durable source cursor/archive/launcher,
  instrument/status/013 settings adapter, profit epochs/recovery/Cockpit
  remain IP-090. See docs/futures-paper-feed.md.
- PR57 merged: c196093 ancestor of mainf8a2217, GH/fetch verified.
  IP-090 first local checkpoint on feat/m1-futures-paper-runtime:
  own candidate pool3–7/initial funded3–5, immutable six-stage ranges,
  H1-RSI/H1 protection/fixed2×, native funding IDs and declared Paper fills.
  Own fsync journal/full replay/CAS/exclusive writer/unknown-write stop;
  injected feed worker only.139 focused pinned cases/76 subtests passed;
  final20 Paper cases rerun pinned after midnight/clock/thread fixes.
  No imports/market performance/DB/dependencies/public/live/AI changes.
  Actual feed/funding coverage, launcher/archive,013 settings/status adapter,
  Q36 profit epochs, manual recovery and Cockpit remain IP-090/IP-088.
  Raising the3–7 ceiling alone does not expand initial funded capacity.
  Historical artifacts/protocols preserved; old journal decoder unchanged.
  See docs/futures-paper-runtime.md.
- Q47 prioritizes Futures trading implementation after the leverage comparison:
 2× first Paper baseline; dashboard basket limit and actual-capital recommendation.
 IP-089 persists own USDT-Paper planning3–7, owner/trader CAS + atomic audit,
 default-off API/BFF/portfolio. Additive013 ONLY in fixture after rollback
 preflight, sha78f1c339f6ff8b5bf6827d7eae3d987b6ed6a8bd32b69dcfcc45a88a94753645;
 fixture001–012 and development migration set unchanged. Capacity helper
 retains all remaining regular/manual/fee reserves, acknowledged profit
 capacity and eligible asset count; future/stale cash or shortage rejects.
 Fixed acknowledged range amount cannot grow just because free cash grows.
 28 new/56 focused pinned cases/18 subtests, nine Cockpit tests, typecheck
 and pinned build passed. Runtime Futures cash/minimum-range adapter absent: recommendation=null,
 runtime_ready=false. Next IP-090: durable dedicated Futures Paper runtime,
 H1-RSI/stages/H1 protection/mark/funding, journal/restart, own dashboard
 and IP-088 recovery; then calibrated Bitget demo orders. More simultaneous
 coins do not guarantee greater stable returns; initial3–5, phased profits
 to7 retained. No live/public/AI activation. PR56 merged into PR55 branch
 8ffafea; PR55 now merged into main51c2f68 (GH/fetch ancestry verified). Current branch
 feat/m1-futures-paper-runtime. See docs/futures-paper-settings.md.
- IP-087 fully complete; no active job.3×106752/4×102760 commands,
  209512 total, eight final artifacts/13 unchanged completion hashes;
  eleven original native files still matchada2029. Original4× exit137
  preserved without receipt; readonly full restore completed without new
  market job. Twelve previous reference artifacts and15 sources verified.
  Final receiptsha
  0b382391c2fedb92d1c32a3094992a976f049c77b5dd09d769381066d8ad1b7c.
  3×+8523.18/DD23.54%/two liquidations/stages209/100/51/23/14;
  4×+9464.20/DD29.65%/three liquidations/stages164/76/38/17/10.
  3/2 eligible end slots, one BTC end-open each; no account halt or recovery.
  4× unrecorded admission counters absent, not zero.2× remains best reference.
  Recommend2× baseline/3×–4× regime research only; no changed approved range
  or active AI. Five recovery cases/13 subtests and five Cockpit cases pass;
  typecheck/build pass. IP-088 runtime/persistence/API integration remains open;
  UI/BFF default off, no public or broker activation.
  See docs/futures-moderate-results-20261113.md.
- PR55 was OPEN when IP-087 branched from4ad9a4e on
  feat/m1-futures-moderate-leverage. User requests3×/4× on same model axis
  and Q46 manual liquidation recovery with visible dashboard blockers.
  Separate moderate scenario/explicit flag/protocol; old constructor and
  2×/5×/10× identities retained. Protocolsha
  79308ab0b727f848ec1c446b096a1c501392ab8592ae6d67fbbc39a0669b760e.
  Three new/38 focused pinned cases/66 subtests pass. Only3×/4× new native
  jobs; twelve reference artifacts rehash before/after. Keep eleven grid
  implementation files frozen during fold. No automatic recovery in this
  leverage comparison. Q46 manual action retains losses/history and needs
  actual flat/order reconciliation and full new own budget; new RSI/leverage
  cycle afterwards. Native Futures are offline research, not runtime yet.
  IP-088 UI/core workflow separate, no live/public/AI activation.
  See docs/futures-moderate-leverage.md.
- IP-087 original3×106752-command restore complete (+8523.18/DD23.54%,
  two liquidations). Original4× native journal/26305 curve points complete,
  but process exited137 during restore; cause unconfirmed. Preserve original
  directory without receipt. Read-only futures_journal_metrics observer and
  complete-futures-moderate.py retain eleven original hashes atada2029,
  verify all sources/references/original bytes, then complete only4× restore
  in new20261113-h1-grid-moderate-completed output. No repeated market job.
  Normal/gap metric parity and five manual recovery cases pass (13 subtests).
  4× unrecorded admission/filter counters omitted, never reported as zero.
  IP-088 candidate + default-off dashboard/BFF implemented and tested;
  durable own Futures runtime/API/CAS reconciliation remains open.
  No production enablement or historical journal codec changes.
  See docs/futures-manual-recovery.md.
- PR54 merged: head0bcdcd2 ancestor of main9999671 (GH/fetch verified).
  IP-086 on feat/m1-futures-grid-leverage follows user's requested direct
  leverage comparison: same declared grid/cash/margin/price-guard economics,
  fixed whole-basket2×/5×/10×, no simultaneous Classic recalibration.
  Separate explicit grid_leverage_comparison flag and plan/profile protocol
  binding; original2× default digest/restrictions retained. Reuse verified
  IP-0852× receipt/four artifacts; only5×/10× new native jobs, one at a time.
  Frozen protocolsha
  c2d458f9a62331e94c96865fa7bc4a78039a3996e7de89180abc716edc2a2ac3.
  Six new/35 focused pinned cases/58 subtests pass; two strengthened
  synthetic restore cases additionally check foreign genesis rejection.
  Full native fold/restore complete:
  infra/local/futures-capital-research/20261113-h1-grid-leverage,
  implementation checkpoint8e440e2. Native5×96344/10×34545 commands,
  total130889; eight new artifacts/eleven unchanged start-end hashes.
  Receiptsha a1c7c03a0e6487f22024edf586d5a0378e88fe16beed764e4af4de1e00786dde.
  All252 new entries/126 normal exits/nine liquidations verified on grids;
  actual entry/decision leverage always equals frozen whole-basket scenario.
  2× reference+9596.82/DD18.01%/zero liquidations retained;
  5×+6434.15/DD29.44%/four liquidations, stages117/60/28/11/7;
  10×−1151.95/DD18.15%/five liquidations, stages19/7/3/0/0.
  No account halt, but stopped slots remain terminal:5× only BTC after
  2024-08-05;10× last real entry2022-10-11/last liquidation2022-10-13.
  10× is not three years active trading. Own unused stage capital remains.
  Further selective leverage needs frozen causal regime criteria;
  liquidation reentry requires separate reconciliation/recovery and real
  capital admission, no implicit reset. No active job.
  Full Classic mapping/historical broker acceptance remain
  separate; no AI/live/holdout/public/DB/dependency change.
  See docs/futures-grid-leverage-results-20261113.md.
- PR53 merged: headfa993f5 ancestor of main174ac6f (GH/fetch verified).
  IP-085 on feat/m1-futures-grid-comparison adds separate current-grid/5:
  current quantity/minimum/market bounds, adverse tick ceiling for buys/
  floor for exits, all six own-capital amounts and frozen2× unchanged.
  Fees/maintenance/funding/exact margin and old price guard retained;
  no public-tariff substitution or complete Classic order-freeze claim.
  Frozen protocolsha8f24a3f0d9a7ba0af3daf497bf5ed2925a5478db35da138ed96a2b95afe84a8d
  before performance; source metadata remains2026 Bitget on2022–2025 native
  Binance prices, no historical broker acceptance. Old profile digest matches
  frozen IP-082; all four old output artifacts rehashed unchanged.
  Thirteen new/122 distinct focused pinned cases/88 subtests pass across
  targeted runs. Corrected new genesis whitelist and funding test fixtures
  (same-time marks);109 legacy cases passed,24 affected cases rerun.
  Native job/full restore complete:
  infra/local/futures-capital-research/20261113-h1-current-grid,
  108427 commands/122675 retained IDs/four artifacts/eleven unchanged
  start-end implementation hashes. Exported receiptsha
  727911a2f49e9814c9aa488ad365a4e451dc7ae86bd933d0d522acb9f95debfd.
  Net+9596.82/DD18.01%,273 closures/233 positive/40 negative;
  no liquidation/account halt/margin rejection. Stages275/128/72/37/24;
  all536 actual entries/273 exits verified on frozen grids.
  Compared with IP-082: net+16.90, DD+0.40 percentage points, margin
  denials29→0;28 old price guards remain uncalibrated. Two end-open baskets
  valued at mark, last actual entry2025-07-29. No active job.
  Next: separate full Classic order-freeze/margin/price-guard calibration
  before further leverage comparison. No AI/live/holdout/public/DB/dependency
  change. See docs/futures-current-grid-results-20261113.md.
- PR52 merged: head8d71aeb ancestor of main5a89712 (GH/fetch verified).
  IP-084 on feat/m1-futures-broker-calibration captures one unsigned public
  Classic USDT contract GET (2026-11-13); five selected original objects
  and source hashes saved. Current quantity steps BNB.01/BTC.0001/ETH.01/
  SOL.1/XRP1; these are current Bitget rules, not historical Binance rules.
  Sixteen focused pinned cases/twenty subtests pass. Static probes of all51
  frozen IP-083 rows: no proposed quantity on current grid; floor alone
  covers all19 margin-only XRP residuals under unchanged old margin arithmetic,
  headroom.00377589–1.10892819 USDT. No price-grid/fee-freeze/acceptance/PNL claim.
  Exact USDT money quantum/rounding remain unknown, no epsilon introduced.
  Classic long opening loss applies order>mark, not mark>order;
  old price guard remains uncalibrated. No UTA formula transfer.
  Metadata receiptsha61c50ac6bc85b86ee176f1c7d926153d899f16c4b4cbeec35437a1a1a37d6e5c;
  probe receiptshad95eb94d18a46e67f67fd6e0f31de59cfd6186905715028de4be5cba64a22ab1.
  Ten baseline implementation hashes unchanged; no full fold/new performance/
  economic policy/runtime/DB/dependency change. Failed local captures/probes
  preserved without success receipt. Next IP-085: separate grid-aware frozen
  research assumptions before leverage comparison. See docs/futures-broker-calibration.md.
- PR51 merged by user; head7c239a2 is ancestor of main165c5f4
  (GH/fetch verified). IP-083 on feat/m1-futures-admission-audit adds a
  read-only reconstruction of remaining native admission rejections.
  Nine focused pinned cases/ten subtests pass; actual funding depletion
  and overlapping mark/margin denials verified synthetically.
  Full baseline fold/export complete after daemon interruption and a corrected
  JSON export (shallow dict primitive/text-byte mismatch); three affected
  pinned cases pass. Final output:
  infra/local/futures-admission-audit/20261113-native-export-corrected,
  109440 commands/530 entries/581 candidates/exact final receipt.
  Four original artifact and ten start/end implementation hashes verified.
  Audit receiptsha4e4b5bf91f13cd8771c0f18b051d28b79305a34e4e8695ea90f3d0faa8d5c86b.
  51 denied attempts/34 cycle-stages; 50 attempts/33 cycle-stages filled later.
  19 margin-only attempts are XRP rounding residuals below1E-8 with7.77–14.01
  USDT own restoration capacity; all filled later. One additional XRP attempt
  combines that residual with price bound. Other nine margin denials are
  first-fill mark premium, up to0.90 USDT; all filled later.
  32 price bounds are a model guard, not proven historical broker rejection.
  One XRP cycle49/stage5 price denial never fills. Next: money precision and
  broker/cost calibration, retain frozen reference and real cash constraints.
  Interrupted/failed earlier directories preserved without success receipt.
  No active job, new performance/risk rule/source or AI/live/holdout/public/
  DB/dependency change. See docs/futures-admission-results-20261113.md.
- PR50 merged by user; head6dfde31 ancestor of mainbde1cee verified via
  GH/fetch. IP-082 on feat/m1-futures-reserved-budget implements Q45's own
  reserved-budget instruction: separate reserved-cash/4. Funding debits
  own isolated cash, no additional global net-funding-quota halt. Only actual
  entry/exit fees and paid restoration consume wallet cost reserve.
  Restoration retains declared remaining regular entry/full exit fee backing;
  unused regular/manual capital never funds restoration. Actual cash,
  initialmargin and liquidation remain hard; full five fills are not promised
  after funding depletion. Q44 own profitable full closing exception persists.
  Frozen protocolsha
  b1892df1eac4a66f157b0576b1efef7017f0e62bccc10c2bedb110441316be21.
  183 distinct focused pinned checks/108 subtests passed (nine new).
  Native H1 job/full restore complete:
  infra/local/futures-capital-research/20261113-h1-reserved-cash,
  109440 commands/four artifacts/eight unchanged start/end implementation
  hashes verified before export. Receiptsha
  4e7d902c7127b317932c75e3b3878ffcaa3971c7863f077f477d2ca490713cec.
  Net+9579.93/DD17.62%,269 closures/no liquidations/no account halt,
  stages271/126/72/37/24; last real entry2025-07-29. Two end-open baskets
  valued at mark; no forced profit exits.29 declared-initialmargin and32
  fill-bound rejections remain; no budget/cash rejection. No active job.
  Historical policies1–3 frozen.
  No AI/live/holdout/public/DB/dependency changes.
  See docs/futures-reserved-budget.md and
  docs/futures-reserved-budget-results-20261113.md. User reviews/merges PRs.
- User confirmed PR49 merged; head0cd45d5 is ancestor of main0c0c7ce
  (verified). All ten corrected native jobs and full restores now complete:
  666180 commands/40 hashes; receiptsha
  979880a5b9fdcadc1a8aa8f11f23e7e1af158c86b68d4ea3d27c2b282470476e.
  Exported and rehashed BEFORE further implementation edits.
  Base2× H1/H4 protection nets+2507.71/+2410.79, no budgethaltes;
  5× and stress cases can exhaust real cost reserve; 10× loses all five
  slots to terminal liquidations. See docs/futures-cash-results-20261112.md.
  IP-080 now implements the already-authorized actual H1-RSI entry comparison
  on new feat/m1-futures-h1-entries: distinct signal policy/journal schema,
  old H4 identities unchanged, same full CashPlan/H1 protection and2×.
  Protocolsha23aefed3d96ff6cb9eb6b404209fc67f227529904131463941ec0c2fb7cb39f1
  was frozen before performance.85 distinct focused pinned tests/57 subtests
  passed (seven new). Native H1 job/full restore complete:46212 commands/
  four rehashed artifacts, receiptsha
  3c6fdfb5b1c5ec6129f9bc7e4c4f1368ec19761f06e0d628707f8b72f12ed130.
  Net+2643.89, DD17.62%,43 closures, no liquidations, stages43/23/15/9/7.
  Real trading stops2023-01-16: profitable BTC cycle4 (+446.84 net)
  costs22.09714550 exceed19.80198020 reserve at full exit, latching global
  budgethalt (command17473). This is not a three-year active H1 result.
  Q44 now explicitly CONFIRMED: only own completed basketprofit covers
  closing overrun. IP-081 separate CapitalRealizedCashPlan realized-cash/3:
  complete normal exit only, same symbol/cycle, net positive after all costs
  and at least entire overrun; never extra cash/profit credit. Open budgets,
  partial exits, other/unrealized profit, liquidations and existing halts
  receive no exception. All six-stage capital/manual reserves unchanged.
  174 distinct focused pinned checks/103 subtests pass (14 new across080/081).
  Frozen protocolsha719716bcc813c1fa22de769c2b86ed43d72b4e0d29a9d133065c06cf0cbf339a.
  Native Q44 job/restore complete after daemon restart, rehashed2026-11-13:
  infra/local/futures-capital-research/20261112-h1-realized-costs;
  64277 commands/four artifact/eight implementation hashes verified,
  receiptsha893bfedeb260b9f4b44589c2719a9135e4876ceda72c87f6285a5294b0c952db.
  Net+3928.28/DD17.62%,98 closures/no liquidations; stages98/48/30/16/13.
  Stops2023-10-02 at XRP cycle21 fundingbatch (command43858):
  open cost19.94101471 exceeds19.80198020 by0.13903451. Q44 does NOT
  exempt this open breach. Existing global halt remains terminal.
  This historical IP-081 remains frozen; Q45 now authorizes the separate
  IP-082 own-reserved-budget interpretation above.
  No AI/live/holdout/public/DB/dependency change. See
  docs/futures-h1-entry-results-20261112.md and docs/futures-realized-cost-results-20261112.md.
- IP-077 `ca98561` merged into main `ab3b4ab` (verified). IP-078 implements
  the complete ten-scenario native market job, explicit Open+1s exits/
  Open+2s same-price valuation/restoration/entries, funding/native offsets,
  terminal liquidation, event drawdown and end-MTM without forced profit exits.
  Seven new/115 distinct focused pinned tests and166 subtests passed;
  byte-identical cached capital JSON plus original335-command journal restore.
  One source cohort/scenario at a time on the2-GB host; failed/terminated
  output directories preserved without successreceipt. Current full native job:
  infra/local/futures-capital-research/20261112-market-canonical.
  All ten native reports/full restores complete:451193 journalcommands and
  40 hashed artifacts. Receiptsha9e7802ecbc7d99bb44d8430ae4b9200c37633cfab5d276c0f8ec5c3e31bc5897.
  Base H1 net2×+687.70/5×+1670.50/10×−625.65 USDT; H4−7.28/−213.35/−725.44.
  Findings are model-only: gross funding cap despite credits, and all-empty-slot
  range reservation halt trading early. Next IP-079: separate corrected cash/
  active-range profile before performance tuning; retain funded six stages,
  manual reserve, real capital/margin/liquidation constraints and frozen baseline.
  No public/DB/dependency/holdout/broker/AI activation.
  See `docs/futures-market-backtest.md` and `docs/futures-market-results-20261112.md`.
- IP-076 `29d76d9` merged into main `ef2aa9b` (verified). IP-077 freezes
  own economic protocol shaeb9a278513facb4f7560413c6ae269dc2fd44adf917eec00ebec9925ddcc8c06:
  five native BINANCE-prefixed slots,2×/5×/10× and H1/H4 protection plus
  predefined2× cost/path sensitivities (ten total). Fees/maintenance/lot/
  insurance are declared assumptions, not historical broker acceptance.
  Native funding reference uses settlement mark or explicit H1-open approximation;
  no timestamp shifts. valued_hour freezes exact boundary marks before day basis;
  atomic funding_batch keeps per-settlement IDs and full journal restore.
  Current liquidation checked before restoration/new price; no phantom recovery.
  Native preflight verified15 artifact hashes/263040 prices/16515 settlements,
  10937 exact-hour events/3363 groups;9595 native marks/6920 approximations.
  Successful receipt2252c6f78054a482a2eb67ecdc344d517aeb46083ce518141ccf0c00b549064c.
  27 new/56 distinct focused pinned cases passed. First failed/killed preflights
  have no receipt; preserve their directories. Cache datasetdigest per stream.
  No market performance, DB/migrations/dependencies or runtime activation.
  Next IP-074/IP-069: implement complete native market job and metrics/journal
  with all frozen scenarios, then report net results; no more source import needed.
  See `docs/futures-economic-profile.md`.
- IP-075 `fd99018` merged into main `d0fa375` (verified); user approves
  continuing and PR creation with working GH CLI. IP-076 adds own
  `futures_capital_journal.py` plus versioned larger capital identity policy:
  full genesis replay of H4-RSI/five stages/H1 or H4 protection, fixed
  leverage cycles, funding, day bases and terminal liquidation losses.
  Default250000 retained IDs, explicit max1000000; legacy max100000 unchanged.
  23 new/99 distinct focused pinned cases passed; synthetic five-coin1200h/
  6000-command/6050-ID full restore and all100005 retained IDs verified.
  Owned0600 create-only/exclusive file,512MiB/250000-command bound,
  acknowledged minimum receipt and unknownwrite stop/readback, no retries.
  No existing module/codec/dependency/DB/runtime mutation or market job.
  Next IP-074/IP-069: freeze economic costs/funding nominal/margin/liquidation/
  intrabar assumptions, then native net comparison on shared IP-075 source.
  See `docs/futures-capital-journal.md`.
- IP-074 `2d7878f` merged into main `507cb87` (verified). IP-075 adds own
  native H1 source/import for BNB/BTC/ETH/SOL/XRP,2022-08-01..2025-08-01:
  263040 trade/mark candles,16515 fundingevents,295 unsigned GETs. All fifteen
  saved hashes/digests and ten axes verified. SOL has75 additional unique
  settlements within8h diagnostic buckets in November2022; preserve them.
  BTC/ETH funding unchanged, six H1-aggregated versus native-H4 differences
  recorded; do not silently repair old sources or mix comparison axes.
  22 new cases/50 distinct focused pinned cases passed. No holdout, market
  performance or runtime activation. Next: frozen economic assumptions and
  full new-profile journal/identity capacity before net study. See
  `docs/futures-hourly-history.md`.
- IP-073 `b9a9c0e` merged into main `452c9d8` (verified). IP-074 adds
  `futures_capital_signals.py`: closed H4 RSI/rearm, five own-capital buys,
  frozen basket leverage and separate closed H1/H4 Supertrend protection.
  Explicit finer trade/mark observations, latched liquidation before new
  entries, truthful funding/partial-exit net floor; genesis-only start.
  27 new cases and105 focused pinned cases/46 subtests passed. Capital-only
  full-fill research, no broker/AI/runtime authority. Native H1 cohort,
  frozen market assumptions and new-profile full journal restore remain
  IP-074/IP-069 before market performance. See `docs/futures-capital-signals.md`.
- IP-073 implements Q41–Q43 in separate `futures_capital_research.py`:
  own-capital stages, frozen per-cycle leverage, account/stress diagnostics,
  reconciled own-basket liquidation and unused-reserve accounting. Capital
  admission/full synthetic fills only, not RSI or broker authority. Legacy
  pending/signal wrappers explicitly reject the new plan. No active AI,
  journal restore, native-market net result or runtime activation. Next IP-074:
  RSI/H1-Supertrend integration and frozen native Futures research profile.
  See `docs/futures-capital-research.md`.
- Q41,2026-11-12 supersedes earlier mandatory6%/8% account-admission guidance
  for the next Futures research variant: user requires the approved full
  six-stage budget, without account-loss/correlated-stress gates preventing
  its use. Record6%/8% as warnings and−50% correlated account stress as
  diagnostics in the new profile, not hard gates. Preserve actual budget,
  signal/manual-reserve, execution-integrity and liquidation constraints,
  and−55% emergency exit. Old frozen research/Paper profiles remain historical.
  Q42 resolves the table amounts as own entry capital; position purchase
  notional is that amount times leverage. User accepts liquidation before all
  five regular buys at higher leverage; no mandatory−50% survival gate for the
  new variant. Initialmargin/current liquidation/budget/order integrity still
  apply. Q43 confirms later AI regime/risk evaluation before the first buy
  freezes leverage for that entire basket, including all subsequent buys.
  No reassessment changes an open basket's leverage. Exact AI criteria remain
  unvalidated; no active AI or live/public activation.
  See Q41–Q43 in `docs/interview.md` and `docs/futures-capital-ladder.md`.
- Confirmed Q1–Q5: private invitation pilot, cockpit/backtests/paper before live,
  independent hard risk limits, controlled AI promotion, and free external
  tools/accounts first. TradingView Essentials is the existing paid subscription.
  Do not book additional paid services without a new concrete decision.
- Confirmed Q6–Q8: plan both Bitget and MT5 for the first release; modular
  monolith with separate workers, Python/FastAPI, Next.js/TypeScript and PostgreSQL;
  separate cockpit login with MFA.
- Confirmed Q9–Q14: BTC/USDT and ETH/USDT spot without leverage on H4;
  XAUUSD trend/pullback with H1 regime and M15 entries after validation;
  written crypto prompt over older images; 25% growing quote amounts, 5% drop
  from the last actual entry, -50% stress from the first entry; Docker Compose
  from the start; local Authelia OIDC/MFA with administratively provisioned users.
  Do not infer approval for systemd deployment.
- Confirmed Q15–Q22: RSI14/Wilder closed-H4 signals; Supertrend ATR10/Wilder ×3
  protection with net-breakeven floor and no further buys; crypto paper 10,000 USDT,
  each basket 500 principal +5 costs, 6% daily/8% initial loss and -55% first-fill
  exit; independent MT5 broker demo, 0.25% idea risk, one idea, 1% daily/5% initial loss.
  The sixth tranche is a reserved manual entry as clarified by Q23.
  Plan a public central HTTPS entry for the invitation-only pilot and existing free
  SMTP. Public rollout still needs approval.
- Confirmed Q23–Q28: keep the buffer exclusively for a manual entry and inform
  the user; no automatic -40% trigger. Administrative MFA reset after email
  confirmation; MT5 is on a separate home-network server, using an outbound
  authenticated HTTPS bridge. Research targets: 3 years crypto/2 years gold,
  positive independent net holdout, PF >=1.2 and 30 baskets per crypto asset/
  100 gold trades in holdout. Pilot backup targets RPO 24h/RTO 4h with encrypted
  external and protected offline copies. M1 scope is confirmed; actual AI,
  full news/calendar feeds, live/FTMO/customer decisions follow later gates.
  Q29–Q30 confirmed: buffer after five regular stages, one manually confirmed
  entry, no RSI required but price <=95% last regular fill; preview/MFA and all
  risk/protection gates. Once-only cockpit notice plus optional user-enabled email.
  Do not simulate hindsight-selected manual fills as automated performance.
- M1 substantive interview decisions Q1–Q30 and Q31 final shared understanding
  are confirmed. The user explicitly instructed implementation to begin.
  Reviewable summary: `docs/implementation-brief.md`.
- Original requirements: `docs/project-info.md`; complete draft: `docs/concept.md`.
- Architecture/stack proposals: `docs/architecture.md`; trading: `docs/trading.md`.
- Track work in `docs/tasks/board.md`, milestones in `docs/roadmap.md`,
  deferred work in `docs/backlog.md`, and user decisions in `docs/interview.md`.
- Read `docs/memories/decision-log.md` and `docs/memories/gotchas.md` before
  implementation; consult `docs/inventory.md` before reusing legacy code.
- Preserve the original project prompt. Label unresolved requirements and
  proposed defaults explicitly; an unanswered interview question is not approval.
- Local bootstrap and M1 implementation are authorized. Keep live trading and
  public/production rollout behind their separate approvals.
- The user explicitly authorized autonomous local commands and asks for concrete
  interim acceptance notices. Continue routine local implementation without
  repeating permission questions; tool sandbox escalations still apply.
  Reconfirmed2026-11-08: execute local commands independently, without renewed
  routine approval questions. Production deployment remains separately gated.
- The user explicitly authorized intermediate commits and GitHub pushes.
  Push reviewed feature checkpoints with the existing repository deploy identity;
  this does not authorize production deployment, history rewrite or force-push.
- 2026-11-12: user also authorizes creating Pull Requests; they review/approve
  them themselves. No merge authorization inferred. Existing deploy SSH identity
  supports pushes; PR creation still requires an authenticated GitHub API/plugin.
- User provisioned GH CLI2.46.0 on host; authenticated cadm-balzer with
  repo/read:org verified. Use `gh pr create --body-file` for reviewed checkpoints.
  Network sandbox can falsely report an invalid token on `gh auth status`;
  retry outside it before changing authentication. Never print `gh auth token`.
- Default foundation: `infra/README.md` starts five services behind loopback and
  the optional offline research worker. Immutable H4 snapshots, frozen jobs and
  persisted net results/equity charts are implemented. A real 90-day BTC import
  tests the workflow; it does not satisfy the three-year/holdout validation gate.
  Broker execution, recovery and pilot operation remain unfinished.
  Generated `infra/local/` is ignored and never a build context.
- Existing reference repositories: `/opt/investalo-trading-system` and
  `/opt/investalo-autotrader`. Treat them as read-only references unless work there
  is explicitly authorized. Their strategies need independent net-cost validation.
- Bitget account clarification after Q31: the user's funded account is Classic
  with separate spot/futures wallets. Each platform user creates a dedicated key
  in their own Bitget account (API key, secret and passphrase). Initial private
  adapter is Classic V2. Keep wallet capital separate; do not infer permission
  for futures trading, transfers or real-money activation from funded balances.
  Connection/onboarding scope: `docs/bitget-connection.md`.
  Isolated stdlib Classic read core: `integrations/bitget/README.md`, 24 offline
  tests in `tests/bitget`. Private store/onboarding integration exists below;
  actual user keys, HTTP/UI and broker calls remain IP-009/IP-015.
  Only three fixed GET paths.
  User accepted checkpoint `3052560` and will merge it themselves.
  GitHub default branch is `main`; verify merge state before changing branches.
  Main now contains accepted checkpoint and acceptance note (`3fd95b1`), verified
  at `d3b31e2`; envelope checkpoint `7f83b33` merged into main, verified at
  `71e57f1`; store checkpoint `46860ab` merged into main, verified at `b3030de`;
  onboarding checkpoint `69a1f8b` merged into main, verified at `56070ba`;
  step-up checkpoint `d57bd56` merged into main, verified at `b6198f7`;
  registry checkpoint `6a18102` merged into main, verified at `f422a90`;
  current work branch: `feat/m1-paper-preview-integration`.
  Isolated AEAD core: `packages/credentials/README.md`, 20 offline tests with
  pinned cryptography and a separate hardened Compose check.
  Credential store: `services/credentials/README.md`; migration003 and current
  AAD/CAS/rotation/revocation verified with 19 client +18 actual PostgreSQL tests,
  four provisioning tests and a rolled-back role-drift probe. Both local DBs
  `investalo` and `investalo_credentials_checks` now have001–007 applied.
  Applied migrations are immutable in either database.
  Credential LOGINs are bound through SESSION_USER to one active tenant/user;
  runtime/research cannot read tables or execute credential functions.
  The administrative check profile mounts migration credentials; it is not a
  restricted runtime service.
  Private `BitgetOnboarding` connects the existing Classic probe, canonical
  triple codec, store and dedicated request-bound one-use assertions.
  Migration004 commits a globally unique JTI before probing, rechecks actor/
  epoch/reauth/account/versions/time and finishes write/audit in one transaction.
  SQL trusts Python signature verification; direct003 functions remain trusted
  primitives, without a universal MFA guarantee. The007 proof remains separate
  from003/004 credential execution.
  `DevelopmentKeyFileProvider` explicitly requires development mode and fixed
  trusted fingerprints, ownership/modes and 32-byte KEKs; no production provider.
  Tests use synthetic assertions/keys/broker responses with actual PG.
  120 checkcontainer tests passed: 19 client, 41 onboarding units, 60 actual PG
  (18 store, 30 authorization, 12 synthetic Bitget/AEAD flows). IP-030 complete.
  Credential HTTP/UI, physical browser step-up and actual user credentials remain unfinished.
  Additive005 exposes only authenticated own account/connection metadata to
  the runtime LOGIN; no UID/envelope/key material or direct private-table rights.
  112 API/worker and120 credential regression tests passed after005.
  Prepared BFF state binds session/CSRF/actor/tenant/epoch/target/CAS and an
  opaque preview token against stale tabs. All sensitive HTTP/UI steps stay off.
  Authelia4.39.28 password reauth preserves old second-factor state; auth_time
  plus amr=mfa proves no fresh second factor. Do not weaken this release gate.
  User explicitly approved additional free Cockpit passkeys for account changes.
  SimpleWebAuthn14.1.0 checks UV/UP/exactRP/origin/challenge/owner/key/counter.
  Additive006 implements durable FORCE-RLS registry, one factor per tenant/user/
  RP and RP-wide credential uniqueness including revoked rows. Administrative
  enrollment uses manually attested email approval plus opaque confirmation UUID;
  32-byte bearer ticket is stored only as hash, max600s, with claim committed
  before crypto and max120s enrollment. Local BFF/UI enrollment binds current
  actor/epoch/session/CSRF/Origin and consumes each attempt once.
  ES256/UV/UP/fmt=none registration is a candidate, not first-use private-key
  proof; a fresh assertion remains mandatory before sensitive actions.
  Admin revocation advances global user auth_epoch/reauth_after and invalidates
  all tenant sessions. Terminal tombstones prevent recovery/re-enrollment;
  BL-025 remains open. SQL assertion CAS is a trusted primitive without challenge
  replay proof; no unbound HTTP CAS endpoint. Physical browser acceptance and
  credential integration remain IP-033; account changes stay disabled.
  Migration006 passed293 API/worker checks including67 actual registry/API PG
  cases;120 credential regressions and115 cockpit tests passed. Typecheck,
  builds and48 real HTTPS checks passed; two independent reviews found no blockers.
  A complete synthetic BFF enrollment is now verified in IP-037; physical device
  proof remains IP-033.
  Applied001–007 are immutable.
  Session TTL store holds enrollment attempts only;
  preserve original OIDC claims. See `docs/passkey-step-up.md`.
- User explicitly approved the public development preview on2026-11-07 after
  adding auth DNS. Both cockpit.investalo.de and auth.cockpit.investalo.de now
  resolve to5.45.96.83 and serve valid Let's Encrypt certificates through Caddy.
  Active opt-in `--file infra/compose.public-preview.yaml` exposes only edge80/443;
  default Compose remains local and must not accidentally replace the overlay.
  Twelve preparation/provisioning tests and48 real public HTTPS checks passed;
  certificate persistence after restart and original identity/data bindings verified.
  The separate public-issuer synthetic user explicitly shares the existing
  development tenant; old user, worker, keys and factors remain unchanged.
  RP/credential ownership is not migrated. IP-035 complete; BL-026 TLS operations
  and full pilot/production acceptance remain open. Account changes/live remain off.
  See `docs/https-entry.md`.
- HTTPS checkpoint `35960f3` is merged into main `e741c6b` (verified).
  User confirmed successful public browser login and Google Authenticator setup,
  accepted the visible progress, and instructed continued M1 work.
  IP-036 implements the internal durable target-bound passkey proof in additive007:
  committed one-use claim before crypto, RP-wide unique challenge, immutable
  actor/session/CSRF/origin/old OIDC time/metadata/factor bindings, atomic
  counter/version CAS plus grant, and own-preview confirmation consumed once.
  API/SQL trust the authenticated BFF crypto verdict; original OIDC claims stay
  unchanged and checked_at is separate. Confirm reports execution_enabled=false;
  no account-action browser routes or003/004 credential execution enabled.
  Full regression:461 API/worker (70 new actual PG),143 cockpit (28 new crypto),
  120 credential checks, typecheck and pinned builds passed; independent reviews
  found no blockers. Both DBs001–007 immutable. Running preview containers were
  not recreated. Hardware/browser acceptance and credential integration remain
  IP-033; retention/rate operation BL-017, recovery BL-025.
  See `docs/passkey-action-proofs.md`.
  Implementation checkpoint `9b47ae1` and acceptance note `4c9f63f` are merged
  into main `2c996d5` (verified). If the inherited SSH agent stalls, use the existing deploy identity
  with IdentityAgent=none and strict host-key checking (see `TOOLS.md`).
- IP-037 connects007 to gated proof-only `/security/passkeys/verify` and four
  `/api/passkeys/actions/` POST routes. Explicit
  `COCKPIT_PASSKEY_PROOF_PREVIEW=1` is required; default and public Compose keep
  it off. Pass the immutable session that authorized HTTP CSRF to the adapter;
  recheck identity/epoch/original OIDC time/expiry/CSRF/origin after awaits.
  Browser receives only safe preview/options/grant fields; tokens remain in
  page memory. Enrollment preserves original expiry and requires authoritative
  factor readback after write. 265 Cockpit tests, typecheck and pinned build,
  90 isolated HTTPS/BFF/API/PG checks, nine disabled checks and eight fixture
  preparation security tests passed; independent review has no remaining blocker.
  Test services use dedicated synthetic keys, fixed protected `/tmp` state and
  the fixture DB, no host ports; all are stopped. Running public services were
  unchanged and remain healthy (HTTPS200). No migrations/dependencies changed.
  These checks use synthetic P256/approval, not physical devices or real email
  attestation. Public activation, physical acceptance,003/004 integration,
  recovery and pilot operation remain open. See `docs/passkey-browser-proof.md`.
- IP-037 checkpoint `84f7633` is merged into main `512c096` (verified).
  IP-038 adds an isolated versioned TS/Python passkey credential assertion
  contract: distinct audience/kind, purpose receipt, actor/session/target/CAS,
  metadata digest and exact body bytes. Preserve original OIDC time; fresh
  passkey check and credential consent times are separate. Do not fabricate AMR.
  The receipt parser accepts trusted server inputs; it cannot prove durable
  issuance. Signing and verification are repeatable, with no DB consumer.
  A007 proof-only confirmation is not credential consent. Explicit purpose
  authority and global consumption are implemented by IP-039 below; final
  credential writer integration remains open.
  New signer/verifier have no HTTP/runtime caller; old contracts and001–007
  remain unchanged. Optional `credential-assertion-checks` runs offline tests
  without network, secrets, mounts, ports or DB dependencies; existing services
  are unchanged. Physical acceptance, integration and recovery remain IP-033.
  333 Cockpit tests,77 offline onboarding tests on host and pinned Python3.14.10,
  109 actual TS/Jose/Python checks, typecheck and pinned Cockpit build passed.
  Independent review has no remaining blocker. Historical461 API/worker,
  120 credential and99 HTTPS fixture cases were not rerun. Public services
  remain unchanged/healthy/TLS200, proof flag off.
  Contract and validation: `docs/passkey-credential-assertions.md`.
- IP-038 checkpoint `8bb64db` is merged into main `13ba2e2` (verified).
  IP-039 adds explicit purpose authority in008: purpose/origin/body digest
  frozen at prepare, explicit consent only from a still-granted007 proof,
  global one-use consume and a separate final transaction lock.
  A proof-only007 confirmation cannot be converted into credential consent.
  The private client verifies the dedicated30-claim assertion before DB access
  and returns a client-bound handle only after acknowledged consume commit.
  Unknown commits never trigger automatic retries. SQL trusts authenticated
  Python/BFF crypto; it is not a signature verifier. Current SESSION_USER actor,
  epoch/reauth/original OIDC, factor, metadata/CAS and clock are checked at both
  boundaries. Final lock is terminal across commits, repeatable within its TX.
  No003/004 executor, HTTP route, broker or runtime activation is connected.
  Reviewed008 was preflighted in a fully rolled-back transaction, including
  actual runtime preparation, then applied ONLY to investalo_credentials_checks.
  Its immutable checksum is9328008652ad697a306093301d9488fe3e0b184a3ffd8333f7beda5924712c57.
  Development DB investalo remains001–007; never blindly run default migrate/up.
  271 credential tests (19 client,95 offline,157 actual PG,97 new PG cases),
  rerun461 API/worker checks and pinned migrate/storage/API-check builds passed.
  Independent review has no blocker. Public services unchanged/healthy/TLS200.
  Historical333 Cockpit/109 interop checks were not rerun; TS signer unchanged.
  Validation and remaining integration: `docs/passkey-credential-authorizations.md`.
- IP-039 checkpoint `389082a` is merged into main `be13145` (verified).
  IP-040 connects the private `PasskeyBitgetOnboarding` executor:
  committed008 consume before any read/probe, separate008 lock +003 AEAD
  mutation +009 terminal completion in one final transaction. Exact verified
  claims/SESSION_USER/current lock XID and permitted postmutation CAS state
  are required; actor/factor/account/time remain current. Clock is checked
  after audit/FK waits. Failures roll back final write/lock/completion while
  consume remains; unknown commits never retry or overwrite completed audit.
  Revoke needs no key read/decryption/probe and permits paused accounts.
  009 passed fully rolled-back DDL and actual failed-completion preflight,
  then applied ONLY to investalo_credentials_checks. Its immutable checksum:
  435d658458c6be7359ab19ad575421fb843c8756975710cc651eff41c4d62b75.
  Old001–008 unchanged; development investalo remains001–007. No HTTP caller,
  real broker transport/key intake or public flag activation. 356 pinned
  credential tests passed (19 client,116 offline,221 actual PG;64 new PG),
  including real signed receipts, AEAD writes, audit-wait expiry and unknown
  commit cases. Pinned builds and independent review passed. Public services
  unchanged/healthy/TLS200. Rerun461 API/worker tests passed against fixture009.
  Contract: `docs/passkey-credential-execution.md`.
- IP-040 checkpoint `3476f74` is merged into main `0fd25b6` (verified).
  IP-041 implements private BFF orchestration and default-off008 API
  prepare/authorize routes, preserving the original session and explicit
  credential consent. Integration checks use synthetic keys and the isolated
  fixture database. No browser credential intake, runtime credential service,
  public flag or migration activation is included in this checkpoint.
  Original session/CSRF/Origin/OIDC and current actor/factor/metadata remain
  bound after awaits; explicit credential consent cannot reuse007 proof-only
  confirmation. Exact private body stays solely in trusted caller memory.
  572 API/worker tests (111 new:87 unit,24 actual PG),385 Cockpit tests
  (52 new),299 real synthetic TS/WebAuthn/HTTPS/API/PG/Jose/Python/AEAD/009
  checks, typecheck, pinned builds and independent reviews passed.
  Existing001–009 immutable; investalo001–007, fixture001–009 verified.
  Historical356 credential tests were not rerun; private Python/SQL unchanged.
  User restarted host; protected synthetic /tmp state regenerated by the
  existing preparation script, then fixture completed. Fixture APIs stopped;
  six public services healthy, regular TLS HTTPS200. See
  `docs/passkey-credential-cockpit.md` for remaining browser/runtime gates.

- IP-041 checkpoint `cd66c3a` is merged into main `c573ab3` (verified).
  IP-042 implements an injected private development HTTPS transport with mutual
  TLS, a dedicated CA and pinned BFF client certificate. Trusted original
  session context is separate from the opaque credential JWT; actor/role/DSN
  selection remains fixed server configuration. Only synthetic fixture checks;
  no production launcher, runtime key provider, browser intake or public flag.
  The stdlib HTTP server is development-only, never a production acceptance.
  User reconfirmed continuing M1 and the need for longer BTC backtests:
  three-year BTC/ETH research and independent holdout remain IP-011/IP-013/BL-018;
  the current90-day snapshot is only workflow proof.
  376 pinned credential tests (20 new HTTP/mTLS),440 Cockpit tests (55 new),
  typecheck and346 real mTLS/HTTPS/WebAuthn/API/PG/AEAD checks passed.
  Existing pipe flow306 checks rerun/passed; overlapping runs are not additive.
  Independent review has no remaining blocker; prior572 API/worker tests
  were not rerun (API/migrations unchanged). Fixture APIs stopped, six public
  services healthy, regular TLS HTTPS200; DB007/fixture009 verified.
  Pinned Python/Node fixture and Cockpit builds passed; running preview
  containers were not recreated. No new dependencies or migrations.
  Contract: `docs/passkey-credential-https.md`.

- IP-042 checkpoint `94fb73b` is merged into main `6300971` (verified).
  IP-043 adds an explicit synthetic-only development credential launcher and
  isolated container. Fixed fixture DB/LOGIN, actor and008/009 capabilities
  are verified before listening; ambient PG options are rejected. Owned0400
  files pin separate signing/KEK identities and the mTLS client certificate.
  Exact synthetic canaries are required before verifier/consume; broker is
  synthetic. Runtime mounts no migration/API/research password or BFF client
  private key. Administrative setup/audit mode mounts no credential LOGIN
  password and never calls the executor. New per-run UUID state is create-only;
  no new dependencies or migrations. Stdlib HTTPS/file provider remain
  development-only; production server/provider, physical/browser acceptance
  and real keys/broker remain open. See `docs/credential-development-service.md`.
  401 pinned credential tests with52 subtests (25 new launcher cases),10 host
  preparation tests and440 integrated restricted-service/mTLS checks passed.
  Default image without development opt-in rejects before network startup.
  Pinned runtime/Python/Node builds and independent review passed.
  Historical injected HTTPS387 and pipe329 checks rerun/passed; overlap is
  not additive. Prior440 Cockpit/572 API-worker suites not rerun; app code
  unchanged. All migration checksums normal007/fixture009 verified.
  Fixture containers stopped, six public services unchanged/healthy,
  cockpit/auth regular TLS HTTP200.

- IP-043 checkpoint `998bb90` is merged into main `9f2a9a5` (verified).
  IP-044 replaces the synthetic service's stdlib HTTP engine with the existing
  pinned Uvicorn/h11 stack. Controlled accepted sockets bound TLS handshake
  and absolute deadlines; peer fingerprint and raw framing are checked before
  parsing. Socket and executor work capacity remain separate across disconnects.
  The launcher remains synthetic-only; no production/provider/broker/public
  activation or migration changes. See `docs/credential-asgi-transport.md`.
  419 pinned credential tests and52 subtests passed, including18 new actual
  TLS/ASGI cases and221 existing actual PG cases. 451 restricted-service/mTLS
  integration points, both Python builds and independent review passed.
  Default image rejects startup without --development. Historical440 Cockpit/
  572 API-worker and older HTTPS/pipe integrations not rerun; code unchanged.
  All migration checksums normal007/fixture009 verified, testcontainers stopped,
  six public services unchanged/healthy and cockpit/auth regular TLS HTTP200.

- IP-044 checkpoint `9555624` is merged into main `dcb9feb` (verified).
  IP-045 implements an isolated browser credential flow: bounded
  session-bound continuations, three strict HTTP phases, browser memory only
  and explicit credential consent after the passkey. Runtime providers and
  public activation remain separate gates; fixtures use synthetic keys.
  540 Cockpit tests (100 new), typecheck, pinned Cockpit/Node fixture builds,
  481 actual controller/HTTPS/restricted-service checks and six actual Next
  default-off route checks passed. Existing service regression460 checks
  passed; overlapping runs are not additive. Final independent review has
  no blocker. Python/SQL suites419/572 not rerun; no dependency/migration
  changes. Normal007/fixture009 checksums verified, testcontainers stopped,
  six public services unchanged/healthy, cockpit/auth regular TLS HTTP200.
  The runtime browser provider deliberately returns unavailable until its
  signing/mTLS identity is provisioned; no flags enable arbitrary key intake.
  The activated fixture uses an injected synthetic cookie resolver, not actual
  Next session storage, browser SameSite or physical authenticators.
  Real provider/key operation, Next/device acceptance, quotas/worker routing,
  reconciliation/recovery and real broker/egress remain open.
  See `docs/credential-browser-flow.md`.
- User confirmed IP-045 merged; checkpoint0a0751b is ancestor of main073c474
  (verified). The user explicitly asks to prioritize the actual trading and
  backtesting system. Continue IP-011/012/013 with multi-year BTC/ETH research
  and then Paper; defer further credential runtime activation. Public-data
  backtests need no private keys. IP-046 technical protocol is recorded before
  performance: fetch2022-08-01..2026-08-01, research first3y, reserve last1y
  solely as holdout. These explicit checkpoint windows are not an approved
  economic validation split or altered strategy. Previously evaluated90-day
  BTC demo is excluded; no ordinary holdout job/worker access.
  See `docs/long-history-backtests.md`.


- IP-046 complete: public BTC/ETH sources8766 H4 bars each, research6576 and
  reserved holdout2190, all gap-free. Exact immutable window CLI; operator
  holdout staging uses existing administrative rights, no new API/SQL grant.
  Both actual public-development research jobs succeeded and their net metrics
  match deterministic core replay exactly. Only research simulated; read-only
  audit confirms four window datasets, no full source import, zero holdoutjobs.
  66 pinned core tests/33 subtests,5 metadata fixturetests,572 API/worker and
  48 actual HTTPS checks per asset passed; independent review has no blocker.
  NormalDB007/fixture009 immutable; public six services unchanged/TLS200.
  Full api-checks MUST use -e PGDATABASE=investalo_credentials_checks, because
  its default normalDB lacks008; never migrate normalDB to repair tests.
  ETH HTTP fixture reads bounded pinned Next JSON clientprops, not browser
  hydration. Economic validation/costcalibration remain open. Next is IP-047:
  persistent simulated paper orders/fills/risk/journal, same core, no keys/live.
  Frozen protocol: docs/research-protocols/crypto-h4-20261108.json.


- 2026-11-09: IP-046eb62176 merged into maindd1903b (verified). User explicitly
  requests lower LLM/API costs: small scoped reads/outputs, bounded checkpoints,
  no repeated broad tests or extra agent calls for routine work. Persist this
  preference; never claim a numeric cost reduction without billing evidence.
  IP-048 adds incremental PaperRunner/checkpoint/journal contract inside IP-047.
  84 pinned focused tests/48 subtests pass,14 new Runner cases. Existing defaults
  and dependencies unchanged. Restore binds actor/account/config/cost/mode;
  no DB writer/feed daemon/HTTP activation yet. Next: PostgreSQL CAS and atomic
  append-only journal, then worker/Cockpit. See docs/paper-runner.md.

- IP-048 checkpoint `fe6309a` merged into main `dc60c19` (verified).
  IP-049 implements private PaperStore and atomic010 checkpoint/journal CAS.
  Dedicated paper LOGIN uses SESSION_USER account binding; no direct tables,
  credential access or new runtime/research rights. SQL trusts Python economic
  calculations. Require fresh non-autocommit connections; unknown commits
  require readback, never automatic retry. 78 pinned tests/15 subtests passed,
  including29 actual PG cases; independent review has no remaining blocker.
  Reviewed010 applied ONLY to investalo_credentials_checks after rolled-back
  DDL/worker/failure preflight. Immutable SHA256:
  812a0a1f1702f09ef3b9410640eae7b60498320326888a86c494a83f8f3f5797.
  Development investalo remains001–007; fixture001–010 verified.
  NEVER default migrate/up to repair tests. Fixture-only TLS/SCRAM HBA added;
  PG config reloaded, public containers not recreated, cockpit TLS200.
  Synthetic fixture password rotated after a connection trace; factory errors
  now sanitized. No real credentials affected. No builds/dependencies added.
  IP-047 next: public market feed, running Paperworker and Cockpit status.
  See docs/paper-postgres-store.md.

- IP-049 checkpoint e0cfb45 merged into main1a805e5 (verified). IP-050 connects
  fixed unsigned Bitget SPOT ticker/current-candle GETs to PaperRunner/Store.
  BTC/ETH,40 closed-H4 warmup, complete coverage/revised overlap/fresh real
  bid/ask, no historical fills or manual approval. Every input commits atomically;
  unknown commit stops process, next process reads state before new inputs.
  Only explicit --once or --cycles1..100 accepted. Continuous operation gated:
  REST polling cannot reliably supply exact midnight baseline required by core;
  daily_baseline_required stays enforced, no current-equity substitution.
  Isolated fixture overlay has own Paper LOGIN/CA only, no ports/admin keys,
  separate development egress bridge, existing pinned image/readonly source.
  Real public feed40bars each; actual cycles82/84/86 then restart88, zero fills.
  151 pinned tests/48 subtests,30 actual PG; independent bounded review green.
  Normal007/fixture010/checksums unchanged, no migrations/dependencies/builds.
- IP-050 checkpoint af65c51 merged into mainb9d4b41 (verified). IP-051 adds
  read-only own-tenant Paper status/journal API and gated Cockpit panel.
  API_PAPER_STATUS_PREVIEW and COCKPIT_PAPER_STATUS_PREVIEW default off;
  Default Compose/public preview unchanged. Stored inputs do not prove a
  running worker; historical/missing valuation and absent daily baseline
  are explicit. No strategy, risk, writer or execution change.
  Reviewed011 preflight fully rolled back, then applied ONLY to
  investalo_credentials_checks; normal001–007/fixture001–011 and all applied
  checksums verified. Applied011 immutable SHA256:
  8065031b7eb57486013282e84b91bd6fb3c205155f9aec1ca81b5470b9430f72.
  Restricted runtime function rechecks active user/member, original OIDC and
  epoch; SQL trusts authenticated API and transaction-local identity GUCs.
  No direct Paper table/writer rights. 170 pinned targeted tests/48 subtests
  (37 actual PG/API),16 Cockpit contract/SSR panel tests, typecheck/pinned build
  and scoped independent review passed. No new dependencies/broad credential
  repeats. Existing public containers unchanged/healthy, cockpit TLS200.
  Q32 was pending at this checkpoint; approved and implemented by IP-052 below.
  IP-047/BL-028 continuous operation/activation still open.
  Contract: docs/paper-status-readmodel.md.
- IP-051 checkpoint05ea009 merged into main5d5c61e (verified).
  User explicitly approved Q32 H4-close midnight Paper model valuation and
  reminded RSI relevance. IP-052 adds day input paper-h4-close/1 before any
  new-day quote/fill. Prior persisted cash/inventory, exact BTC/ETH midnight
  bars, committed evidence and replay-stable baseline; no retroactive repair
  of already changed post-midnight inventory. Missing evidence blocks buys.
  RSI14/Wilder closed-H4 automatic entry/rearm rules,6%/8%, real quote fills,
  protection and latched halts unchanged. Manual sixth-stage Q29 unchanged.
  Historical simulator/frozen Research results unchanged. No competing Paper
  quote-driven day reset.012 guards frozen midnight candle digests across
  restart and exposes model label through default-off status API/Cockpit.
  Fully rolled-back actual writer/replay preflight and scoped review passed;
  012 applied ONLY to fixture, now immutable SHA256:
  b79857a01fa9eba1dbac5d9d46a10432723b4bd97e2b9ad89ca47c1198b2fa0a.
  Normal007/fixture012; no new dependencies/normal migration/public activation.
  190 distinct targeted Python/PG cases/48subtests passed (43 actual PG/API):
  full189 plus corrected invalid test OHLC/targeted3;17 Cockpit SSR/contracts
  and typecheck/pinned Cockpitbuild passed. Normal007/fixture012/all hashes
  verified; existing public containers unchanged/healthy/cockpit TLS200.
  Continuous service still gated on operational
  acceptance; bounded once/cycles remain. Contract: docs/paper-midnight-basis.md.
  Public six services unchanged/Cockpit TLS200; one-off fixtures stopped.
  Tests rebind fixed investalo_paper_tests LOGIN: prepare a new fixture/env after tests,
  never blindly reuse older account configuration. Next IP-047: safe daily
  baseline operation, dedicated persistent development identity and Cockpit.
  See docs/paper-market-worker.md; cost preference remains scoped work.


- IP-052 checkpointc1703c1 merged into maina996bf2 (verified).
  IP-053 adds fixed local fixture LOGIN investalo_paper_development and stable
  protected prepared/bound manifest; never rebind/rotate/unpause automatically.
  Repeated provisioning and four rolled-back privilege/binding drift probes pass.
  Explicit paper-development profile: no ports, own password/CA, readonly code,
  bounded resources/logs and restart:no. Strict development-loop fixes PG
  identity/config and rejects extra PG variables. Separate autocommit advisory
  singleton session with guards before writes/health; lost session/unknown
  commit terminal. CAS remains authoritative across cooperative check/write gap.
  Six consecutive failures stop; max24h for new cycle starts, not hard wall
  for already-running work.44 targeted pinned worker cases/3 provisioning units
  and actual restricted TLS/duplicate/release/session-loss/normal-DB denial pass.
  Real feed revisions82/84/86, fresh process88; no fills. Local service healthy,
  duplicate process rejected, controlled restart continued102+ after100.
  Synthetic account separate from rebinding tests; RSI/Q32/risk unchanged.
  No migration/dependency/public activation; normal007/fixture012 hashes verified.
  Public six services unchanged/TLS200, status flags off, fixture has no public
  user. Retention/quota/Egress/monitoring/recovery and actual midnight observation
  remain BL-028; next IP-047 user/status integration. Keep scoped checks for cost.
  Contract: docs/paper-development-runtime.md.


- IP-053 checkpoint03fee1e merged into mainb0827ba (verified).
  IP-054 activates read-only own Paper display within the already approved
  public DEVELOPMENT preview. Normal investalo and fixture now001–012;
  reviewed008–012 applied atomically only after full rolled-back DDL and actual
  own/foreign/epoch/old-OIDC/revoked-membership runtime preflight. Immutable files
  unchanged.008/009 expand private capabilities; actual sensitive flags/routes
  remain off, no credential launcher or key/broker/live activation.
  Stable investalo_paper_preview LOGIN/account under protected existing public
  owner tenant; prepared recovery verifies existing grants before mutation.
  No fixture copying/rebinding, no original user/tenant/research/factor changes.
  Exact normal TLS/SCRAM HBA, fixture/direct-table/other-definer denial tested.
  Strict paper_preview_once --once fixed normal DB/role/CA/secret; no retry or
  listener. Real run revision82/zero fills; RSI/Q32/risk/costs unchanged.
  Only API/Cockpit rebuilt/recreated. For future preview updates use BOTH
  --file infra/compose.public-preview.yaml and --file infra/compose.paper-preview.yaml
  with --env-file infra/local/paper_preview.env. Naked public overlay keeps
  display off and is its fallback; default Compose unchanged. Caddy/Auth/PG/
  Research and separate healthy fixture observation were not recreated.
  34 targeted pinned Pythoncases,5 stdlib provisions,17 Cockpit SSR/contracts,
  pinned builds and scoped review passed.29 real HTTPS/OIDC/MFA/BFF checkpoints
  show own state on overview/portfolio/journal, no cache, sensitive routes503,
  logout only test session/no research job. Both012 hashes and original stable
  fixture identity verified. This is a saved bounded-run state, not a confirmed
  continuously running preview worker or profitability proof. Next IP-047:
  own bounded preview observation; BL-028 midnight/Egress/quota/retention/recovery.
  Contract: docs/paper-preview-integration.md. Keep cost-sensitive scoped work.

- IP-054 checkpoint b48be7d merged into main 2a9efe0 (verified).
  User accepts the visible Cockpit progress and asks to prioritize planned
  strategy fine-tuning because absolute returns are small. IP-013 first
  diagnoses exposure/capital use, RSI entries, exits, costs and a comparable
  benchmark, then bounded chronological candidate validation. Stored IP-046
  research spans three years: BTC +132.63 / ETH +96.09 USDT per separate
  10,000-USDT account (~1.33% /0.96% total). No invested-capital return or
  independent profitability proof inferred. Holdout stays sealed until frozen
  selection; this request does not approve changing strategy/budgets/risk.
  Plan: docs/long-history-backtests.md#geplantes-feintuning.

- Q33 (2026-11-09): user plans 3–5 different crypto baskets concurrently,
  full account capital allocation and later AI evaluation after RSI signals.
  On explicit follow-up user confirms daily6% / initial8% remain binding.
  Allocation is not full investment authority; shared equity/reservations/
  portfolio risk can prevent stages or close baskets early. IP-055 prepares
  joint portfolio research, not an addition of separate asset simulations.
  Additional assets, exact budgets/reservation/priority rules remain to be
  specified. Current BTC/ETH500+5 spot profile and immutable results unchanged.
  AI market phase/Fear & Greed/news/halving context first in shadow mode with
  as-of information, versioned decisions and bounded token costs. Variable
  leverage/fewer stages are future candidates needing separate validated
  strategy/margin rules; no AI override of limits or delay of protection.
  Plan: docs/multi-basket-ai-plan.md; D-059 / BL-029 / IP-021/022/055.

- Plan9455bfe merged into mainef18d74 (verified). IP-056 prepares IP-055
  with separate offline
  joint BTC/ETH research on unchanged500+5 budgets/10k equity, not the expanded
  allocator. Complete atomic on_quotes validates all prices before shared risk;
  explicit historical midnight close checks previous6% before baseline reset.
  Single-quote/Paper/worker paths unchanged. Canonical aligned H4 and separate
  frozen policy digest; passive benchmark shares max budgets/costs/rounding/bid
  terminal valuation, without strategy risk exits or exposure matching.
  Actual6576 researchbars/asset: net228.716909USDT, maxDD0.6143546%,
  held principal time-average72.5594567USDT (0.7255946% initial). Benchmark
  net2577.902525, peakDD12.1144932%, initial loss3.4806339%/daily3.1920850%.
  Peak DD is NOT loss against8% INITIAL limit.56 baskets (BTC24/ETH32) do not
  prove per-asset holdout targets. Fixed file/hash/window replay uses research
  ONLY, no DB/broker/holdout access, migrations/dependencies/public changes.
  New coins requested; expanded budgets/stress/reservations/priority remain
  IP-055. Contract: docs/portfolio-reference.md.
  65 targeted pinned cases/26subtests +4 host inputguards, exact real research
  replay including benchmark loss bases and read-only final review passed.
  No new holdout/selection/physical-browser/public activation claim.

- IP-056 checkpoint698146f merged into main3bb0d0c (verified).
  IP-057 adds an unconnected stdlib proposal
  for equal3–5 slots, explicit cost reserve and bound immutable buy reservations.
  Shared cash/lifetime budget/min6%/8% headroom; proposed correlated50% stress
  counts holdings/pending/candidate plus unused fees once. Further-buy price
  caps <=first fill; no gain offset/silent clipping. Unknown/cancel-requested
  buys stay reserved and deny new purchases. No release/retry/reset or durable
  CAS/execution/authentication claim; caller supplies complete authoritative
  account evidence.10k/1% reserve permits~1002 initial aggregate principal;
  five first stages fit, later buys can fail. Larger budget/stress profile
  explicitly asked before research integration; no answer inferred, coins also
  undecided. Budgets do not renew on sale; cycle reuse/priority/research adapter
  remain IP-055.85 pinned targeted tests/65subtests,81 host tests/review passed.
  Existing strategy/DB/holdout/broker/public runtime unchanged.
  Contract: docs/portfolio-allocation.md; D-061.

- IP-057 checkpointd31dcf3 merged into main1f44b7f (verified). Q34:
  user explicitly accepts equal3–5 slots/1% principal cost reserve/additional
  correlated50% stress for offline research, retaining6%/8%. Reminds staged
  buys lower average cost.
  IP-058 connects the allocator to existing deterministic RSI/fill/portfolio
  core with its own allocated-rsi-research/1 config/state/report. Two closed
  RSI<30 bars first; further buys rearm>30 then<30 and >=5% below last actual
  regular fill;25% growing stages, five regular plus explicit manual sixth.
  Complete intent/dispatch assessment; own pending buy excluded at dispatch.
  Actual buy principal/all fees retained across partial/closed sales and
  duplicate fills. No cycles replenished yet; one full cycle per synthetic
  slot until its next contract. User explicitly asked now for coin selection
  and same nominal slot reuse after normal fully reconciled exits, no budget
  growth/partial-release/risk-stop automatic resume. Answers still pending;
  do not infer them from profile approval.97 targeted pinned cases/65subtests,
  93 host cases,12 final adapter cases repeated pinned/host and scoped review
  passed. No extra-market assets, profitability/MFAhardware proof, new
  dependencies, DB/holdout/broker/normal runtime or snapshot activation.
  docs/staged-portfolio-research.md; D-062.

- IP-058 checkpoint4f56024 merged into main7ec9b41 (verified). Current branch:
  feat/m1-portfolio-history-preflight at IP-059. User asked clarification of
  coin and reuse questions; answers subsequently confirmed in Q35 below. IP-059 public
  metadata/readiness only: five proposed SPOT USDT instruments online, exact
  first two2022-08-01 H4 bars/asset parsed (10 total). No complete three-year
  history/performance/holdout/market approval inferred. Current ETH minimum
  quantity0.0005 needs a separate future research constraint; don't add fields
  to frozen v1 rules/digests or treat current metadata as historical facts.
  Actual responses/timestamps/hashes in docs/research-protocols/
  portfolio-candidates-preflight-20261110.json. No runtime/DB/private/broker/
  strategy change. docs/portfolio-history-preflight.md; D-063.

- Q35 confirmed2026-11-10: BTC/ETH/SOL/BNB/XRP plus ZEC/HYPE/XMR/LINK/XLM/
  NEAR/BCH/LTC/UNI are candidates, not14 funded baskets. Capacity stays3–5;
  fixed nominal slots reusable after fully reconciled normal profit/trailing
  exits with fresh RSI/gates, no profit-based budget growth or risk auto-resume.
  IP-060 on feat/m1-candidate-pool-reuse extends unmerged IP-059b944be1;
  origin/main still7ec9b41 at start. Separate candidate-pool-rsi-research/1,
  slot assignment before first fill, current-cycle budgets versus lifetime
  audit, closed-cycle receipts and risk quarantine. Existing staged/v1 files,
  versions/digests, default symbols and runtime remain unchanged.
  PoolPlan accepts bounded technical symbols for fixtures/frozen cohorts;
  APPROVED_CANDIDATES separately records approved14. Canonical simultaneous
  signal priority is a frozen research default. Complete simultaneous marks
  required. Slot-projected unchanged allocation gates at prepare/dispatch.
  PoolInstrumentRules adds minimum quantity separately, rechecks rounded
  quote/quantity after slippage. Own report uses capacity for planned capital;
  benchmark_status=not_computed rather than overspending14 old full budgets.
  Public metadata13 online; XMRUSDT40034 at metadata/history. ZEC/HYPE/XLM
  have no two-bar sample at2022-08-01, launchTime is current provider metadata,
  not historical listing proof.20 sample candles total for10 candidates;
  no full-history/performance/holdout proof. Old record unchanged/new record
  docs/research-protocols/portfolio-candidate-pool-preflight-20261110.json.
  114 pinned targeted Trading/Paper/worker cases/65subtests,17 new pool
  cases and independent review passed. Natural synthetic OHLC creates15
  first-stage buys over3 RSI cycles,10 normal exits/releases, same fixed
  five-slot budgets. No manual fabrication. Final sell fee crossing daily
  limit directly tested. Extended data schema/full histories/frozen cohorts/
  comparable benchmark/actual net run and durable Paper integration remain
  IP-055/BL-029. No dependency/DB/runtime/public/broker activation.
  docs/candidate-pool-research.md; D-064.

## Trading and implementation invariants

- IP-06022534b7 merged into mainab928ee (verified2026-11-10).
  Q36 supersedes the no-growth planning preference: user wants staged reuse
  of realized closed-basket profits once a full basket range is fundable,
  confirmed option1: add funded slots from initial3–5 up to7, then increase
  future cycle budgets. At least3 additional reconciled closes per grant,
  net all costs/losses and already earmarked profit, one original full slot
  incl manual/cost reserve per grant. Open cycles keep frozen budgets.
  IP-061 adds separate seven-slot-profit-rsi-research/1 and variable per-slot
  research allocator; immutable epochs bind closure prefix/cash/equity.
  Earmarked future increases remain reserved while older cycles occupy slots.
  Original6% daily/8% initial loss bases, cash/equity/stress/reconciliation
  gates stay unchanged; no runtime/live activation. Existing pool v1 remains
  fixed comparison baseline. Actual expanded historical net comparison,
  durable reservation/reconciliation and Paper integration remain IP-055.
  docs/profit-etapes.md; D-066. Branch feat/m1-seven-slot-profit-research.

- Q37 explicitly changes the later trading target to Futures, with
  phase-dependent2x–10x only on strong causally evidenced uptrend signals.
  User confirmed isolated USDT-M long-only; each basket's budget is actual
  capital incl entries/costs/explicit margin buffer, no automatic contributions
  from other baskets. Keep−50% stress and6% daily/8% original account limits;
  reduce leverage or block entry if collateral/liquidation gates fail.
  Stress is50% of first actual fill at every stage, including no RSI/rearm.
  Unposted reserved margin does not protect an immediate gap.
  No guaranteed minimum leverage or live/account settings activation.
  AVAX/HBAR/TRX/BGB/BAT/RENDER are optional substitutes for XMR/ZEC/HYPE/XLM;
  final replacement cohort not frozen. IP-062 public ClassicV2 check found20
  normal perpetuals and52 early trade/mark bars across13 contracts.
  AVAX/TRX early2022 samples available, other four alternatives not; XLM
  futures has samples despite prior Spot absence. RENDER current funding4h,
  others8h; do not treat current metadata as historical.
  Existing Spot strategy/data/results/runtime whitelist remain unchanged.
  Futures need separate nominal/margin/free collateral/funding/maintenance/
  liquidation model, contracts/price-type snapshots and net research.
  Exact regime/leverage mapping, budget split and open-cycle regime-change
  rules still unresolved; AI cannot relax independent risk gates.
  IP-063/BL-030; docs/futures-research.md; D-067.
  IP-06154d2a7d and IP-062f6617b6 merged into main168219f, verified.
  IP-0630cf8a2b merged into main6d06ec5, verified.
  IP-0647007e90 merged into mainab2b6bb, verified.
  IP-06512c2b6c merged into mainffd4211, verified.
  IP-06640d8ba6 merged into main1d06dd3, verified.
  IP-067f18188d merged into mainf844b66, verified.
  IP-06891a1547 merged into main56877b0, verified.
  IP-06957b2858 merged into mainf37be4b, verified.
  IP-0700ebb98b merged into main629901b, verified.
  Current branch feat/m1-futures-long-replay-journal.
- IP-063 first checkpoint adds pure isolated-usdt-long-economics/1 and
  isolated-usdt-long-stress/1. Signed funding/full close PnL/netbreakeven,
  conservative whole-tier maintenance (explicit research assumption, not
  exact historical broker liquidation), and3–7 mixed funded slot assessment.
  Project one worst-price full fill; move collateral once, debit entryfee
  once, reserve all remaining slot margin/costs/remainder against cash.
  Current account and isolated liquidation gates run before projection.
  First-fill50% stress and original6%/8% bases unchanged; missing tier
  coverage, all unresolved orders and fill bound below mark reject.
  Unposted buffers do not protect gaps. First fill needs >50% nominal posted,
  so effective entry leverage is below2x regardless of broker10x setting.
  Frozen plan binds assumptions/precision/fees/budgets; actor inputs trusted,
  no proof of funded profit epochs, persistent reservation, regime or dispatch.
  execution_enabled always false; no default/running module changed.
  44 new tests,187 host and191 pinned tests/135 subtests passed; independent
  economic review has no remaining blocker. No old actual baseline rerun
  because existing modules unchanged. No DB/dependency/runtime/public/broker/
  holdout change. IP-063 event ledger/partialfills/funding/gap sequencing and
  IP-064 separate futures price-type histories are implemented below.
  docs/futures-economics.md; D-068.
- IP-064 adds separate futures-h4-snapshot/1 and funding/1 contracts with
  explicit Classic-V2 USDT-M perpetual/price-kind identity and bounded
  immutable Decimal/UTC/coverage/digests. Candle suffix prevents old Spot
  conversion/execution; old schemas/exports/worker defaults unchanged.
  Public H4 importer: fixed trade/mark/index paths,200/page,52 pages,
  10k bars,256KiB/response,10s timeout, paced, no redirect/retry.
  Frozen protocol and198 public pages prove three-year BTC/ETH histories
  2022-08-01 inclusive to2025-08-01 exclusive: six6576-bar streams,
  39,456 bars with exact common axis/roundtrip/file+data hashes.
  Ignored infra/local/futures-research-data/20261110-network has originals;
  committed protocol/receipt has perpage canonical decoded-response hashes.
  Create-only importer; no successful final receipt on incomplete execution.
  Signed funding events deliberately have no cadence/completeness proof.
  Funding transport/archives, other candidates and historical fee/precision/
  maintenance assumptions remain BL-030/IP-055. No holdout requested.
  23 new host tests and81 pinned tests/147 subtests passed; independent
  review no blocker. Checkhelper adds two readonly script/protocol mounts;
  no dependency/DB/worker/runtime/production/broker change.
  User asks about2x first entry/higher later: no automatic leverage ladder
  approved; whole enlarged position/account must pass independent gates.
  IP-063 ledger/funding/partialfills/gaps and exact regime/budget rules open.
  docs/futures-marketdata.md; D-069.
- IP-065 adds pure isolated-usdt-long-ledger/1 for caller-reconciled evidence,
  three to seven baskets, partial entry/exit fills, signed funding, declared
  own margin posting, fresh complete marks and explicit pre-mutation midnight
  basis. Tenant/account/plan/revision and hashchain bind each transition.
  Gross committed own capital differs from signed isolated funding balance;
  credits do not mint budget, charges do not reset between cycles.
  Partial close uses explicitly assumed proportional research margin release.
  Full close reports complete price/fee/funding net PnL; no profitgrant authority.
  Gaps never invent stop/liquidation fills; deficits and known post-halt fills
  remain recorded. Actual loss/unsafe margin/budget breaches latch; no reset
  on margin posting, recovery or day change. Reserve shortfall separately
  blocks future funding without inventing a permanent halt after normal loss.
  Equal-time research order mark/day/funding/margin/entry/exit; each symbol's
  funding timestamp consumed once even under new event ID/revision.
  Exact command replay fails stale revision; globally durable broker-fill
  deduplication/persistence/unknown orders and commits are NOT implemented.
  No purchase/strategy/dispatch authority; execution_enabled false. Existing
  IP-063 purchase stress remains separate; IP-066 pending/riskbridge must
  retain gross vs net collateral and paid costs before future intent/dispatch.
  31 new cases,218 host/222 pinned tests with157 subtests passed. Root economic
  review including3/5/7-slot exact existing-assessor match; no new delegated
  reviewer or broad unchanged credentials/DB/public regressions.
  User clarifies2x minimum: retain approved broker research range2–10, no
  automatic per-stage ladder. Effective initial leverage may be below2 with
  posted own buffer; actual broker timing/atomicity before first-fill gap
  must be proven before corresponding execution. Current minLever metadata
  is not a proof of chosen effective leverage or public/live authorization.
  Official V3 funding history is currently90days/page cursor; public download
  docs list candles/trades/depth, not a complete public funding archive.
  No substituted rates, data downloads/holdout reads, dependency/migration/
  runtime/broker/public activation. IP-063 remains open; IP-066/BL-030 next.
  docs/futures-event-ledger.md; D-070.
- IP-066 adds pure isolated-usdt-long-pending/1 above unchanged ledger/risk-v1.
  Ledger-based assessment separates gross own margin budget from signed net
  collateral, charges and outstanding principal-cost restoration. Original
  6%/8%/first-fill50% stress and 3–7 funded slots stay unchanged.
  One pending purchase per research account; immutable request/revision/hash,
  no cash movement at reservation. Unknown attempted order never times out,
  retries or locally cancels; exact terminal cumulative quantity/margin/fees
  required. Real partial fills book once, including zero extra margin.
  Unexpected/out-of-envelope fills book truthfully and latch wrapper quarantine;
  ledger-v1 audit/hash unchanged. Broker fill/order IDs consumed across cycles
  within retained state lineage; 1024 per identity list, never evict.
  Not persistent/global broker dedupe, DB-CAS, restore or dispatch authority.
  Start wrapper assumes trusted reconciled ledger, not unknown-order recovery.
  All timestamps chronological; authentic broker evidence remains caller duty.
  A max-price full-fill projection does not prove all fragment price paths:
  cheaper actual first fragment can lower the stress floor for the remaining
  order. Regression records this and blocks a later purchase; IP-067 must
  assess causal remaining-fill envelope/gaps before continuation/replay.
  Original evidence cannot authorize remaining fills or brokerbuffer timing.
  28 new tests;246 distinct host/250 distinct pinned Trading/Worker tests with
  167 subtests passed (full245/249 then new boundary case focused). Root review,
  no delegation/broad unchanged credential/DB/public repeats. No original
  module/export/data/holdout/dependency/migration/runtime/broker/public changes.
  IP-066 bounded checkpoint done; IP-067/063/BL-030 remain. Contract:
  docs/futures-pending-research.md; D-071.
- IP-067 adds pure isolated-usdt-long-continuation/1, unchanged old modules.
  Tenant/account/plan/revision/intent/order + complete downward gap floors.
  Actual first-fill anchor, signed already-posted collateral only; pending
  margin/restoration/crossbasket topups never assumed. Existing and full
  remaining quantity endpoint bounds cover affine prefixes with fixed first
  fill, capped prices, full conservative tier and full remaining entry fee.
  Free costs must remain covered at BOTH gap endpoints: hypothetical cheap
  remainder profit cannot heal zero-remainder cost shortfall.
  Current/prior-gap/post-fill isolation, 6%/8% aggregate stress, original gross
  budgets/funding restoration/costs, original leverage and fresh day/marks
  remain checked. Missing first-fill position blocks without inventing timing.
  Shows required collateral/deficit, never automatically posts or clears halt.
  risk_covered is economic research only; requires_reconciliation=true and
  execution_enabled=false. Unknown order/reservations unchanged. Not a proof
  of future funding, upper mark paths, broker timing, durable IDs or exact
  original strategy-cycle authority. Pending guard cannot replace that binding.
  31 new cases;277 distinct host/281 pinned Trading/Worker tests219 subtests
  passed (full276/280 then all31 updated module cases focused). Root economic
  review, no new delegation or unchanged credential/DB/public repeats.
  No old exports/versions/data/holdout/dependencies/migrations/runtime changes.
  IP-067 done; IP-068 causal RSI/staffel/intent-cycle replay adapter next with
  explicitly frozen research costs/margin/regime and first-fill assumptions.
  Fundingarchives/historical rules remain IP-055/063/BL-030. Contract:
  docs/futures-continuation-stress.md; D-072.

- Profitability is a measurable research objective, never a guarantee.
- Use one versioned deterministic strategy core for backtest, paper, and live.
- Risk limits are enforced independently of strategy/AI and before order dispatch.
- Model quote budget, position notional, usable margin, and account equity separately.
- Never retry an uncertain broker order blindly; reconcile before resubmission.
- Require authenticated tenant context for requests, jobs, files, caches, and streams.
- Broker credentials must never reach browser storage, research workers, AI, or logs.
- Research workers use a dedicated LOGIN role bound to one tenant through
  `SESSION_USER`, bounded fenced leases and restricted database functions.
  Never give them API/migration credentials or evaluate protected holdout datasets.
  Snapshots, frozen job inputs and terminal results are immutable. Applied SQL
  migrations are checksum-protected; extend them with a new numbered migration.
- Default to a private user base and disabled live execution. Q20 permits planning
  a public central HTTPS pilot entry; databases/workers stay internal. Real-money activation
  requires explicit account/strategy/risk approval in addition to deployment approval.
- Never inherit loose dependency ranges or floating images from the legacy systems.
  Verify supported versions, pin exact releases/digests, and commit lockfiles.
- Keep original strategy images in `strategies/`; executable rules belong in a
  reviewed specification and immutable strategy versions.
- `secrets/` is ignored. Removing a file from tracking does not remove its history;
  potential credentials need rotation and separately authorized history remediation.

## Boundaries

Always do

- Keep security defaults: private deployment, encryption, and least privilege.
- Use exact version pins
- Keep docs concise and update them when architecture or process changes.
- Keep all general documentation up to date including all AGENTS.md files
- Document significant design decisions in `docs/memories/decision-log.md` and
  technical pitfalls in `docs/memories/gotchas.md` — both are committed to Git so
  colleagues (not just the current agent session) benefit from them.
- Add deferred follow-ups to `docs/backlog.md` and remove items once done.
- Follow best practice. If a requirement goes against best practice, point this out. Consult official documentation to verify best practice.
- use SKILLS to get more specialist skills, if you need more SKILLs get the right one from https://www.skills.sh/
- work with git and save your work. you can also push your feature branches and main branch to github.com by yourself.
- Make sure you work efficiently and avoid unnecessary long-running LLM tasks. Keep the LLM context efficient and save on token costs.

Ask first

- Change key structures and strategy.
- Introduce new CI/CD tooling dependencies.
- Execute external-facing actions outside this repository (publishing, posting, messaging).
- before deploying to production ask for approval

Never do

- Never commit hardcoded secrets, access keys, or tokens.
- Do not expose resources directly to the public without a central entry point.
- Do not expose sensible resources such as databases to the public internet.
- Do not run destructive commands without explicit user approval.
- Don't exfiltrate private data. Ever.
- Don't run destructive commands without asking.
- `trash` > `rm` (recoverable beats gone forever)
- When in doubt, ask.

## Memory

You wake up fresh each session. These files are your continuity:

- **Daily notes:** `memory/YYYY-MM-DD.md` (create `memory/` if needed) — raw logs of what happened
- **Long-term:** `MEMORY.md` — your curated memories, like a human's long-term memory

Capture what matters. Decisions, context, things to remember. Skip the secrets unless asked to keep them.

### 🧠 MEMORY.md - Your Long-Term Memory

- **ONLY load in main session** (direct chats with your human)
- **DO NOT load in shared contexts** (Discord, group chats, sessions with other people)
- This is for **security** — contains personal context that shouldn't leak to strangers
- You can **read, edit, and update** MEMORY.md freely in main sessions
- Write significant events, thoughts, decisions, opinions, lessons learned
- This is your curated memory — the distilled essence, not raw logs
- Over time, review your daily files and update MEMORY.md with what's worth keeping


### 📝 Write It Down - No "Mental Notes"!

- **Memory is limited** — if you want to remember something, WRITE IT TO A FILE
- "Mental notes" don't survive session restarts. Files do.
- When someone says "remember this" → update `memory/YYYY-MM-DD.md` or relevant file
- When you learn a lesson → update AGENTS.md, TOOLS.md, or the relevant skill
- When you make a mistake → document it so future-you doesn't repeat it
- **Text > Brain** 📝


## Tools

Skills provide your tools. When you need one, check its `SKILL.md`. Keep local notes (SSH details, commands, jobs, etc.) in `TOOLS.md`.

- IP-068 adds pure isolated-usdt-long-signals/1 over unchanged indicator/risk/
  ledger/pending/continuation cores. Canonical complete native trade/mark H4
  frames; RSI14/Wilder, actual-stage VWAP -5% reentry, five regular stages,
  manual sixth and explicit own buffer separate. Constant2x bounded research
  baseline, no inferred regime or stage leverage ladder. Profile requires
  declared-full-intent-margin-with-first-fragment/research-only: every first
  order fragment reports full own intent margin, no broker atomicity proof.
  Bind profile/symbol/cycle/stage/intent/causal signal/quantity/price/margins.
  Completed stages require exact terminal reconciliation; last-fill resets
  RSI, terminal preserves genuine rearm since that fill. Known outside-cycle/
  after-protection fills book truth and latch global quarantine. Normal flat
  cycles preserve indicator history; unknown orders never timeout or retry.
  +5% trade-close protection uses whole-cycle fee/funding/partial-exit netfloor;
  no pre-fill close reused as profit, no fictional stop fills. Insolvent gap
  marks continue without fabricated positive midnight basis. Existing1024
  ID limits remain; not persistence/restore/dispatch or a performance job.
  36newcases,313distincthost/317pinned228subtests passed; focused eigenreview,
  no delegation/data/holdout/dependency/migration/runtime/public changes.
  Next IP-069 actual funding provenance and frozen long-replay protocol;
  economic regime/budget/buffer choices and archives remain IP-055/063/BL-030.
  docs/futures-signal-replay.md; D-073.

- IP-069 first checkpoint adds bounded unsigned Classic-V2 funding importer,
  explicit calendar diagnostics and create-only checksum-pinned protocol CLI.
  Exact fixed GET URL/no keys/cookies/redirects/retry,100 rows/page,100 pages,
 256KiB/10s; strict descending advancing pages, identical overlaps deduped,
  revised/future/foreign/bad rows or capacity exhaustion fail. Native BTC/ETH
  each270 events2026-08-13T16Z..2026-11-11T08Z,8GETs,540 observations;
  actual requested2022-08-01..2025-08-01 has0 events each. Declared8h calendar
  expects3288 each; missing never0 rates, calendar not historical attestation.
  Separate requested/recent funding/1 snapshots,4 artifacts/8 page hashes
  verified; official V3 current docs explicitly90d, old legacy wording differs.
  Failed sandbox DNS run retains no receipt; authorized network run separate
  infra/local/futures-funding-data/20261111-native-network. Tracked receipt:
  docs/research-protocols/futures-funding-receipt-20261111.json.
 25newhostcases/102distinctpinnedmarketdata187subtests passed (101full, final25
  modulechecks). Eigenreview, no delegation/trading/DB/credentials repeats.
  Only2readonly fixturemounts; no dependencies/migrations/holdout jobs/runtime/
  publicactivation. Existing formats/cores/exports unchanged. IP-069 still
  open: full native historical provenance/economic profile/long journal.
  Optional userpreference for separate free Binance research comparison asked;
  no answer yet, no venue substitution or new data/job enabled. Bitget target
  unchanged. docs/futures-funding-availability.md; D-074.

- Q38 explicitly approved separate free Binance futures research comparison.
  Bitget remains trading target; no account/private key/live approval.
  IP-070 own immutable binance-usdt-futures-research/1 + frozen create-only
  unsigned importer: BTC/ETH each6576 trade/mark/index H4 bars and3288 signed
  funding events2022-08-01..2025-08-01 exclusive.52 GETs/8 artifacts/digests
  verified, all price axes complete; declared8h bucket missing/duplicate/
  unexpected0. Original funding offsets up to29ms preserved, not rounded.
  Each1369 native funding settlement markprices absent; remain None.
  H4 markbars do not prove exact settlement price; later economic protocol
  must declare reference/cost envelope. Calendar not historical schedule/
  tier/fee/liquidation proof; no netperformance/holdout requested.
  28newcases,130distinctpinnedmarketdata passed (127full then28focused).
  Eigenreview; two readonly testmounts only, no dependencies/migrations/
  credentials/DB/runtime/public activation or unchanged broad repeats.
  Raw data infra/local/binance-futures-research-data/20261111-native-network;
  committed protocol/receipt docs/research-protocols/binance-futures-history*.
  Initial sandbox DNS failure retained no receipt; authorized new network run.
  IP-069 remains economic profile + long journal without dropping1024 IDs,
  then actual netresearch. Never mix Binance funding into native Bitget claims.
  docs/binance-futures-research-data.md; D-075.

- IP-071 adds explicit Pending/2 immutable identity histories, default50000
  bounded1..100000, no eviction; original Pending/1 tuple1024 remains default.
  Four own namespaces/count/root receipts; compact snapshot primitive only for
  this new type. Rootreceipt alone cannot restore. Fresh longstart requires
  flat ledgerrevision0, never reset an existing evidence ledger.
  Local JSONL journal genesis/profile/actor/plan/protocol/dataset/policies bound;
  full typed input replay restores indicators/unknownorders/partialfills/
  terminalstate/globalIDs/latched quarantine. No broker authority.
  Owned0600/no leafsymlink/hardlink/exclusive lock; write+fsync before stateack.
  Unknownwrite closes/readbacks, no retry/tailrepair;256KiB/128MiB/100000commands.
  minimum_receipt external retained acknowledged anchor detects even whole
  tail loss; pass it for recovery. Unanchored inspection cannot detect valid
  prefix rollback. Local hashchain not sourceauthenticity/admin resistance.
  Full synthetic6576H4/1096midnights/7672retainedIDs exact restored,9.544.108
  bytes; firstID/indicators retained.59.228s write/62.707s originalrestore,
  additional full anchored restore passed. No real market netperformance.
  25newcases/342distinctpinnedTrading+worker green (337full,25focused,final
  53Pending/Journal37subtests after halt-type guard);
  eigenreview/noagents/dependencies/PG/migrations/runtime/public changes.
  Source contracts/strategy/risk unchanged; existing cores shared with explicit
  new identity type. IP-069 needs economic fundingprice/cost/cohort protocol.
  Native Binance assets BTC/ETH only;3–7-symbol portfolio requires genuine
  suitable cohort, never add synthetic third coin as native performance.
  docs/futures-long-replay-journal.md; D-076.

- 2026-11-11: user explicitly requests H1 research plus H4 with correct larger
  basket capital. IP-07132fd13c merged into maind749081 verified.
  Q39/IP-072 offline Spot comparison: same native Binance BNB/BTC/ETH/SOL/XRP
  H1 source, H4 aggregated from identical hours, shared10000USDT,3/5 fixed
  reusable slots,1% principal costs; no profit etapes or leverage in this study.
  RSI14/rearm/5%/25%/manual sixth and6%/8%/minus50% remain unchanged.
  Native2023-03-24 missing13h/shortened12h explicitly excludes same12–16h block
  for both variants before market performance. Cancel pending buys/restart
  Wilder confirmations; retain holdings/stops/halts/all bar evidence.
  Four base cases plus two predefined doubled-cost cases; holdout untouched.
  New H1 engine is offline only; default Candle/engine/runtime stay H4.
  Source/price/config/policy manifests and artifacts:
  docs/h1-h4-basket-comparison.md. Futures net study remains separate IP-069.
  All six real3y runs complete: H1/H4 three slots net725.04/1251.79USDT;
  five slots985.30/1064.30; more H1five averaging fills66/47 but higherDD.
  Doubled-cost five slots1015.72/1554.99; altered fill/stop path, not evidence
  higher costs beneficial. Isolated fill test confirms real0.2% costs.
  H4 remains reference; fine-execution/stop sensitivity and holdout before
  promotion.135 public GETs; each26303 native H1,26300 evaluatedH1/6575H4,
  all evidence retained, all six full curves checked.18new/356distinctpinned
  cases (355full,64targeted,1newcostcase overlap), legacy228.7169/56 exact.
  No dependencies/migrations/services/public changes. Results/monthly CSV
  tracked; raw source/curves ignored. No independent economic validation.
