import { useEffect, useState } from "react";
import type { DemoPosition } from "../lib/demo-account-contract";
import { parseDemoControl } from "../lib/demo-control-contract";
import type { DemoBaskets } from "../lib/demo-basket-contract";

const money = (v: string | null) => v === null ? "—" :
  `${new Intl.NumberFormat("de-DE", { maximumFractionDigits: 2 }).format(Number(v))} USDT`;
const price = (v: string | null) => v === null ? "—" :
  `${new Intl.NumberFormat("de-DE", { maximumFractionDigits: 8 }).format(Number(v))} USDT`;
const canonical = (v: string) => {
  const [whole, fraction = ""] = v.split(".");
  return whole.replace(/^0+(?=\d)/, "")+"."+fraction.replace(/0+$/, "");
};

export function DemoPositionCards({ positions, view, stale = false }: {
  positions: DemoPosition[]; view: DemoBaskets | null; stale?: boolean;
}) {
  const fresh = view && Date.now()-Date.parse(view.observed_at) >= 0 &&
    Date.now()-Date.parse(view.observed_at) <= 30000 && !stale;
  const labels = {
    waiting_rearm: "Zuerst muss der RSI wieder über 30 steigen.",
    waiting_rsi: "Danach ist erneut ein H1-Schluss mit RSI unter 30 nötig.",
    price_and_rsi: "Preisgrenze und bestätigtes H1-RSI-Signal müssen zusammen passen.",
    pending: "Ein Auftrag wird noch abgeglichen.",
    manual_only: "Fünf Käufe erfolgt · sechste Reserve nur manuell.",
    protected: "Gewinnschutz aktiv · keine weiteren Nachkäufe.",
  };
  return <div className="demo-position-grid">{positions.map(p => {
    const candidate = fresh ? view.baskets.find(b => b.symbol === p.symbol) : null;
    const b = candidate && p.side === "long" && p.margin_mode === "isolated" && p.leverage !== null && Number(p.leverage) === 2 &&
      canonical(candidate.quantity) === canonical(p.quantity) && p.entry_price !== null &&
      Math.abs(Number(candidate.average_entry)-Number(p.entry_price)) <= Number(candidate.price_tick)+1e-12 ?
      candidate : null;
    return <article className="demo-position-card" key={`${p.symbol}:${p.side}`}>
      <div className="section-heading"><h4>{p.symbol}</h4>
        <span className="badge neutral">{p.side === "long" ? "Long" : "Short"} · {p.leverage ?? "—"}× ·
          {p.margin_mode === "isolated" ? " Isoliert" : " Cross"}</span></div>
      <dl className="demo-position-values">
        <div><dt>Investiertes Kapital (Margin)</dt><dd>{money(b?.invested_margin ?? null)}</dd></div>
        <div><dt>Allokiertes Basketkapital</dt><dd>{money(b?.allocated_capital ?? null)}</dd>
          {b && <small>{money(b.margin_budget)} Kaufmargin inkl. manueller Reserve · {money(b.cost_reserve)} Kostenreserve</small>}</div>
        <div><dt>Menge</dt><dd>{p.quantity}</dd></div>
        <div><dt>Ø Einstieg</dt><dd>{price(p.entry_price)}</dd></div>
        <div><dt>Markpreis</dt><dd>{price(p.mark_price)}</dd></div>
        <div><dt>Unrealisiert</dt><dd>{money(p.unrealized_pnl)}</dd></div>
        <div><dt>Liquidationspreis</dt><dd>{price(p.liquidation_price)}</dd></div>
        <div><dt>Ausgeführte Käufe</dt><dd>{b ? `${b.entries}/5` : "—"}</dd></div>
      </dl>
      {!b ? <p className="panel-intro">Basketdaten werden abgeglichen. Kapital- und Strategielevel derzeit nicht bestätigt.</p> :
        <div className="demo-position-strategy">
          <div><span>Früheste Nachkauf-Preisgrenze</span><strong>{price(b.next_buy_price)}</strong>
            <small>{labels[b.next_buy_state]} Mindestens 5 % unter dem letzten tatsächlichen Kaufpreis.</small></div>
          <div><span>Trailing-Stop</span><strong>{b.stop_price === null ? "Noch nicht aktiv" : price(b.stop_price)}</strong>
            {b.stop_price === null ? <small>Aktivierung ab +5 % Kursgewinn zum Durchschnittseinstand
              {b.activation_price && ` · ab ${price(b.activation_price)}`}.</small> :
              <small>Strategie-Level · wird direkt bei Bitget als Positions-Stop-Loss nachgezogen.</small>}
            <small>{p.mark_price !== null ? `Aktuell ${
              new Intl.NumberFormat("de-DE", {maximumFractionDigits:2,signDisplay:"always"})
                .format((Number(p.mark_price)/Number(b.average_entry)-1)*100)
            } % Kursgewinn/-verlust zum Durchschnittseinstand (Markpreis, ohne Hebel).` : "Aktueller Kursabstand nicht bestätigt."}</small>
            {b.broker_stop_state === "confirmed" ? <small>Bei Bitget bestätigt: {price(b.broker_stop_price ?? null)}</small> :
              <small>{b.stop_price === null ? "Broker-Stop wird erst bei Aktivierung gesetzt." :
                "Broker-Stop noch nicht bestätigt · Abgleich läuft."}</small>}</div>
          {b.stop_price !== null && <div><span>Basketgewinn am {b.broker_stop_state==="confirmed" ? "Broker-Stop" : "Strategie-Stop"} · Netto-Schätzung</span>
            <strong>{money(b.secured_profit_usdt)}{b.secured_profit_percent !== null &&
              ` · ${new Intl.NumberFormat("de-DE", { maximumFractionDigits: 2 }).format(Number(b.secured_profit_percent))} %`}</strong>
            <small>Prozent auf eingesetzte Stufenmargin. Bisherige Gebühren/Funding und geplante Ausstiegskosten berücksichtigt.
              Ausführungskurs und weitere Kosten können abweichen.</small></div>}
          <small>Basketstand: {new Date(view!.observed_at).toLocaleString("de-DE", { timeZone: "Europe/Berlin" })}</small>
        </div>}
    </article>;
  })}</div>;
}

export function DemoPositions({ tenantId, accountId, positions, stale }: {
  tenantId: string; accountId: string; positions: DemoPosition[]; stale: boolean;
}) {
  const [view, setView] = useState<DemoBaskets | null>(null);
  useEffect(() => {
    let disposed = false, pending = false;
    const controller = new AbortController();
    setView(null);
    async function refresh() {
      if (pending || document.visibilityState === "hidden") return;
      pending = true;
      try {
        const response = await fetch("/api/bitget-demo/control", { cache: "no-store", credentials: "same-origin",
          signal: AbortSignal.any([controller.signal, AbortSignal.timeout(12000)]) });
        if (!response.ok) throw new Error();
        const control = parseDemoControl(await response.json(), tenantId, accountId);
        if (!disposed) setView(control.basket_view ?? null);
      } catch { if (!disposed) setView(null); }
      finally { pending = false; }
    }
    void refresh();
    const interval = setInterval(() => void refresh(), 10000);
    const visible = () => { if (document.visibilityState === "visible") void refresh(); };
    document.addEventListener("visibilitychange", visible);
    return () => { disposed = true; controller.abort(); clearInterval(interval);
      document.removeEventListener("visibilitychange", visible); };
  }, [tenantId, accountId]);
  return <DemoPositionCards positions={positions} view={view} stale={stale} />;
}
