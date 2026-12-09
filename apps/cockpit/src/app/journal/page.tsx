import Link from "next/link";
import { Shell } from "@/components/dashboard";
import { Login } from "@/components/login";
import { CloseTradeButton, ManualTradeForm } from "@/components/trading-journal-form";
import { getSession } from "@/lib/auth";
import { apiRequest, BackendError } from "@/lib/backend";
import { parseTradePage, tradeMarkets, tradeModes, tradeQuery, tradeSides, tradeSources,
  tradeStatuses, type TradePage } from "@/lib/trading-journal-contract";

export const dynamic = "force-dynamic";
const dateDisplay = new Intl.DateTimeFormat("de-DE", { dateStyle: "short", timeStyle: "medium", timeZone: "Europe/Berlin" });
const decimal = (value: string | null) => value === null ? "—" : value.replace(".", ",");

function FilterSelect({ name, label, options, value }: {
  name: string; label: string; options: Record<string, string>; value: string | null;
}) {
  return <label className="journal-field">{label}<select name={name} defaultValue={value ?? ""}>
    <option value="">Alle</option>
    {Object.entries(options).map(([id, text]) => <option key={id} value={id}>{text}</option>)}
  </select></label>;
}

export default async function Page({ searchParams }: { searchParams: Promise<Record<string, string | string[] | undefined>> }) {
  const session = await getSession();
  if (!session) return <Login />;
  let page: TradePage | null = null;
  let query = new URLSearchParams();
  let invalidFilters = false;
  try { query = tradeQuery(await searchParams); }
  catch { invalidFilters = true; }
  if (!invalidFilters) {
    try {
      const queryString = query.size ? `?${query}` : "";
      page = parseTradePage(await apiRequest<unknown>(session, `/v1/trading-journal${queryString}`), session.tenantId);
    } catch (error) {
      if (error instanceof BackendError) {
        if ([401, 403].includes(error.status)) return <Login expired />;
        invalidFilters = error.status === 422;
      }
    }
  }
  const next = new URLSearchParams(query);
  if (page?.next) {
    next.set("before_at", page.next.executed_at);
    next.set("before_id", page.next.id);
  }
  const first = new URLSearchParams(query);
  first.delete("before_at");
  first.delete("before_id");

  return <Shell session={session} section="journal" connected={page !== null || invalidFilters}>
    <ManualTradeForm csrf={session.csrf} />
    <section className="panel">
      <form method="get" action="/journal">
        <div className="journal-fields">
          <FilterSelect name="mode" label="Handelsmodus" options={tradeModes} value={query.get("mode")} />
          <FilterSelect name="source" label="Herkunft" options={tradeSources} value={query.get("source")} />
          <FilterSelect name="status" label="Status" options={tradeStatuses} value={query.get("status")} />
          <FilterSelect name="market" label="Markt" options={tradeMarkets} value={query.get("market")} />
          <FilterSelect name="side" label="Seite" options={tradeSides} value={query.get("side")} />
          <label className="journal-field">Asset<input name="asset" defaultValue={query.get("asset") ?? ""} maxLength={32} /></label>
          <label className="journal-field">Von<input type="date" name="from_date" defaultValue={query.get("from_date") ?? ""} /></label>
          <label className="journal-field">Bis einschließlich<input type="date" name="until_date" defaultValue={query.get("until_date") ?? ""} /></label>
        </div>
        <div className="journal-actions">
          <button className="button primary" type="submit">Filtern</button>
          {query.size > 0 && <Link className="button secondary" href="/journal">Filter zurücksetzen</Link>}
        </div>
      </form>
      {invalidFilters ? <p role="alert">Bitte prüfe die Filter und den Zeitraum.</p> :
        !page ? <p role="status">Das Journal ist derzeit nicht verfügbar.</p> :
          !page.entries.length ? <p>Für diese Auswahl gibt es noch keine Trades.</p> : <>
            <div className="table-scroll"><table className="trading-journal">
              <caption className="sr-only">Ausgeführte Trades und ihr Status</caption>
              <thead><tr>
                <th scope="col">Ausgeführt</th><th scope="col">Asset</th><th scope="col">Seite</th><th scope="col">Status</th>
                <th scope="col">Herkunft</th><th scope="col">Modus</th><th scope="col">Menge</th>
                <th scope="col">Preis</th><th scope="col">Gebühr</th><th scope="col">Kurs-G/V</th><th scope="col">Notiz</th>
                <th scope="col"><span className="sr-only">Aktion</span></th>
              </tr></thead>
              <tbody>{page.entries.map(row => <tr key={row.id}>
                <td><time dateTime={row.executed_at}>{dateDisplay.format(new Date(row.executed_at))}</time></td>
                <td><strong>{row.symbol}</strong><small>{tradeMarkets[row.market]}</small></td>
                <td>{tradeSides[row.side]}</td>
                <td><span className={`badge${row.status === "closed" ? " neutral" : ""}`}>{tradeStatuses[row.status]}</span></td>
                <td>{tradeSources[row.source]}</td><td>{tradeModes[row.mode]}</td>
                <td>{decimal(row.quantity)}</td><td>{decimal(row.price)} {row.currency}</td>
                <td>{decimal(row.fee)}</td><td>{decimal(row.realized_pnl)}</td><td className="journal-note">{row.note ?? "—"}</td>
                <td>{row.source === "manual" && row.status === "active" && <CloseTradeButton id={row.id} csrf={session.csrf} />}</td>
              </tr>)}</tbody>
            </table></div>
            <p className="panel-intro">Gebühren und Kurs-G/V stehen in der jeweiligen Kurswährung. Automatische Einträge stammen aus bestätigten Broker-Ausführungen. Der Status gilt für den jeweiligen Basket.</p>
          </>}
      <div className="journal-actions">
        {query.has("before_at") && <Link className="button secondary" href={first.size ? `/journal?${first}` : "/journal"}>Neueste Trades</Link>}
        {page?.next && <Link className="button secondary" href={`/journal?${next}`}>Ältere Trades</Link>}
      </div>
    </section>
  </Shell>;
}
